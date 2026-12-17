"""B179 (17 Dec): Spabreaks.com through Awin. A spa must-do on a UK trip in a checked town shows "Find spa days on
Spabreaks.com" (first for a hen do, after Viator for a stag), linked through awin1.com with only our publisher ID,
the advertiser, a fixed clickref and the Spabreaks page, with the commission line under it. Not abroad, not in towns
we haven't checked, not for a beer spa."""
import os, sys, re, json
from urllib.parse import urlparse, parse_qs, unquote
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'x', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
def check_link(u):
    q = urlparse(u); a = parse_qs(q.query)
    return (q.netloc == 'www.awin1.com' and set(a) == {'awinmid', 'awinaffid', 'clickref', 'ued'} and a['awinmid'] == ['126843']
            and a['awinaffid'] == ['3185631'] and re.fullmatch(r'\d+', a['clickref'][0])
            and re.fullmatch(r'https://www\.spabreaks\.com/venues/[a-z0-9-]+\?experience=spa_days&package_id=\d+&ito=SpaBreaks_affiliate_3185631', a['ued'][0]) is not None)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    ROW = "(i, t, s, a) => `<a ${a}><b>${t}</b><i>${s}</i></a>`"
    def spa_rows(brief):
        build(page, brief); page.wait_for_timeout(2500)
        ks = E("__t.allItems().filter(([k, it]) => __t.isSpa(k, it)).map(([k]) => k)")
        out = []
        for k in ks:
            rows = E(f"__t.bookRows('{k}', __t.item('{k}'), {ROW})")
            links = [(re.search(r'href="([^"]+)"', h).group(1).replace('&amp;', '&'), re.sub('<[^>]+>', ' ', h).strip(), 'rel="sponsored' in h) for h in rows if 'awin1.com' in h]
            out.append((k, links, [re.sub('<[^>]+>', ' ', h).strip()[:40] for h in rows]))
        return out
    r = spa_rows("Hen do for Kate in Bath, 10 of us, May, 2 nights, £300 each. A spa day and a cocktail class.")
    hl = [l for _, ls, _ in r for l in ls]
    ok(len(hl) >= 1, f"Bath hen: a Spabreaks link on the spa day ({[x[1] for x in hl][:2]})")
    ok(all(check_link(l[0]) for l in hl), "Bath hen: every awin1.com link has only our publisher ID, the advertiser, a fixed clickref and the Spabreaks page")
    ok(all(l[2] for l in hl), "Bath hen: every Spabreaks link is marked sponsored, so the commission line goes under it (comLines)")
    ok(any(ls and o and o[0].startswith(ls[0][1][:20]) for _, ls, o in r), f"Bath hen: Spabreaks comes first ({[o[:2] for _, _, o in r]})")
    r = spa_rows("Stag do for Ben in Manchester, 8 of us, June, 2 nights, £300 each. A spa day and go karting.")
    sl = [l for _, ls, _ in r for l in ls]
    ok(len(sl) >= 1 and all(check_link(l[0]) for l in sl), "Manchester stag: a Spabreaks link, the same clean form")
    r = spa_rows("Hen do for Amy in Prague, 10 of us, May, 2 nights, £400 each. A spa day and a boat party.")
    ok(not [l for _, ls, _ in r for l in ls], "Prague hen: no Spabreaks link abroad")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
