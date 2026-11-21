import json
SCHEMA = r"D:\Projects\finance-apps-directory\schema\criteria.json"
BATCH  = r"D:\Projects\finance-apps-directory\data\apps\batch-b115.json"
with open(SCHEMA, encoding="utf-8") as f: schema = json.load(f)
with open(BATCH, encoding="utf-8") as f: batch = json.load(f)
fields = {fd["key"]: fd for fd in schema["fields"]}
av = fields["platforms"]["allowedValues"]
av2 = fields["supportChannels"]["allowedValues"]
rec = batch[0]
print("schema platforms:", ascii(av))
print("rec    platforms:", ascii(rec["platforms"]))
print("member test:", [x for x in rec["platforms"] if x in av])
print("schema supportChannels:", ascii(av2))
print("rec    supportChannels:", ascii(rec["supportChannels"]))
print("member sc:", [x for x in rec["supportChannels"] if x in av2])
# raw bytes of schema around platforms allowedValues
raw = open(SCHEMA, "rb").read()
i = raw.find(b'"platforms"')
print("raw around platforms key:", raw[i-40:i+400])
print("priceDetails repr head:", ascii(batch[1]["priceDetails"][:80]))
print("desc repr head:", ascii(batch[0]["descriptionShort"][:80]))
