import json, sys, re

schema_path, data_path = sys.argv[1], sys.argv[2]
with open(schema_path, encoding='utf-8') as fh:
    schema = json.load(fh)
with open(data_path, encoding='utf-8') as fh:
    data = json.load(fh)

fields = {f['key']: f for f in schema['fields']}
feature_keys = {f['key'] for f in schema['features']}
problems, warnings = [], []
slugs = {}

def type_ok(val, t):
    if t in ('string', 'text'):
        return isinstance(val, str)
    if t == 'number':
        return isinstance(val, (int, float)) and not isinstance(val, bool)
    if t == 'boolean':
        return isinstance(val, bool)
    if t == 'enum':
        return isinstance(val, str)
    if t.endswith('[]'):
        return isinstance(val, list) and all(isinstance(x, str) for x in val)
    return False

for i, rec in enumerate(data):
    rid = rec.get('name') or rec.get('slug') or f'#{i}'
    for k in fields:
        if k not in rec:
            problems.append(f'{rid}: MISSING field {k} (required={fields[k].get("required", False)})')
    for k in rec:
        if k not in fields:
            problems.append(f'{rid}: UNKNOWN field {k}')
    for k, f in fields.items():
        if k not in rec:
            continue
        v = rec[k]
        if v is None:
            if f.get('required'):
                problems.append(f'{rid}: required {k} is null')
            continue
        if not type_ok(v, f['type']):
            problems.append(f'{rid}: {k} type={f["type"]} mismatch: {v!r}')
            continue
        if f['type'] == 'enum' and v not in f['allowedValues']:
            problems.append(f'{rid}: {k}="{v}" not in allowedValues')
        if k == 'platforms':
            if not v:
                problems.append(f'{rid}: platforms EMPTY')
            bad = [x for x in v if x not in f['allowedValues']]
            if bad:
                problems.append(f'{rid}: platforms outside allowedValues: {bad}')
        if k == 'supportChannels':
            bad = [x for x in v if x not in f['allowedValues']]
            if bad:
                problems.append(f'{rid}: supportChannels outside allowedValues: {bad}')
        if k == 'features':
            bad = [x for x in v if x not in feature_keys]
            if bad:
                problems.append(f'{rid}: features outside schema list: {bad}')
        if k == 'appStoreRating' and not (1 <= v <= 5):
            problems.append(f'{rid}: appStoreRating out of 1-5: {v}')
        if k == 'googlePlayRating' and not (1 <= v <= 5):
            problems.append(f'{rid}: googlePlayRating out of 1-5: {v}')
        if k == 'yearCreated' and not (1990 <= v <= 2026):
            warnings.append(f'{rid}: yearCreated={v} outside 1990-2026, verify')
    slug = rec.get('slug', '')
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', slug):
        problems.append(f'{rid}: bad slug "{slug}"')
    slugs.setdefault(slug, []).append(rid)
    # cross-field rules
    if rec.get('openSource') is True:
        if not rec.get('license'):
            problems.append(f'{rid}: openSource=true WITHOUT license')
        if not rec.get('sourceUrl'):
            problems.append(f'{rid}: openSource=true WITHOUT sourceUrl')
    if rec.get('openSource') is False:
        if rec.get('license') is not None:
            problems.append(f'{rid}: license set but openSource=false')
        if rec.get('sourceUrl') is not None:
            problems.append(f'{rid}: sourceUrl set but openSource=false')
    pm = rec.get('pricingModel')
    pd_ = rec.get('priceDetails')
    if pm not in (None, 'free', 'unknown') and pd_:
        if not re.search(r'[$€£₽¥]|\bUSD\b|\bEUR\b|\bGBP\b|руб|тыс\.? ?(₽|\$)', pd_):
            if not re.search(r'запрос|quote|не публик|contact|бесплатно', pd_, re.I):
                problems.append(f'{rid}: priceDetails WITHOUT currency: "{pd_}"')
    # descriptions language heuristic: mostly-Cyrillic check
    for dk in ('descriptionShort', 'descriptionLong'):
        dv = rec.get(dk)
        if dv:
            cyr = len(re.findall(r'[а-яА-ЯёЁ]', dv))
            lat = len(re.findall(r'[a-zA-Z]', dv))
            if cyr < lat / 3:
                warnings.append(f'{rid}: {dk} looks not Russian (cyr={cyr}, lat={lat})')
    # required non-empty text
    for dk in ('descriptionShort', 'descriptionLong'):
        dv = rec.get(dk)
        if dv is not None and (not isinstance(dv, str) or len(dv.strip()) < 20):
            problems.append(f'{rid}: {dk} too short/empty')

for s, names in slugs.items():
    if len(names) > 1:
        problems.append(f'DUPLICATE slug "{s}": {names}')

print(f'records: {len(data)}')
print(f'--- PROBLEMS ({len(problems)}) ---')
for p in problems:
    print('P:', p)
print(f'--- WARNINGS ({len(warnings)}) ---')
for w in warnings:
    print('W:', w)
print('DONE')
