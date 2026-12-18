"""B202 (Samuel, 18 Dec): no emoji on the event sections (Official packages, Games and events, On while you're there) or the dates
page's event lines; 📍 before addresses and 🎉 in invite messages stay (Brand guidelines exception)."""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
src = open(os.path.join(HERE, '..', 'index.html'), encoding='utf-8').read()
EMO = re.compile('[\U0001F300-\U0001FAFF]')
ok('E[3]' not in src, "the event kinds' emoji (E[3]) are no longer shown anywhere")
for head in ['Official packages`', 'Games and events`', 'On while you’re there`']:
    for m in re.finditer(re.escape(head), src):
        pre = src[max(0, m.start() - 12):m.start()]
        ok(not EMO.search(pre) and '${' not in pre.split('`')[-1], f"'{head[:-1]}' heading has nothing before it ({pre!r})")
for m in re.finditer(r'(Going to the \$\{esc\(g\.n\)\}\?|\$\{esc\(g\.n\)\} weekend:|on that weekend:)', src):
    ok(not EMO.search(src[max(0, m.start() - 30):m.start()]), f"no emoji before '{m.group(0)[:30]}'")
ok('📍' in src and '🎉' in src, "📍 before addresses and 🎉 in invites are kept")
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
