"""B314 and B315 (Samuel's phone tests, 29 Dec, and his note of 30 Dec, 07:58): partner answers that never reach the phone, bookable things when there's money left, and
What we heard showing everything the plan uses. Made-up products (Testville)."""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import new_page, sync_playwright, tap, screen
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
CORS = {"Access-Control-Allow-Origin": "*"}
PR = [("9401P1", "Testville Old Town Walking Tour", 22, 2000), ("9402P1", "Testville Team Games Afternoon", 49, 300), ("9403P1", "Testville Private Tasting Dinner", 160, 90), ("9404P1", "Testville Life Drawing Class", 46, 20)]
def server(mode, calls):
    def h(route):
        b = json.loads(route.request.post_data or "{}"); calls.append(b)
        if mode['v'] == 'lost' or (mode['v'] == 'once' and json.dumps(b, sort_keys=True) not in mode.setdefault('seen', set())):
            mode.setdefault('seen', set()).add(json.dumps(b, sort_keys=True)); return route.abort()
        if "info" in b: o = {"info": {c: {"type": "PER_PERSON", "max": 20, "cur": "GBP", "from": f, "sched": True, "opts": [{"t": "P", "d": [[1, None, f]], "open": 20, "last": None}]} for c, _, f, _ in PR if c in b["info"]}}
        elif "q" not in b: o = {"meet": {}}
        else: o = {"dest": {"id": "1", "name": "Testville", "km": 1}, "products": [{"code": c, "title": t, "from": f, "rating": 4.8, "reviews": n, "minutes": 90, "km": 1, "url": f"https://www.viator.com/en-GB/tours/x/x/d1-{c}"} for c, t, f, n in PR if not mode.get('only') or c in mode['only']]}
        route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"source": "viator", **o}))
    return h
def plan(p, brief, mode):
    b, page, errs = new_page(p, w=360, h=800); calls = []; page.context.route(re.compile(r".*functions/v1/viator.*"), server(mode, calls)); page.context.route(re.compile(r".*functions/v1/tiqets.*"), lambda r: r.abort() if mode['v'] == 'lost' else r.fulfill(status=200, content_type="application/json", headers=CORS, body='{"source":"tiqets","products":[]}'))
    page.click('[data-go="brief"]'); page.fill('#notes', brief); page.wait_for_timeout(300); tap(page, '#buildBtn', wait=900)
    for _ in range(60):
        if screen(page) == 'playback': break
        page.wait_for_timeout(250)
    for sel in ('[data-act="whereOk"]', '[data-act="budNone"]'):
        if page.locator(sel).count(): page.locator(sel).first.click(); page.wait_for_timeout(250)
    return b, page, errs, calls
def build(page):
    page.click('[data-act="toPlan"]'); page.wait_for_timeout(600)
    if page.locator('.sheet [data-act="travelPick"]').count(): page.locator('.sheet [data-act="travelPick"]', has_text='Train').first.click(); page.wait_for_timeout(600)
    for _ in range(100):
        if screen(page) == 'plan': break
        page.wait_for_timeout(400)
    page.wait_for_timeout(1500)
BOOK = "__t.allItems().filter(([k, x]) => x && x.aff && x.aff.url).map(([k, x]) => [x.aff.title, Math.round(x.p)])"
with sync_playwright() as p:
    # What we heard shows what the plan keeps to
    m = {'v': 'ok'}; b, page, errs, calls = plan(p, "Hen do for Priya in Cardiff, 10 of us, June, 2 nights, £300 each. Priya doesn't drink and one of us needs step-free access.", m)
    t = page.inner_text('#view'); ok('Priya doesn’t drink.' in t and 'Needs to be accessible.' in t, "What we heard says Priya doesn't drink, beside the access card")
    build(page); L = page.evaluate(BOOK); ok(len(L) >= 1 and page.evaluate("__t.share()") <= 331, f"with money left, something to book goes in ({L}, £{page.evaluate('Math.round(__t.share())')})"); ok(not any('Tasting' in x[0] for x in L), "never a tasting for someone who doesn't drink"); ok(not errs, f"no page errors ({errs[:2]})")
    page.evaluate("__t.go('playback')"); page.wait_for_timeout(200); page.locator('[data-drycard] [data-act="dryOff"]').click(); page.wait_for_timeout(200); ok(page.locator('[data-drycard]').count() == 0 and not page.evaluate("__t.dryHon()"), "Change takes it off"); b.close()
    # the first answer never arrives: asked again, and the plan is as it would have been
    m = {'v': 'once'}; b, page, errs, calls = plan(p, "Stag do for Tom in Cardiff, 8 of us, June, 2 nights, £300 each. Go-karting.", m); build(page); L = page.evaluate(BOOK); ok(len(L) >= 1, f"answers lost once: asked again, and there's something to book ({L})"); ok(not errs, f"no page errors ({errs[:2]})"); b.close()
    # nothing arrives at all, then the signal comes back
    m = {'v': 'lost'}; b, page, errs, calls = plan(p, "Stag do for Tom in Cardiff, 8 of us, June, 2 nights, £300 each. Go-karting.", m); build(page); ok(page.evaluate(BOOK) == [], "no answers: no made-up partner activity"); 
    k = page.evaluate("__t.allItems().find(([k, x]) => x && x.must)[0]"); page.evaluate("k => __t.sheet('itItem', k)", k); page.wait_for_timeout(3000); t = page.inner_text('.sheet')
    ok('None of our partners sell this here' not in t, "a search that got no answer is never 'None of our partners sell this here'"); r = page.evaluate("async k => { const c = __t.vtLoad ? 1 : 0; const it = __t.item(k); const v = await __t.ptSearch(__t.PARTNERS[0], k, it, ['go karting', 'karting'], 'Cardiff'); return [v.state, v.list.length]; }", k); ok(r == ['fail', 0], f"it counts as not checked ({r})")
    m['v'] = 'ok'; page.evaluate("() => { __t.st.sheet = null; __t.render(); }"); got = []
    for _ in range(40):
        got = page.evaluate(BOOK)
        if got: break
        page.wait_for_timeout(1000)
    ok(len(got) >= 1, f"once they answer, what they sell goes into the new plan by itself ({got})"); b.close()
    # one of an item's searches unanswered, the other found nothing
    m = {'v': 'ok'}; b, page, errs, calls = plan(p, "Stag do for Tom in Cardiff, 8 of us, June, 2 nights, £300 each. Go-karting.", m); n = {'i': 0}
    def half(route):
        q = json.loads(route.request.post_data or "{}").get('q', '')
        return route.abort() if q == 'karting' else route.fulfill(status=200, content_type="application/json", headers=CORS, body='{"source":"viator","dest":{"id":"1","name":"Cardiff","km":1},"products":[]}')
    page.context.unroute_all(); page.context.route(re.compile(r".*functions/v1/viator.*"), half); r = page.evaluate("async () => { const it = {n: 'Go-karting', mm: 'Go-karting', must: true, i: 'bolt', p: 45, h: 2}; const v = await __t.ptSearch(__t.PARTNERS[0], 'quad', it, ['go karting', 'karting'], 'Cardiff'); return v.state; }"); ok(r == 'fail', f"one search unanswered and nothing found: not 'none sell it' ({r})"); b.close()
    # nothing affordable: said on the plan
    m = {'v': 'ok', 'only': ['9403P1']}; b, page, errs, calls = plan(p, "Stag do for Tom in Cardiff, 8 of us, June, 2 nights, £240 each. Go-karting.", m); build(page); t = page.evaluate("__t.noBookTxt()"); L = page.evaluate(BOOK); ok(L == [] and 'use up the budget' in t and t in page.inner_text('#view'), f"nothing fits what's left: the plan says why ({t!r}, {L})"); b.close()
    # a swim, however it's put; and one the AI leaves out
    b, page, errs = new_page(p); E = page.evaluate; must = lambda s: E("t => __t.parse(t).must", s)
    for s, w in (("Hen do for Amy in London, 8 of us, June, 2 nights, £300 each. A swim in the Hampstead ponds.", 'swim in the hampstead ponds'), ("Hen do in London, 8 of us, June, £300 each, wild swimming at the ponds on Hampstead Heath", 'wild swimming at the ponds on hampstead heath'), ("Hen for Amy in London, 8 of us, June, 2 nights, £300 each, go wild swimming at Hampstead ponds then afternoon tea", 'wild swimming at hampstead ponds'), ("Hen do for Amy in Brighton, 8 of us, June. We want to go swimming in the sea", 'swimming in the sea')):
        r = must(s); ok(sum('swim' in x.lower() for x in r) == 1 and any(w in x.lower() for x in r), f"{w}: a must-do ({r})")
    for s in ("Stag do for Tom in Bath, 8 of us, a hotel with a swimming pool", "Hen do for Amy in Brighton, 8 of us, June, no swimming in the sea please", "Hen do for Amy in Brighton, bring swimwear"): r = must(s); ok(not any('swim' in x.lower() for x in r), f"not a must-do: {s[-30:]} ({r})")
    r = E("""() => { const s = __t.st; s.notes = 'Hen do for Amy in London, 8 of us, June, 2 nights, £300 each. Wild swimming at the Hampstead ponds and afternoon tea.'; s.chat = null; s.chatD = null; s.ov = {}; Object.assign(s.d, __t.parse(s.notes)); s.d.mustAI = {}; s.d.mustSel = {};
      __t.aiApply({where: {fits: true}, details: {type: 'hen', names: ['Amy']}, musts: [{name: 'Afternoon tea', asked: 'afternoon tea'}], ideas: []}); return s.d.must; }"""); ok(any('swim' in x.lower() for x in r) and sum('afternoon tea' in x.lower() for x in r) == 1, f"the AI leaves the swim out: it stays, and nothing is doubled ({r})")
    r = E("""() => { const s = __t.st; Object.assign(s.d, __t.parse(s.notes)); s.d.mustAI = {}; s.d.mustSel = {}; __t.aiApply({where: {fits: true}, details: {type: 'hen', names: ['Amy']}, musts: [{name: 'Open-water swim', asked: 'wild swimming at the Hampstead ponds'}, {name: 'Afternoon tea', asked: 'afternoon tea'}], ideas: []}); return s.d.must; }"""); ok(sum(('swim' in x.lower() or 'pond' in x.lower()) for x in r) == 1, f"and once when the AI has it in its own words ({r})"); b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
