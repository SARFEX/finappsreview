import re, sys
sys.stdout.reconfigure(encoding='utf-8')
raw = open(sys.argv[1], encoding='utf-8', errors='replace').read()
seen=set()
for m in re.finditer(r'https?://[^"\'\s\<>)]+', raw):
    u=m.group(0)
    dom=u.split('/')[2]
    if any(k in dom for k in ['cashflowfrog.com','google','apple','itunes','play.google','capterra','g2','appsumo','trustpilot','quickbooks','intuit','xero','apps']):
        if u not in seen: seen.add(u); print(u)
