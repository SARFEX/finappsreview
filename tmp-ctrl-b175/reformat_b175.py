import json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
PATH = r"D:\Projects\finance-apps-directory\data\apps\batch-b175.json"
data = json.load(open(PATH, encoding="utf-8"))

def fmt(v, ind):
    pad = " " * ind
    if isinstance(v, dict):
        if not v:
            return "{}"
        items = [pad + "  " + json.dumps(k, ensure_ascii=False) + ": " + fmt(x, ind + 2) for k, x in v.items()]
        return "{\n" + ",\n".join(items) + "\n" + pad + "}"
    if isinstance(v, list):
        if all(not isinstance(x, (dict, list)) for x in v):
            return "[" + ", ".join(json.dumps(x, ensure_ascii=False) for x in v) + "]"
        inner = ",\n".join(" " * (ind + 2) + fmt(x, ind + 2) for x in v)
        return "[\n" + inner + "\n" + pad + "]"
    return json.dumps(v, ensure_ascii=False)

out = fmt(data, 0) + "\n"

# round-trip guarantee: reformatted text must parse to identical data
assert json.loads(out) == data, "round-trip mismatch"

with open(PATH, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(out)
print("OK: reformatted multiline, round-trip identical, bytes:", len(out.encode('utf-8')))
