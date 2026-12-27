"""Release check, 11 Dec (Samuel agreed three fixes before the 18:00 build), testing log 433-435: on a real hen do
(Chris going, Dave a maybe, Priya out, Sarah the guest of honour) the Photos preview shows only real people going,
the paying count is the same everywhere, and the lock screen counts the guest of honour. Run from the repo root."""
import re
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

REAL = """(() => { const w = __t.pollList(); __t.st.d = {...__t.st.d, name:'Sarah', type:'hen'}; __t.st.orgName = 'Sam'; __t.st.members = [
  {id:'m1', name:'Chris Evans', rsvp:'yes', answers:{weeks:{[w[0]]:'yes', [w[1]]:'yes', [w[2]]:'yes'}}},
  {id:'m2', name:'Dave', rsvp:'maybe', answers:{weeks:{[w[0]]:'maybe', [w[1]]:'maybe', [w[2]]:'maybe'}}},
  {id:'m3', name:'Priya', rsvp:'no', answers:{weeks:{[w[0]]:'no', [w[1]]:'no', [w[2]]:'no'}}}]; __t.st.honPays = false; __t.render(); })()"""

with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(2)"); page.wait_for_timeout(400)
    page.evaluate(REAL); page.wait_for_timeout(200)
    w0 = page.evaluate("__t.pollList()[0]")
    g = page.evaluate(f"__t.goingFor('{w0}')")
    ok('TS' in g and 'SB' in g and len(g) == 3, f"435 The guest of honour is always counted as going ({g})")
    ok(page.evaluate(f"__t.payN(__t.goingFor('{w0}'))") == 2, "434 Two paying: you and Chris (Sarah goes free)")
    page.evaluate("__t.go('results')"); page.wait_for_timeout(300)
    page.locator('#view [data-act="resOpen"]').first.click(); page.wait_for_timeout(250)  # 27 Dec: tap a weekend for its price and names
    v = page.inner_text('#view')
    ok('for the 1 paying' not in v and 'for the 2 paying' in v, f"434 Dates screen: 'for the 2 paying' ({re.findall(r'for the \\d+ paying', v)[:3]})")
    page.evaluate(f"__t.st.d.budget = 50; __t.sheet('overWk', '{w0}')"); page.wait_for_timeout(300)
    sh = page.evaluate("(document.querySelector('.sheet') || {}).innerText || ''")
    ok('for the 1 paying' not in sh and ('for the 2 paying (Sarah goes free)' in sh or 'over' not in sh), f"434 Over-budget sheet: the same count ({re.findall(r'for the \\d+ paying[^.]*', sh)[:2]})")
    page.evaluate("__t.st.sheet = null; __t.render()")

    # lock: Sarah counted, not under "Not on the list"; she hasn't answered
    page.evaluate(f"__t.st.date = '{w0}'; __t.go('lock')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    nl = v[v.find('Not counted'):].split('\n')[0] if 'Not counted' in v else ''
    ok('Sarah' not in nl, f"435 Lock: Sarah isn't under Not on the list ({nl!r})")
    ok('Sarah goes free' in v and 'Sarah hasn’t said which weekends work yet' in v, "435 Lock: Sarah goes free, and hasn't said which weekends work yet")
    ok(re.search(r'Priya[^;]*can’t make it', nl) is not None, "Lock: Priya is still under Not on the list")
    ok(page.evaluate('__t.payN(__t.yesIds())') == 2 and (page.evaluate('__t.yesIds().length') == page.evaluate('__t.C().going') or re.search(r'\d+ going · ', v) is not None), "434 Lock: 2 paying once locked, and Lock says what locking now counts (rec 4, 25 Dec)")

    # photos preview: only Sarah and the people going, once each, no one made up
    page.evaluate("__t.ACT.lock ? 0 : 0; __t.st.pass = false; __t.tabTo('photos')"); page.wait_for_timeout(300)
    prev = page.evaluate("__t.phPrev().filter(x => !x.noFace).map(x => x.by)")
    gi = set(page.evaluate("__t.yesIds()")) | {"TS"}
    ok(len(prev) == len(set(prev)) and set(prev) <= gi and 'TS' in prev, f"433 Photos preview: Sarah and the people going, once each ({prev})")
    html = page.inner_html('#view')
    ok('>LH<' not in html and '>PR<' not in html and '>DA<' not in html and '>RK<' not in html, "433 No made-up or not-going faces (LH, PR, DA)")
    ok(not errs, f"No page errors: {errs}")
    b.close()

print("\nFAILED:" if fails else "\nAll passed", fails if fails else "")
