"""B98–B101 (Samuel, Wed 16 Dec 05:43–05:57, "Build"):
B98 every error record says which screen it happened on (window.hurrahScreen gets the screen on each render) and the chat zip
    script loads with crossorigin, so its errors aren't hidden as "Script error.";
B99 "the Strip night out" in Albufeira is a night out on the Strip, never a strip club;
B100 the AI reads between page 1 and page 2: a quiet read starts once the organiser pauses typing (B200, 18 Dec: page 1 then shows it),
     Next uses it without a second read, and when the AI isn't sure what an activity means, page 2 offers its other readings;
B101 the reading screen has two steps, "Reading your brief" then "Interpreting your requests", no loading bar, and dots that
     count up (none, ., .., ...) and round again; a fixed "..." when the phone asks for less motion."""
import re, json, sys
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

ALB = "Hen do in Albufeira, in August, 2 nights. We want a proper party weekend: bottomless brunch and the Strip night out, plus a good dinner and a night out."
CORS = {"Access-Control-Allow-Origin": "*"}
def must(asked, name, what):
    return {"asked": asked, "name": name, "what": what, "parts": [], "search": [], "every_day": False, "when": "any",
            "plain_night_out": False, "allowed": True, "not_allowed_reason": ""}
U = {"theme": "hen weekend", "where": {"asked": "Albufeira", "level": "town", "fits": True, "note": "", "suggestions": []},
     "musts": [must("bottomless brunch", "Bottomless brunch", "A set brunch with unlimited drinks."),
               must("the Strip night out", "Night out on the Strip", "Bars and clubs on the town's main nightlife street."),
               must("a good dinner", "Group dinner", "A sit-down dinner for the group."),
               must("a night out", "Night out", "Bars and clubs, paid on the night.")],
     "stay": "", "ideas": [], "questions": [],
     "details": {"type": "hen", "names": [], "people": 0, "place": "Albufeira", "country": "Portugal", "month": "August", "date": "",
                 "nights": 2, "budget": {"amount": 0, "per": "unknown", "flights": "unknown"}, "flying_from": "", "bring": [], "avoid": []},
     "unclear": [{"asked": "the Strip night out", "readings": ["Night out on the Strip", "Strip club", "Not a must-do"]}]}
calls = []
def understand(route):
    if route.request.method == 'OPTIONS':
        return route.fulfill(status=200, headers={**CORS, "Access-Control-Allow-Headers": "*"}, body='ok')
    calls.append(json.loads(route.request.post_data or '{}').get('brief', ''))
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"understanding": U, "model": "fake"}))

with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    page.context.route(re.compile(r".*functions/v1/understand.*"), understand)
    # B99: the word reader
    d = E(f"__t.parse({ALB!r})")
    ok('The Strip night out' in d['must'] and not any('club' in m.lower() for m in d['must']), f"word reader: the Strip night out, never a strip club ({d['must']})")
    ok('Strip club' in E("__t.parse('Stag do in Riga. Paintball and a strip club.').must"), "a strip club is still a strip club")
    ok('Sunset bars' in E("__t.parse('Hen do in Ibiza. Sunset strip and a boat party.').must"), "the Sunset Strip is still Sunset bars")
    # B98: the screen goes with error records
    E("window.__scr = []; window.hurrahScreen = s => window.__scr.push(s)")
    tap(page, '[data-go="brief"]')
    ok('brief' in E("window.__scr"), f"each render tells the error records the screen ({E('window.__scr')[-3:]})")
    ok("sc.crossOrigin = 'anonymous'" in open('index.html').read(), "the chat zip script loads with crossorigin")
    # B100: a quiet read once typing pauses; page 1 doesn't change
    page.fill("#notes", ALB); page.wait_for_timeout(1500)
    ok(len(calls) == 0, f"no read while typing ({len(calls)})")
    page.wait_for_timeout(2600)
    ok(len(calls) == 1, f"one quiet read after a 3-second pause ({len(calls)})")
    page.wait_for_timeout(500)
    ok(E("__t.st.screen") == 'brief', "page 1 stays on screen")
    chips = E("[...document.querySelectorAll('#view .chip')].map(c => c.innerText.replace(/\\s+/g, ' ').trim()).join(' | ')")
    ok('Night out on the Strip' in chips, f"B200: page 1's chips now show the AI's reading ({chips[:160]})")
    page.wait_for_timeout(3500)
    ok(len(calls) == 1, f"no second quiet read for the same brief ({len(calls)})")
    # Next: no second read, page 2 straight away with the AI's reading
    t0 = E("Date.now()")
    tap(page, "#buildBtn", wait=300)
    for _ in range(30):
        if E("__t.st.screen") == 'playback': break
        page.wait_for_timeout(100)
    ms = E("Date.now()") - t0
    ok(E("__t.st.screen") == 'playback' and ms < 2500, f"Next goes to page 2 without waiting for a new read ({ms} ms)")
    ok(len(calls) == 1, f"Next used the quiet read ({len(calls)} reads)")
    v = page.inner_text('#view')
    ok('Night out on the Strip' in v, "page 2 shows the AI's reading: Night out on the Strip")
    ok('Did you mean something else?' not in v, "B136: page 2 doesn't ask whether our reading is right")
    tap(page, '[data-act="mustOpen"][data-arg*="trip"]', wait=400)
    v = page.inner_text('#view')
    ok('could also mean' in v and 'Strip club' in v, "B136: Change offers the other readings")
    tap(page, '[data-act="unclearPick"][data-arg$="|0"]', wait=400)
    v = page.inner_text('#view')
    ok('Strip club' in E("__t.st.d.must") and 'Did you mean something else?' not in v, f"picking another reading replaces it ({E('__t.st.d.must')})")
    # editing the brief after a quiet read: Next reads the new brief
    E("__t.go('brief')"); page.wait_for_timeout(300)
    page.fill("#notes", ALB.replace('2 nights', '3 nights')); tap(page, "#buildBtn", wait=300)
    for _ in range(40):
        if E("__t.st.screen") == 'playback': break
        page.wait_for_timeout(100)
    ok(len(calls) == 2, f"a changed brief is read again on Next ({len(calls)} reads)")
    # a quiet read is still running when they type more and tap Next: the new brief is read, not dropped
    E("__t.go('brief')"); page.wait_for_timeout(300)
    slow = []
    def understand_slow(route):
        if route.request.method == 'OPTIONS':
            return route.fulfill(status=200, headers={**CORS, "Access-Control-Allow-Headers": "*"}, body='ok')
        b = json.loads(route.request.post_data or '{}').get('brief', ''); slow.append(b)
        page.wait_for_timeout(2500 if len(slow) == 1 else 300)
        route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"understanding": U, "model": "fake"}))
    page.context.unroute(re.compile(r".*functions/v1/understand.*")); page.context.route(re.compile(r".*functions/v1/understand.*"), understand_slow)
    page.fill("#notes", ALB.replace('2 nights', '4 nights')); page.wait_for_timeout(3400)
    page.fill("#notes", ALB.replace('2 nights', '4 nights') + " Also a boat party.")
    E("window.__rs = []; const f0 = window.fetch; window.fetch = (u, o) => { if (String(u).includes('understand')) window.__rs.push(Date.now()); return f0(u, o); }; 0")  # 16 Dec: end with 0, or Playwright calls the function it gets back (fetch('undefined'))
    t1 = E("Date.now()"); tap(page, "#buildBtn", wait=300)
    for _ in range(80):
        if E("__t.st.screen") == 'playback': break
        page.wait_for_timeout(100)
    ok(len(slow) == 2 and 'boat party' in slow[1], f"typing more and tapping Next during a quiet read reads the new brief ({len(slow)} reads)")
    ok(E("__t.st.screen") == 'playback' and not E("__t.st.aiCut"), "page 2 shows the AI's reading of the new brief")
    rs = E("window.__rs")
    ok(len(rs) == 1 and rs[0] - t1 < 600, f"the new read starts at Next, without waiting for the old one ({[r - t1 for r in rs]} ms)")
    # B101: the reading screen
    E("__t.st.readT0 = Date.now(); __t.st.screen = 'reading'; __t.render()")
    seen = set(); txt = ''
    for _ in range(12):
        E("__t.render()"); txt = page.inner_text('#view'); seen.add(E("document.querySelector('.rdots').textContent")); page.wait_for_timeout(110)
    ok(page.locator('[role="progressbar"], .bar').count() == 0, "no loading bar")
    ok('Reading your brief' in txt and 'Reading your must-dos' not in txt and 'Working out prices' not in txt, "first step: Reading your brief")
    ok(seen >= {'', '.', '..', '...'}, f"the dots count up and round again ({sorted(seen)})")
    E("__t.st.readT0 = Date.now() - 3000; __t.render()")
    ok('Interpreting your requests' in page.inner_text('#view'), "second step: Interpreting your requests")
    page.emulate_media(reduced_motion='reduce')
    rs = set()
    for _ in range(6):
        E("__t.render()"); rs.add(E("document.querySelector('.rdots').textContent")); page.wait_for_timeout(110)
    ok(rs == {'...'}, f"less motion: a fixed ... ({rs})")
    ok(not errs, f"no page errors {errs}")

print("PASS" if not fails else f"FAIL {len(fails)}")
sys.exit(1 if fails else 0)
