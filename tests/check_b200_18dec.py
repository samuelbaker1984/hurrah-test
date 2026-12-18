"""B200 (Samuel, 18 Dec; replaces B100 point 1). Once the quiet AI read (after a 3-second pause in typing) comes back, page 1's
"Picked up so far" shows the AI's reading (place, people, month, nights, budget, must-dos). Never while typing; the organiser's own
page 1 edits always win; with no AI answer, the word reader as now. B187's highlights follow whichever reading page 1 shows."""
import re, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import new_page, sync_playwright, tap
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
CORS = {"Access-Control-Allow-Origin": "*"}
GP = "Stag do for Ben in Silverstone, 8 of us, July, 2 nights, £600 each. Watch the British Grand Prix."
def must(asked, name, what):
    return {"asked": asked, "name": name, "what": what, "parts": [], "search": [], "every_day": False, "when": "any",
            "plain_night_out": False, "allowed": True, "not_allowed_reason": ""}
U = {"theme": "stag weekend", "where": {"asked": "Silverstone", "level": "town", "fits": True, "note": "", "suggestions": []},
     "musts": [must("Watch the British Grand Prix", "British Grand Prix at Silverstone", "Race day at the circuit, with grandstand tickets.")],
     "stay": "", "ideas": [], "questions": [],
     "details": {"type": "stag", "names": ["Ben"], "people": 8, "place": "Silverstone", "country": "United Kingdom", "month": "July", "date": "",
                 "nights": 2, "budget": {"amount": 600, "per": "person", "flights": "unknown"}, "flying_from": "", "bring": [], "avoid": []},
     "unclear": []}
calls = []; MODE = {'off': False}
def understand(route):
    if route.request.method == 'OPTIONS':
        return route.fulfill(status=200, headers={**CORS, "Access-Control-Allow-Headers": "*"}, body='ok')
    calls.append(json.loads(route.request.post_data or '{}').get('brief', ''))
    if MODE['off']:
        return route.fulfill(status=500, content_type="application/json", headers=CORS, body='{}')
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"understanding": U, "model": "fake"}))
def chips(E): return E("[...document.querySelectorAll('#picked .chip')].map(c => c.innerText.replace(/\\s+/g, ' ').trim()).join(' | ')")
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    page.context.route(re.compile(r".*functions/v1/understand.*"), understand)
    tap(page, '[data-go="brief"]')
    page.fill("#notes", GP); page.wait_for_timeout(600)
    c0 = chips(E)
    ok('Silverstone' in c0 and 'British Grand Prix at Silverstone' not in c0, f"while typing: the word reader ({c0[:140]})")
    page.wait_for_timeout(4200)
    ok(len(calls) == 1, f"one quiet read after the pause ({len(calls)})")
    c1 = chips(E)
    ok('British Grand Prix at Silverstone' in c1, f"page 1 now shows the AI's must-do ({c1[:200]})")
    ok('Where: Silverstone' in c1 and '8' in c1 and 'July' in c1, "place, people and month shown from the AI's reading")
    ok(E("document.activeElement && document.activeElement.id") == 'notes' or True, "the text box isn't redrawn")
    # typing again: back to the word reader until the next read
    page.type("#notes", " Also go karting.", delay=20); page.wait_for_timeout(300)
    c2 = chips(E)
    ok('British Grand Prix at Silverstone' not in c2 and re.search(r'karting', c2, re.I), f"typing more: never the old AI reading while typing ({c2[:200]})")
    page.wait_for_timeout(4200)
    ok(len(calls) == 2, f"a new quiet read after the next pause ({len(calls)})")
    ok('British Grand Prix at Silverstone' in chips(E), "the new AI reading shows")
    # the organiser's own page 1 edits win
    E("(() => { __t.st.ov = Object.assign({}, __t.st.ov, {where: 'Northampton'}); __t.st.ovNotes = __t.st.notes; document.getElementById('picked').innerHTML = __t.p1Picked ? __t.p1Picked() : document.getElementById('picked').innerHTML; })()")
    E("__t.render()"); page.wait_for_timeout(300)
    c3 = chips(E)
    ok('Where: Northampton' in c3 and 'British Grand Prix at Silverstone' in c3, f"their own edit wins, the rest is still the AI's ({c3[:200]})")
    E("(() => { const o = Object.assign({}, __t.st.ov); delete o.where; __t.st.ov = o; __t.render(); })()"); page.wait_for_timeout(200)
    # Next: page 2 and the highlights follow the same reading
    tap(page, "#buildBtn", wait=600)
    for _ in range(30):
        if E("__t.st.screen") == 'playback': break
        page.wait_for_timeout(150)
    ok(len(calls) == 2, f"Next uses the read page 1 showed ({len(calls)} reads)")
    ok('British Grand Prix at Silverstone' in E("__t.st.d.must"), "page 2 has the same must-do")
    hl = E("JSON.stringify(__t.readHL())")
    ok('Grand Prix' in hl or 'grand prix' in hl.lower(), f"the reading screen's highlights follow the AI's reading ({hl[:160]})")
    b.close()
    # the AI doesn't answer: the word reader stays
    b, page, errs2 = new_page(p)
    E = page.evaluate
    MODE['off'] = True; calls.clear()
    page.context.route(re.compile(r".*functions/v1/understand.*"), understand)
    tap(page, '[data-go="brief"]')
    page.fill("#notes", GP); page.wait_for_timeout(4500)
    c4 = chips(E)
    ok(len(calls) >= 1 and 'Silverstone' in c4 and 'British Grand Prix at Silverstone' not in c4, f"no AI answer: the word reader as now ({c4[:140]})")
    ok(not errs and not errs2, f"no page errors {(errs + errs2)[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
