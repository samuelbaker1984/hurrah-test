"""The weekend map is never a blank grey box (Samuel, 18 Dec 08:02: "it just lags on this screen doesn't give me a location of
any of my events on a map"). When no stop has a position the map shows the town with a note; a stop's position also comes
from the place found for it in the plan's search; the sample friends still show on the trip."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'x', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
LD = '/tmp/leafdl/node_modules/leaflet/dist/'
def leaf(route):
    u = route.request.url; f = u.split('/')[-1].split('?')[0]
    f = f.replace('.min.', '.'); path = LD + ('images/' + f if f.endswith('.png') else f)
    if os.path.exists(path): route.fulfill(path=path, headers={"Access-Control-Allow-Origin": "*"})
    else: route.fulfill(status=404, body='')
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    page.context.route(re.compile(r".*cdnjs.cloudflare.com/ajax/libs/leaflet/.*"), leaf)
    page.context.route(re.compile(r".*tile.openstreetmap.org/.*"), lambda r: r.fulfill(status=404, body=''))
    build(page, "Stag do for Tom in Krakow, 10 of us, May, 2 nights, £300 each. Go karting and a big night out.")
    # a plan where nothing carries a position of its own (as on Samuel's phone): no stay position, names not in our library
    E("""(() => { const S = __t.st.swaps || {}; Object.keys(S).forEach(k => { if (S[k]) { delete S[k].ll; S[k].sup = 'Zz ' + (S[k].sup || S[k].n || k); } });
      Object.values(__t.st.added || {}).forEach(d => (d || []).forEach(a => { if (a) { delete a.ll; a.sup = 'Zz ' + (a.sup || a.n); } })); __t.st.found = {}; })()""")
    P = json.loads(E("JSON.stringify(__t.wmapPins(null))"))
    E("__t.ACT.wmOpen()"); page.wait_for_timeout(1500)
    note = page.inner_text('#wmap')
    view = E("(() => { const e = document.querySelector('#wmap .leaflet-map-pane'); return !!e; })()")
    ok(view and 'map shows Krakow' in note, f"no positions ({len(P['pins'])} pins): the map shows the town with a note ({note[:90]!r})")
    # a found place's position is used when the item itself has none
    E("""(() => { const F = __t.st.found = {food: [{n: 'Zz Test Place', ll: [50.06, 19.94]}]}; const k = Object.keys(__t.st.swaps).find(k => __t.st.swaps[k] && __t.st.swaps[k].sup && !__t.st.swaps[k].partner && k !== 'stay'); __t.st.swaps[k].sup = 'Zz Test Place'; window.__k = k; })()""")
    P2 = json.loads(E("JSON.stringify(__t.wmapPins(null))"))
    ok(any(x['ll'] == [50.06, 19.94] for x in P2['pins']), "a stop takes the position of the place found for it")
    E("__t.ACT.timeTo(6)"); page.wait_for_timeout(400)
    ok(E("__t.locPeople().length") >= 1, "on the trip, the sample friends show even with no stay position")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
