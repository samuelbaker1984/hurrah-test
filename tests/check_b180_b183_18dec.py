"""B180–B183 (Samuel, 17 Dec 17:33–17:45): Spabreaks links that earn. Each row links one deal: clickref is the Deal ID
(the number alone), the destination is the deal's venue page with package_id and ito=SpaBreaks_affiliate_3185631, and
nothing else. Names and prices as Spabreaks shows them, as a dated guide, saying the Spabreaks price is the one you pay.
Only spa things get them, decided by the thing itself (B181). Blackpool and Bournemouth are towns (B182). A town with no
deals uses a town with deals within about 30 minutes, named on the row; otherwise no row, and only the town's name is
recorded (B183)."""
import os, sys, re, json
from urllib.parse import urlparse, parse_qs
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'x', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
ROW = "(i, t, s, a) => `<a ${a}><b>${t}</b><i>${s}</i></a>`"
def link_ok(u, ids):
    q = urlparse(u); a = parse_qs(q.query)
    if q.netloc != 'www.awin1.com' or set(a) != {'awinmid', 'awinaffid', 'clickref', 'ued'}: return False
    if a['awinmid'] != ['126843'] or a['awinaffid'] != ['3185631'] or not re.fullmatch(r'\d+', a['clickref'][0]): return False
    m = re.fullmatch(r'https://www\.spabreaks\.com/venues/[a-z0-9-]+\?experience=spa_days&package_id=(\d+)&ito=SpaBreaks_affiliate_3185631', a['ued'][0])
    return bool(m) and m.group(1) == a['clickref'][0] and int(m.group(1)) in ids
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    sent = []
    page.on('request', lambda r: sent.append(r.post_data) if 'spa-town' in r.url else None)
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    def rows_for(where, it, k='m0', typ='hen'):
        E(f"(() => {{ __t.st.d.where = {where!r}; __t.st.d.uk = true; __t.st.d.type = {typ!r}; }})()")
        return E(f"__t.sbRows({k!r}, {json.dumps(it)}, {ROW})")
    def hrefs(rows): return [re.search(r'href="([^"]+)"', h).group(1).replace('&amp;', '&') for h in rows]
    D = E("__t.SPADEALS")
    # B180: Bath, a spa day must-do
    r = rows_for('Bath', {'n': 'Macdonald Bath Spa Hotel', 'mm': 'Spa day', 'must': True, 'ph': 'x'})
    ids = {d[0] for d in D['bath']}
    ok(len(r) == len(D['bath']) and all(link_ok(u, ids) for u in hrefs(r)), f"Bath: one row per deal, each with the Deal ID as clickref, the deal page and ito, nothing else ({hrefs(r)[:1]})")
    ok(all('rel="sponsored' in h and 'target="_blank"' in h for h in r), "every Spabreaks link is sponsored (commission line) and opens in the browser on a tap")
    t = re.sub('<[^>]+>', ' ', r[0])
    ok('Macdonald Bath Spa Hotel' in t and 'Spa day from £49 each' in t and re.search(r'guide price, checked \d+ (?:Dec|Jan)', t) and 'The price on Spabreaks.com is the one you pay' in t, f"name and price as Spabreaks shows them, dated, Spabreaks' price is the one you pay ({t[:160]})")
    r = rows_for('York', {'n': 'Spa day', 'mm': 'Spa day', 'must': True})
    ok(any('£50.16 each (was £88)' in h for h in r) and any('In Escrick' in h for h in r), "an offer shows its old price as Spabreaks does; a venue outside the town says where")
    all_ids = {d[0] for v in D.values() for d in v}
    ok(len(all_ids) == sum(len(v) for v in D.values()), "no Deal ID twice in the table")
    src = open(os.path.join(os.path.dirname(HERE), 'index.html'), encoding='utf-8').read()
    allrows = ' '.join(E(f"__t.st.d.where = {w!r}; __t.sbRows('m0', {{n:'Spa day', mm:'Spa day', must:true}}, {ROW}).join(' ')") for w in ['Bath','York','London','Blackpool'])
    ok(not re.search(r'code', allrows, re.I) and '<img' not in allrows and 'spabreaks.com/images' not in src.lower(), "no promo or discount codes, no Spabreaks logo")
    ok('<iframe' not in src.lower(), "no frame: links open only in the browser")
    # B181: by the thing, never the place's name
    cases = [('stay', {'n': 'The Royal Crescent Hotel & Spa'}, False), ('dinner', {'n': 'The Dower House at The Royal Crescent Hotel & Spa'}, False),
             ('night', {'n': 'Spa House'}, False), ('aft', {'n': 'Macdonald Bath Spa Hotel', 'ph': 'x', 'n0': 'Bowling'}, False),
             ('m0', {'n': 'Macdonald Bath Spa Hotel', 'ph': 'x', 'mm': 'Spa day', 'must': True}, True),
             ('free1', {'n': 'Thermae Bath Spa rooftop pool', 'local': True}, True), ('m1', {'n': 'Beer spa', 'mm': 'Beer spa', 'must': True}, False),
             ('aft2', {'n': 'Circuit tour at Spa-Francorchamps'}, False), ('m2', {'n': 'Sauna and cold plunge', 'mm': 'Sauna', 'must': True}, True)]
    got = [(k, E(f"__t.isSpa({k!r}, {json.dumps(it)})"), want) for k, it, want in cases]
    ok(all(g == w for _, g, w in got), f"B181: only spa things, by what they are ({[(k, g) for k, g, w in got if g != w]})")
    # B182: Blackpool's own page; Bournemouth (Dorset page) has no deals yet
    r = rows_for('Blackpool', {'n': 'Spa day', 'mm': 'Spa day', 'must': True})
    ok(len(r) >= 2 and all(link_ok(u, {d[0] for d in D['blackpool']}) for u in hrefs(r)), "B182: Blackpool gets its deals")
    ok(len(E("__t.SPADEALS.bournemouth")) == 3, "B182: Bournemouth is a town with its deals (added 23 Dec by the research task)")
    # B183: Harrogate uses Leeds (about 20 minutes), named; Nottingham (no deals, nothing within 30 minutes; Liverpool got deals on 23 Dec) gets no row
    sent.clear()
    r = rows_for('Harrogate', {'n': 'Spa day', 'mm': 'Spa day', 'must': True})
    ok(len(r) >= 1 and all('In Leeds, about 20 minutes away' in h for h in r) and all(link_ok(u, {d[0] for d in D['leeds']}) for u in hrefs(r)), f"B183: Harrogate uses Leeds and says so ({re.sub('<[^>]+>', ' ', r[0])[:80] if r else ''})")
    r = rows_for('Nottingham', {'n': 'Spa day', 'mm': 'Spa day', 'must': True}); page.wait_for_timeout(800)
    ok(r == [], "B183: Nottingham has no deals yet and no town within 30 minutes: no row, never an empty search")
    body = [json.loads(x) for x in sent if x]
    ok({'town': 'Harrogate'} in body and {'town': 'Nottingham'} in body and all(set(x) == {'town'} for x in body), f"B183: only the town's name is sent ({body})")
    r = rows_for('Prague', {'n': 'Spa day', 'mm': 'Spa day', 'must': True})
    E("__t.st.d.uk = false")
    ok(E("__t.sbRows('m0', {n:'Spa day', mm:'Spa day', must:true}, (i,t,s,a)=>a)") == [], "abroad: no Spabreaks row")
    # in the plan: a Bath hen's spa day shows Spabreaks deals first
    build(page, "Hen do for Kate in Bath, 10 of us, May, 2 nights, £300 each. A spa day and a cocktail class."); page.wait_for_timeout(2000)
    ks = E("__t.allItems().filter(([k, it]) => __t.isSpa(k, it)).map(([k]) => k)")
    first = E(f"(__t.bookRows('{ks[0]}', __t.item('{ks[0]}'), {ROW})[0] || '')") if ks else ''
    ok(bool(ks) and 'data-spadeal' in first, f"Bath hen plan: the spa day's first Book it rows are Spabreaks deals ({ks})")
    stays = E("__t.allItems().filter(([k]) => k === 'stay').map(([k, it]) => __t.isSpa(k, it))")
    ok(stays == [False], "the stay never gets a Spabreaks row")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
