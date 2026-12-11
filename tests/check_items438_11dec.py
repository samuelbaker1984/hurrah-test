"""11 Dec (Samuel, 14:37, items 438-441): one must-do per thing (the AI's reading joins it); the place we suggested is
looked for on partners first and shown first, with the same kind of thing as alternatives and never anything else;
Premium's emailing is 'Coming in January' with writing to them now; Mark as booked asks what was booked."""
import sys, re, json
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
V = lambda c, t, f, r, n: {'code': c, 'title': t, 'from': f, 'currency': 'GBP', 'rating': r, 'reviews': n, 'minutes': 240, 'url': f'https://www.viator.com/en-GB/tours/x/{c}'}
AQUA = V('A1', 'Aqualandia Water Park Benidorm Entrance Ticket', 30.0, 4.4, 900)
NATURA = V('N1', 'Aqua Natura Benidorm Water Park Ticket', 22.0, 4.1, 300)
CAVE = V('C1', 'Excursion to the Cova Tallada with optional swimming stop Denia', 8.0, 3.2, 68)
mode = {'v': 'with'}
asked = []
def fake_viator(route):
    if route.request.method == 'OPTIONS':
        return route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body="ok")
    try: asked.append(json.loads(route.request.post_data or '{}'))
    except Exception: asked.append({})
    prods = [CAVE, NATURA] + ([AQUA] if mode['v'] == 'with' else [])
    route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"},
                  body=json.dumps({'source': 'viator', 'env': 'live', 'dest': {'id': '1', 'name': 'Benidorm', 'url': ''}, 'total': len(prods), 'products': prods, 'tried': []}))
IT = "{n:'Sightseeing: Aqualandia water park', sup:'Aqualandia water park', found:true, i:'bolt', p:25, s:'1 km away'}"

def setup(p):
    b, page, errs = new_page(p)
    page.context.route(re.compile(r".*functions/v1/viator.*"), fake_viator)
    page.evaluate("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    page.evaluate(f"__t.st.pass = false; __t.st.added[1] = [{IT}]; __t.go('plan'); __t.render()")
    for _ in range(40):
        if page.evaluate("(__t.VTC[__t.vtKey('a1_0', __t.item('a1_0'))] || {}).done"): break
        page.evaluate("__t.render()"); page.wait_for_timeout(250)
    return b, page, errs

with sync_playwright() as p:
    b, page, errs = new_page(p)
    # 438: the AI's "Cocktail class" joins "Cocktails"; no second entry
    r = page.evaluate("""(() => { const d = __t.st.d; d.must = ['Cocktails']; d.mustAI = {}; d.mustSel = {};
      __t.aiApply({where:{fits:true}, musts:[{name:'Cocktail class', asked:'cocktails', desc:'A group lesson'}], ideas:[]});
      return {must: d.must.slice(), ai: Object.keys(d.mustAI)}; })()""")
    ok(r['must'] == ['Cocktails'], f"one must-do, not two ({r['must']})")
    ok(r['ai'] == ['Cocktails'], f"the AI's reading belongs to Cocktails ({r['ai']})")
    page.evaluate("__t.go('playback'); __t.render()"); page.wait_for_timeout(200)
    t = page.inner_text('#view')
    ok(t.count('Cocktail class') <= 1 and 'Which do you mean' not in t, "the must-dos card shows it once, with no question once understood")
    # an unrelated AI must-do is still added
    r = page.evaluate("""(() => { const d = __t.st.d; d.must = ['Cocktails']; d.mustAI = {};
      __t.aiApply({where:{fits:true}, musts:[{name:'Go-karting', asked:'karting'}], ideas:[]}); return d.must.slice(); })()""")
    ok('Go-karting' in r, f"a different must-do from the AI is still added ({r})")
    b.close()

    # 440: grading
    b, page, errs = new_page(p)
    g = lambda t: page.evaluate(f"__t.ptGrade('x', {IT}, {json.dumps(t)})")
    ok(g(AQUA['title']) == 2, "our suggestion on Viator counts as it (2)")
    ok(g(NATURA['title']) == 1, "another water park is the same kind of thing (1)")
    ok(g(CAVE['title']) == 0, "a cave excursion is never shown for a water park (0)")
    ok(page.evaluate(f"__t.ptIsM('x', {IT}, 1)") is True and page.evaluate(f"__t.ptIsM('x', {IT}, 0)") is False, "15:12, activity first: the same kind of thing from a partner is a match for what we suggest too")
    ok(page.evaluate("__t.ptIsM('x', {n:'Quad biking', must:true, mm:'Quad biking', sup:'Santa Ponsa Quad Tours', found:true, i:'bolt', p:60}, 1)") is True, "for a must-do, the same kind of thing is a match")
    b.close()

    # Viator sells our suggestion: it comes first, labelled; others below; the cave never
    asked.clear(); mode['v'] = 'with'
    b, page, errs = setup(p)
    qs = [a.get('q') for a in asked]
    ok('Aqualandia water park' in qs and 'Sightseeing' not in qs and qs.index('Aqualandia water park') < qs.index('water park'), f"the place we suggested is searched first, and never a vague 'Sightseeing' ({qs})")
    page.evaluate("__t.sheet('pedit', 'a1_0'); __t.ACT.vtOpen('a1_0')"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    tl = t.lower()
    ok('our suggestion' in tl and tl.find('aqualandia water park benidorm') < tl.find('other options on viator') < tl.find('aqua natura'), f"our suggestion first and labelled, then other options ({t[:500]!r})")
    it = page.evaluate("__t.item('a1_0')")
    ok(it['n'] == AQUA['title'] and it.get('aff') and it['p'] == 30, f"the plan shows Viator's listing of the place, at its price ({it['n']}, £{it['p']})")
    ok('Cova Tallada' not in t, "nothing of a different kind")
    # 441: Mark as booked asks what was booked; the address follows the choice
    page.evaluate("__t.st.bkDraft = {k:'a1_0', via:'Viator', what: 'Aqua Natura Benidorm Water Park Ticket', paid:true}; __t.st.peView = 'book'; __t.render()"); page.wait_for_timeout(200)
    t = page.inner_text('.sheet')
    ok('what did you book?' in t.lower() and 'Sightseeing: Aqualandia water park: ' not in t, f"a plain heading and 'What did you book?' ({t[:300]!r})")
    opts = page.evaluate("[...document.querySelectorAll('#bkWhat option')].map(o => [o.value, o.textContent, o.selected])")
    ok(any('(our suggestion)' in o[1] for o in opts) and opts[-1][1] == 'Something else' and any(o[2] and 'Aqua Natura' in o[1] for o in opts), f"Viator's options, our suggestion and Something else; the one they opened is chosen ({opts})")
    ok(page.input_value('#bkAddr') == '', "no address assumed for a Viator booking")
    ours = [o[0] for o in opts if '(our suggestion)' in o[1]][0]
    ok(any(o[0] == 's' and 'booked with them directly' in o[1] for o in opts), f"the local place is there to pick, booked directly ({opts})")
    page.select_option('#bkWhat', ours); page.wait_for_timeout(150)
    ok(page.input_value('#bkAddr') == '', "choosing our suggestion (on Viator) assumes no address")
    page.select_option('#bkWhat', 's'); page.wait_for_timeout(150)
    ok(page.input_value('#bkAddr') == 'Aqualandia water park', "choosing the place, booked directly, fills its address")
    page.select_option('#bkWhat', 'o'); page.wait_for_timeout(150)
    ok(page.is_visible('#bkWhatTxt'), "Something else opens a box to type it")
    page.fill('#bkWhatTxt', 'Terra Mitica tickets'); page.fill('#bkTime', '11:00')
    page.evaluate("__t.ACT.bkSave('a1_0')"); page.wait_for_timeout(300)
    w = page.evaluate("Object.values(__t.st.bkInfo || {}).map(x => x.what)")
    ok('Terra Mitica tickets' in w, f"what they typed is saved as what was booked ({w})")
    b.close()

    # Viator doesn't sell the place: its best water park within budget is the suggestion; the place, booked directly, second
    asked.clear(); mode['v'] = 'without'
    b, page, errs2 = setup(p)
    it = page.evaluate("__t.item('a1_0')")
    ok(it['n'] == NATURA['title'] and it['p'] == 22 and 'On Viator' in it['s'], f"the plan suggests Viator's water park within budget ({it['n']}, {it['s']})")
    ok(page.evaluate("__t.bookOn('a1_0', __t.item('a1_0')).via") == 'Viator', "booked on Viator")
    page.evaluate("__t.sheet('pedit', 'a1_0')"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok(t.find('Book on Viator') > -1 and t.find('Or book with Aqualandia water park directly') > t.find('Book on Viator') and 'See it on Google Maps' not in t, f"Viator first, then the local place directly ({t[:500]!r})")
    page.evaluate("__t.ACT.ctOpen('a1_0')"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok('Coming in January: Premium emails them for you' in t and 'Write to them' in t and 'Contact Aqualandia water park' in t, f"439: Coming in January, and write to them now ({t[:400]!r})")
    page.evaluate("__t.ACT.vtOpen('a1_0')"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok('Aqua Natura' in t and 'Cova Tallada' not in t and 'Or book with Aqualandia water park directly' in t, f"Viator's list with booking the place directly offered ({t[:500]!r})")
    page.evaluate("__t.st.affPick = {}; __t.st.added[1][0].p = 10; __t.render()")
    ok(page.evaluate("__t.ptPick('a1_0', __t.item('a1_0'), __t.VTC[__t.vtKey('a1_0', __t.item('a1_0'))].list)") is None, "nothing picked when every listing is over budget")
    ok(page.evaluate("__t.affOk('x', {n:'Dinner', i:'fork', p:25, found:true, sup:'La Murada'})") is False and page.evaluate("__t.affOk('x', {n:'Night out', i:'moon', p:20, kitty:true})") is False, "meals and nights out stay local")
    b.close()
    ok(not errs and not errs2, f"no page errors {(errs + errs2)[:2]}")
print("\n" + ("All passed" if not fails else f"{len(fails)} failed")); sys.exit(1 if fails else 0)
