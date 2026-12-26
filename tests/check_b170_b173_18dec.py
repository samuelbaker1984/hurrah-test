"""B170–B173 (Samuel, 16 Dec 22:05–22:15): the Booking.com link carries the place, both date forms, the group and the
rooms, with no message asking people to type them in; stays say "Availability not checked yet", never "ready to book";
ski resorts closed in the trip's month are flagged on page 2 with the open months and a place that's open; a joint sten
do counts both names and says they "go free"."""
import os, sys, re
from urllib.parse import urlparse, parse_qs
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'x', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    build(page, "Stag do for Tom in Krakow, 10 of us, May, 2 nights, £500 each. Go karting and a big night out.")
    bo = E("__t.bookOn('stay', __t.item('stay'))")
    u = bo['href'].replace('&amp;', '&'); q = parse_qs(urlparse(u).query)
    ok(urlparse(u).path == '/searchresults.en-gb.html' and q.get('ss') and q.get('ssne') == q.get('ss') and q.get('ssne_untouched') == q.get('ss'), f"B170: the place goes in ss, ssne and ssne_untouched ({q.get('ss')})")
    ok(all(q.get(k) for k in ['checkin', 'checkout', 'checkin_year', 'checkin_month', 'checkin_monthday', 'checkout_year', 'checkout_month', 'checkout_monthday', 'group_adults', 'no_rooms']), "B170: both date forms, the group and the rooms")
    y, m, d = q['checkin'][0].split('-'); ok([q['checkin_year'][0], q['checkin_month'][0], q['checkin_monthday'][0]] == [y, str(int(m)), str(int(d))], "B170: the two date forms agree")
    ok('may ask for these again' not in bo['sub'] and 'ready to book' not in bo['sub'] and 'Availability not checked yet' in bo['sub'], f"B170/B171: no type-it-again message; availability not checked yet ({bo['sub']})")
    E("__t.sheet('pedit', 'stay')"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet') if page.locator('.sheet').count() else ''
    ok('ready to book' not in t.lower(), "B171: the stay's page never says ready to book")
    E("__t.sheet(null)")
    # B172: Val Thorens in October
    E("(() => { __t.st.d.where = 'Val Thorens'; __t.st.d.month = 'October'; __t.st.d.type = 'sten'; })()")
    h = E("__t.pbNeed('when')"); tx = re.sub('<[^>]+>', ' ', h)
    ok('Val Thorens is a ski resort: most hotels and lifts are closed in October' in tx and 'Go in December' in tx and 'Try Chamonix instead' in tx, f"B172 (rec 28: lifts open 21 Nov, so December): page 2 says it's closed in October, with the open months and a place that's open ({tx[:200]})")
    E("__t.ACT.seasonMonth('November')"); ok(E("__t.pbNeed('when')").count('closed in') == 0, "B172: picking an open month clears it")
    E("(() => { __t.st.d.where = 'Méribel'; __t.st.d.month = 'June'; })()"); ok('closed in June' in E("__t.pbNeed('when')"), "B172: Méribel (with its accent) in June is flagged too")
    E("(() => { __t.st.d.where = 'Prague'; __t.st.d.month = 'October'; })()"); ok('closed in' not in E("__t.pbNeed('when')"), "B172: a city is never flagged")
    # B173: joint sten do
    E("(() => { __t.st.d.type = 'sten'; __t.st.d.name = 'Jonny and Chloe'; __t.st.d.n = 2; __t.st.honPays = false; })()")
    ok(E("__t.honN()") == 2 and E("__t.N()") == 3, f"B173: both names and the organiser count: 3 people (N={E('__t.N()')})")
    src = open(os.path.join(os.path.dirname(HERE), 'index.html'), encoding='utf-8').read()
    ok(src.count('${goesFree()}') >= 6, "B173: 'go free' for two names wherever the guest of honour goes free")
    E("(() => { __t.st.d.name = 'Tom'; __t.st.d.type = 'stag'; })()"); ok(E("__t.honN()") == 1 and E("__t.N()") == 2, "a stag do still counts one")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
