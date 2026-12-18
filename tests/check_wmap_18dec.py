"""The weekend map (Launch plan 18-27 Dec; Samuel, 18 Dec 06:51: start it now): every stop with a position, numbered in time
order with one colour per day; the stay; a Google Maps link per day through its stops; places with no position listed, never
guessed; live location on the trip days only, off until switched on, with a last-seen time."""
import os, sys, re, json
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
    page.context.route(re.compile(r".*cdnjs.cloudflare.com/ajax/libs/leaflet/.*"), lambda r: r.fulfill(status=404, body=''))
    page.context.route(re.compile(r".*tile.openstreetmap.org/.*"), lambda r: r.fulfill(status=404, body=''))
    build(page, "Stag do for Tom in Krakow, 10 of us, May, 2 nights, £300 each. Go karting and a big night out.")
    P = json.loads(E("JSON.stringify(__t.wmapPins(null))"))
    ok(len(P['pins']) >= 3 and P['stay'], f"pins for the stops with a position, and the stay ({len(P['pins'])} pins)")
    ok([x['num'] for x in P['pins']] == list(range(1, len(P['pins']) + 1)), "numbered 1, 2, 3… in order")
    days = [x['di'] for x in P['pins']]
    ok(days == sorted(days), "in day order")
    for d in set(days):
        T = [x['t'] for x in P['pins'] if x['di'] == d and x['t']]
        key = lambda t: (int(t[:2]) + (24 if int(t[:2]) < 6 else 0)) * 60 + int(t[3:5])
        ok([key(t) for t in T] == sorted(key(t) for t in T), f"day {d}: in time order {T}")
    ok(len(set(x['col'] for x in P['pins'] if x['di'] == 0)) <= 1 and len(set(x['col'] for x in P['pins'])) == len(set(days)), "one colour per day")
    ok(all(x['k'] != 'stay' for x in P['pins']) and all(x['k'] for x in P['none']), "places with no position are listed, not placed")
    one = json.loads(E("JSON.stringify(__t.wmapPins(1))"))
    ok(all(x['di'] == 1 for x in one['pins']) and one['pins'] and one['pins'][0]['num'] == 1, "one day: only that day's stops, numbered from 1")
    u = E("__t.wmapDayUrl(1)")
    ok(u.startswith('https://www.google.com/maps/dir/?api=1&origin=') and 'travelmode=walking' in u and f"{P['stay']['ll'][0]},{P['stay']['ll'][1]}" in u, "a day opens in Google Maps from the stay through its stops")
    E("__t.ACT.wmOpen()"); page.wait_for_timeout(1200)
    v = page.inner_text('#view')
    ok('On the map' in v and 'Every day' in v and 'Saturday' in v, "map screen with day tabs")
    ok('Open Friday in Google Maps' in v or 'Open Saturday in Google Maps' in v, "an Open in Google Maps button per day")
    ok('Not on the map yet' in v, "places without an address are named under the map")
    ok("map couldn’t load" in v.lower() or 'couldn’t load' in v, "if the map can't load, it says so and the list still works")
    ok('Share where I am' not in v and E("__t.locPeople().length") == 0, "before the trip: no live location")
    E("__t.ACT.wmDay('2')"); page.wait_for_timeout(300); v2 = page.inner_text('#view')
    ok('Open Sunday in Google Maps' in v2 and 'Open Saturday in Google Maps' not in v2, "a day tab shows that day only")
    # on the trip
    E("__t.ACT.timeTo(6)"); page.wait_for_timeout(400); E("__t.ACT.wmOpen()"); page.wait_for_timeout(400)
    v3 = page.inner_text('#view')
    ok('Share where I am' in v3 and E("!!__t.st.locShare") is False, "on the trip: the switch, off until switched on")
    ok('Last seen' in v3, "the people sharing show with a last-seen time")
    page.click('[data-act="locToggle"]'); page.wait_for_timeout(300)
    ok(E("__t.st.locShare") is True and page.get_attribute('[data-act="locToggle"]', 'aria-checked') == 'true', "switching it on")
    page.click('[data-act="locToggle"]'); page.wait_for_timeout(300)
    ok(E("__t.st.locShare") is False and 'Stopped sharing' in page.inner_text('body'), "and off again, which deletes your position")
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300); E("__t.go('itin')"); page.wait_for_timeout(300)
    ok('See the weekend on a map' in page.inner_text('#view'), "the itinerary links to the map")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
