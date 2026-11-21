"""Wayback resolver round 3: trustradius, archived capterra groups (hiveage, fathom, float)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from resolve_wayback import cdx, snap_text, strip_archive, plan, plan_save
from resolve_as_rss import lcs_ratio

pkg_map = {
    ("microsoft-dynamics-365-finance", "https://www.trustradius.com/products/microsoft-dynamics-365-finance/reviews"): None,
    ("hiveage", "https://www.capterra.com/p/129691/Hiveage/"): None,
    ("fathom", "https://www.capterra.com/p/136476/Fathom/reviews/"): None,
    ("float", "https://www.capterra.com/p/226486/Float-Cash-Flow/reviews/"): None,
    ("cash-flow-frog", "https://www.capterra.com/p/165145/Cash-Flow-Frog/reviews/"): None,
}


def main():
    p = plan()
    for slug in sorted(os.listdir(OPS_DIR)):
        if not slug.endswith(".json"):
            continue
        tag = slug[:-5]
        pkg = load_pkg(tag)
        for url, idxs in dup_groups(pkg).items():
            pend = [i for i in idxs if not p.get(tag, {}).get(str(i), {}).get("url")]
            if not pend:
                continue
            orig = strip_archive(url)
            orig_base = orig.split("?")[0]
            is_tr = "trustradius.com" in orig_base
            is_cap = "capterra.com" in orig_base
            if not (is_tr or is_cap):
                continue
            years = []
            for i in pend:
                mm = re.search(r"(20\d\d)", pkg["opinions"][i].get("date") or "")
                if mm:
                    years.append(int(mm.group(1)))
            if not years:
                continue
            snaps = cdx(orig_base, min(years), max(years))
            snaps.sort(key=lambda x: -x[1])
            print(f"{tag} {orig_base[:60]} snaps={len(snaps)} pend={pend}", flush=True)
            rem = list(pend)
            for ts, ln in snaps:
                if not rem:
                    break
                raw = snap_text(ts, orig_base)
                if not raw or len(raw) < 8000:
                    continue
                hh = h_trim_quotes(raw)
                still = []
                for i in rem:
                    h = qhead(pkg["opinions"][i]["quote"], 60)
                    if h and (h in hh or lcs_ratio(h, hh) >= 0.75):
                        u = f"https://web.archive.org/web/{ts}/{orig_base}"
                        p.setdefault(tag, {})[str(i)] = {"url": u, "how": f"wb3-snap-{ts}"}
                        plan_save(p)
                        rem.remove(i)
                        hh = hh.replace(h, "#USED#", 1)
                        print(f"    quote {i} -> wb {ts}", flush=True)
                    else:
                        still.append(i)
                rem = still
            if rem:
                print(f"    still pending: {rem}", flush=True)
    print("DONE")


if __name__ == "__main__":
    main()
