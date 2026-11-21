"""Back pros/cons items with verbatim quote fragments + recompute support."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

SRC = os.path.join(ROOT, "data-site", "_tmp", "opfix", "staged")
OUT = os.path.join(ROOT, "data-site", "_tmp", "opfix", "backed")
os.makedirs(OUT, exist_ok=True)

W_RE = re.compile(r"[a-z0-9']+")


def words(s):
    return W_RE.findall((s or "").lower())


def shingles(s, n=6):
    w = words(s)
    return set(" ".join(w[i:i + n]) for i in range(len(w) - n + 1))


def ru_words(s):
    return set(w.lower() for w in re.findall(r"[а-яёa-z]{4,}", (s or "").lower(), re.I))


def ascii_word_count(s):
    return len(words(s))


def first_sentences(q, limit=200):
    """Return prefix of quote limited to ~limit chars at a sentence boundary."""
    q = (q or "").strip()
    if len(q) <= limit:
        return q
    cut = q[:limit]
    # find last sentence end
    m = None
    for m_ in re.finditer(r"[.!?](?=\s|$)", cut):
        m = m_
    if m and m.end() > 40:
        return q[: m.end()].strip()
    # fall back to last space
    sp = cut.rfind(" ")
    return (cut[:sp] if sp > 40 else cut).strip() + "…"


def pick_quote(item_text, ops, polarity, used):
    tw = ru_words(item_text)
    best, bs = None, -1
    for idx, o in enumerate(ops):
        q = o.get("quote") or ""
        aw = ascii_word_count(q)
        if aw < 8:
            continue
        s = len(tw & ru_words(o.get("topic") or "")) * 3
        s += len(tw & ru_words(q)) * 1.5
        pol = o.get("sentiment")
        if polarity == "pos" and pol in ("positive", "mixed"):
            s += 4
        elif polarity == "neg" and pol in ("negative", "mixed"):
            s += 4
        # hard-ish penalty for polarity contradiction
        if polarity == "pos" and pol == "negative":
            s -= 8
        if polarity == "neg" and pol == "positive":
            s -= 8
        if idx in used:
            s -= 2.5
        if s > bs:
            bs, best = s, idx
    return best, bs


def resolve_ref(ops, ref):
    if not ref:
        return None
    for i, o in enumerate(ops):
        if ref in norm(o.get("quote") or ""):
            return i
    return None


def main(only=None):
    overrides = {}
    ov_path = os.path.join(ROOT, "data-site", "_tmp", "opfix", "backing_overrides.json")
    if os.path.exists(ov_path):
        overrides = json.load(open(ov_path, encoding="utf-8"))
    stats = []
    for slug in sorted(os.listdir(SRC)):
        if not slug.endswith(".json"):
            continue
        tag = slug[:-5]
        if only and tag not in only:
            continue
        pkg = json.load(open(os.path.join(SRC, slug), encoding="utf-8"))
        ops = pkg["opinions"]
        ov = overrides.get(tag, {})
        used = set()
        mapping = []
        for key, polarity in (("pros", "pos"), ("cons", "neg")):
            for item in pkg.get(key) or []:
                forced = None
                for k, v in ov.items():
                    if k in item["text"]:
                        forced = v
                        break
                if forced is not None:
                    idx = resolve_ref(ops, forced)
                else:
                    idx, score = pick_quote(item["text"], ops, polarity, used)
                if idx is None:
                    mapping.append((key, item["text"][:40], None, 0, ""))
                    continue
                frag = first_sentences(ops[idx]["quote"], 200)
                if ascii_word_count(frag) < 8:
                    frag = first_sentences(ops[idx]["quote"], 320)
                item["text"] = f"{item['text']} — «{frag}»"
                used.add(idx)
                mapping.append((key, item["text"][:60], idx, round(score if forced is None else -1, 1), frag[:70]))
        # recompute support
        for key in ("pros", "cons"):
            for item in pkg.get(key) or []:
                ish = shingles(item["text"])
                cnt = 0
                for o in ops:
                    if ish & shingles(o.get("quote") or ""):
                        cnt += 1
                item["support"] = max(cnt, 1)
        save_pkg(tag, pkg, OUT)
        stats.append((tag, len(mapping), sum(1 for m in mapping if m[2] is None)))
    for s in stats:
        print(s)


if __name__ == "__main__":
    main()
