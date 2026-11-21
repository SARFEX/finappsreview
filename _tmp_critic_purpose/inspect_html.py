import re, io, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

h = open(r'D:/Projects/finance-apps-directory/site/dist/top/top-crypto-tax-services/index.html', encoding='utf-8').read()
i = h.find('<h1')
print(repr(h[i:i+600]))
print('---WHY---')
j = h.find('Why #1')
print(repr(h[j-250:j+300]))

hb = open(r'D:/Projects/finance-apps-directory/site/dist/top/top-best-budgeting-apps/index.html', encoding='utf-8').read()
print('---BUDGET BYLINE---')
i = hb.find('<h1')
print(repr(hb[i:i+600]))
