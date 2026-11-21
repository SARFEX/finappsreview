import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
base = r"D:\Projects\finance-apps-directory\tmp-ctrl"
jobs = {
    "rentbetter_home.html": ["Property Technology", "Pty", "Bui ", "Built"],
    "rentbetter_about.html": ["Property Technology", "Pty", "2018", "Goldschmidt", "Sydney", "founded", "Founded"],
    "rentila_terms.html": ["Ltd", "Bulgari", "Sofia", "203572574", "CGU", "édité", "Editeur", "éditeur", "société", "Register"],
}
for fname, pats in jobs.items():
    html = open(base + "\\" + fname, encoding="utf-8", errors="replace").read()
    text = re.sub(r"<script[\s\S]*?</script>", " ", html)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text)
    text = re.sub(r"<[^>]+>", " | ", text)
    text = re.sub(r"\s+", " ", text)
    print("=" * 20, fname, "text len:", len(text))
    for pat in pats:
        hits = list(re.finditer(re.escape(pat), text))
        print(f"  pattern {pat!r}: {len(hits)} hits")
        for m in hits[:3]:
            s, e = max(0, m.start() - 160), min(len(text), m.end() + 200)
            print("    ...", text[s:e], "...")
