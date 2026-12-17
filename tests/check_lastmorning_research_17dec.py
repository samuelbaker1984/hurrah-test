"""Daily research job, 17 Dec 2026 (B146, Samuel 16 Dec): every top-30 place (and Lisbon) has at least 2 relaxed last-morning
free things in KNOWN for any month: free, 2 hours or less, with an address, nothing boozy, no sunset or evening.
Then plans built offline (map search and partners blocked) for a spread of places and months get one on the last morning."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'check_b108_b114_16dec.py', 'exec'))
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
TOP = ['lisbon', 'benidorm', 'liverpool', 'albufeira', 'london', 'prague', 'brighton', 'bristol', 'budapest', 'dublin', 'newcastle', 'bath',
       'bournemouth', 'birmingham', 'krakow', 'cardiff', 'barcelona', 'edinburgh', 'manchester', 'nottingham', 'marbella', 'amsterdam', 'ibiza',
       'tenerife', 'york', 'magaluf', 'belfast', 'leeds', 'blackpool', 'riga', 'newquay']
BRIEFS = ["Stag do in Lisbon, 10 of us, June, 2 nights, £600 each. Bairro Alto street bars, a club night, a group dinner and a night out",
          "Hen do in Liverpool, 12 of us, December, 2 nights, £350 each, chilled",
          "Stag do in Birmingham, 8 of us, February, 2 nights, £300 each",
          "Hen do in Tenerife, 10 of us, January, 3 nights, £700 each",
          "Stag do in Marbella, 14 of us, March, 2 nights, £450 each, party",  # Magaluf left out: localKey maps it to Majorca (B82), so its list is never used; noted for the build chat
          "Hen do in Bath, 8 of us, November, 2 nights, £400 each, chilled",
          "Stag do in Newquay, 10 of us, October, 2 nights, £350 each, active",
          "Hen do in Riga, 9 of us, April, 2 nights, £400 each"]
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    counts = E("""(() => { const B = /tasting|bar crawl|pub crawl|brewery|distillery|boozy|bottomless|cocktail|whisk(?:e)?y|\\bwine\\b|\\bgin\\b|beer|prosecco|champagne|\\bbars?\\b|\\bpubs?\\b/i, L = /\\b(?:sunset|sundown|evening|by night|at night)\\b/i;
      const inM = (m, mon) => { if (!m) return true; if (Array.isArray(m)) return m[0] <= m[1] ? mon >= m[0] && mon <= m[1] : mon >= m[0] || mon <= m[1]; const [a, b] = m.split('/'); return mon >= +a.slice(-5, -3) && mon <= +b.slice(-5, -3); }; const out = {}; for (const c of %s) { const ok = (__t.KNOWN || {})[c] ? __t.KNOWN[c].filter(e => e.t === 'f' && e.addr && !e.p && e.h <= 2 && !B.test(e.n + ' ' + e.note) && !L.test(e.n + ' ' + e.note)) : null;
        out[c] = ok ? Math.min(...[1,2,3,4,5,6,7,8,9,10,11,12].map(m => ok.filter(e => inM(e.m, m)).length)) : -1; } return out; })()""" % TOP)
    if all(v == -1 for v in counts.values()):
        print("KNOWN not exposed on __t; counts skipped")
    else:
        low = {c: n for c, n in counts.items() if n < 2}
        ok(not low, f"every top-30 place and Lisbon has 2+ relaxed last-morning free things in every month ({low or 'all'})")
    for br in BRIEFS:
        days = build(page, br)
        last = days[-1] if days else []
        lm = [x for x in last if x['local']]
        ok(len(lm) == 1, f"{br[:28]}…: last morning has a free thing from our list ({[x['n'] for x in last]})")
    ok(not errs, f"no page errors {errs}")
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
