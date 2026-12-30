"""Tuesday 22 Dec's builds from Samuel's 21 Dec tests and the 22 Dec requests:
B247 whose stag it is on page 1; B248 page 2 asks only whether the budget includes flights; B260 Skyscanner asks the airport first;
B251 the map link on the locked plan; B253 Playa d'en Bossa is a known place on page 2; B255 the surprise question before Invite, one
link or two; B259 "Book with Known for" never shows; B262 What happens next under the first plan; B263 the Premium screen and offers
(only places we'd email directly are counted); B264 what each pays if fewer come; B265 free cancellation; B266 the stay's rate advice."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import new_page, sync_playwright

FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)

def build(page, brief):
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    E(f"(() => {{ const t = {brief!r}; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.ACT.buildPlan(); }})()")
    for _ in range(120):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(1200)

with sync_playwright() as p:
    b, page, errs = new_page(p, 360, 800)
    E = page.evaluate

    # B247
    E("__t.go('brief')"); page.wait_for_timeout(200)
    page.fill('#notes', 'Stag do in Prague, 10 of us, June, 2 nights'); page.wait_for_timeout(900)
    ok('Whose stag is it? Add a name' in page.inner_text('#picked'), "B247: page 1 asks whose stag it is")
    page.fill('#notes', 'Stag do for Tom in Prague, 10 of us, June, 2 nights'); page.wait_for_timeout(900)
    ok('Whose stag' not in page.inner_text('#picked'), "B247: no name chip once the brief names him")

    # B248: page 2 never asks where they fly from
    t = "Hen do for Kate in Lisbon, 10 of us, June, 3 nights, £600 each including flights. Boat party."
    E(f"(() => {{ const t = {t!r}; __t.st.notes = t; __t.st.d = __t.parse(t); __t.st.d.from = null; __t.go('playback'); }})()"); page.wait_for_timeout(800)
    v = page.inner_text('#view')
    ok('Where are you flying from?' not in v, "B248: page 2 doesn't ask the airport")

    # B253: a resort we know counts as known
    ok(E("__t.knownPlace(\"Playa d'en Bossa\")") and E("__t.knownPlace('Platja d’en Bossa')"), "B253: Playa d'en Bossa is a known place (LIBOF)")

    # B265
    ok(E("__t.cxlTxt({flags: ['FREE_CANCELLATION']})") == 'Free cancellation' and E("__t.cxlTxt({flags: []})") == '', "B265: Viator's flag gives 'Free cancellation'; none without it")
    ok(E("__t.cxlTxt({cancel: {policy: 'before_date', window: 24}})") == 'Can be cancelled' and E("__t.cxlTxt({cancel: {policy: 'never'}})") == '', "B265: Tiqets' policy: 'Can be cancelled', nothing for never")

    # B262: What happens next on the first plan, each opening the example
    build(page, "Hen do for Kate in Lisbon, 10 of us, June, 3 nights, £600 each. Boat party and a cocktail class.")
    E("__t.st.signed = false; __t.go('plan')"); page.wait_for_timeout(400)
    v = page.inner_text('#view')
    ok(page.locator('#view [data-sheet="nextSteps"]').count() == 1 and 'What happens next' in v, "B262: What happens next is one row under the first plan (27 Dec)")
    page.click('#view [data-sheet="nextSteps"]'); page.wait_for_timeout(300)
    ok(page.locator('.sheet [data-act="exSee"]').count() == 6, "B262: it opens steps 3 to 8")
    ok('the kitty' not in ' '.join(E("__t.NEXTSTEPS().map(x => x[1])")).lower(), "B263 A: no 'the kitty' in the steps")
    page.locator('.sheet [data-act="exSee"]').nth(2).click(); page.wait_for_timeout(500)
    ok(E("__t.st.example") is True and E("__t.st.screen") == 'bookings', "B262: a step opens the example at that step")
    E("__t.ACT.exClose()"); page.wait_for_timeout(300)
    ok(E("__t.st.screen") == 'plan' and E("__t.st.example") is False and 'Lisbon' in (E("__t.st.d.where") or ''), "B262: closing the example comes back to the first plan")

    # B253: a plain free afternoon is never shown as a thing
    E("(() => { const k = __t.DAYS()[1][1].find(x => x === 'aft') || 'aft'; __t.st.swaps[k] = {n: 'Free afternoon', s: 'Explore Lisbon · Nothing to book', p: 0, i: 'sun', free: true, found: true}; })()")
    ok(not any(x == 'Free afternoon' for d in E("__t.DAYS().map((_, di) => __t.dayItems(di).map(([k, it]) => it.n))") for x in d), "B253: no 'Free afternoon' row in the plan")

    # B266: the stay's rate advice until locked
    E("__t.sheet('pedit', 'stay')"); page.wait_for_timeout(400)
    sh = page.inner_text('.sheet') if page.locator('.sheet').count() else ''
    ok('Choose a rate with free cancellation' in sh, "B266: the rate advice by the Booking.com button")
    E("__t.st.sheet = null; __t.render()")

    # B264 and B257: Lock page
    E("__t.ACT.timeTo(3)"); page.wait_for_timeout(300)
    E("(() => { const s = __t.allItems().find(([k]) => k === 'stay'); if (s) { s[1].stype = 'apt'; } })()")
    f = E("__t.fewerOf()")
    E("__t.go('lock')"); page.wait_for_timeout(300); v = page.inner_text('#view')
    ok('What locking means' in v and page.locator('[data-sheet="lockMeans"]').count() == 1, "B257/L3: what locking means behind one link")
    E("__t.st.sheet = 'lockMeans'; __t.render()"); page.wait_for_timeout(200); sv = page.inner_text('.sheet').lower(); E("__t.st.sheet = null; __t.render()")
    ok('the app does' in sv and 'you do' in sv, "B257: the link shows what the app does and what you do")
    E("__t.tabTo('group')"); page.wait_for_timeout(200); gv0 = page.inner_text('#view'); E("__t.go('lock')"); page.wait_for_timeout(200)
    ok("Who's coming?" in gv0 or 'Who’s coming?' in gv0, "B256/L3: the names list is on the Group tab")
    if f: ok(f"With {f['n']} going: about £" in v, f"B264: what each pays with fewer going ({f})")
    E("__t.go('invite')"); page.wait_for_timeout(300)
    ok('Who’s answered' not in page.inner_text('#view'), "B256: Invite has no 'Who's answered' before locking")

    # B255: the question before Invite, then one link or two
    E("__t.ACT.timeTo(2)"); page.wait_for_timeout(300)
    E("window.__noHonAsk = false")
    E("(() => { __t.st.honSees = null; __t.st.honMode = null; __t.st.honSeesBrief = ''; __t.st.sheet = null; __t.go('invite'); })()"); page.wait_for_timeout(500)
    ok(E("__t.st.sheet") == 'honAsk', "B255: Invite opens with the surprise question")
    page.locator('.sheet [data-act="honMode"][data-arg="none"]').click(); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('everyone coming' in v.lower() and page.locator('#invHon').count() == 0 and 'group chat' not in v, "B255: no surprises: one link for everyone, never 'group chat'")
    E("__t.st.viewAs = 'friend'; __t.st.gStep = 0; __t.go('guest')"); page.wait_for_timeout(300)
    gv = page.inner_text('#view')
    ok(re.search(r'Are you \w+\?', gv) is not None, "B255: the one link asks the stag or hen if it's them")
    E("__t.st.viewAs = 'back'; __t.st.honMode = 'all'; __t.st.honSees = 'dates'; __t.go('invite')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('own link' in v.lower() and 'everyone else' in v.lower() and page.locator('#invHon').count() == 1, "B255: a surprise: the warning (in the group's box, L8), then two boxes")

    # B263: Premium screen and offers
    E("__t.ACT.timeTo(4)"); page.wait_for_timeout(300)
    mN = E("__t.mailN()")
    partner = E("__t.bkItems().filter(([k, it]) => __t.bookOn(k, it)).length")
    E("__t.go('premium')"); page.wait_for_timeout(400); v = page.inner_text('#view')
    ok('£9.99 once, for the whole group' in v and page.locator('#view [data-premtable]').count() == 1, "B326.18: Premium: the price, then Free and Premium side by side")
    ok((f"We email the {mN} place" in v) if mN else ('We email' not in v), f"B263 C: the email line counts only places we'd email directly ({mN}; {partner} booked through partners)")
    bb = page.locator('#view [data-sheet="gpay"]').bounding_box()
    ok(bb and bb['y'] + bb['height'] <= 800, "B263 B: the main button on screen at 360x800")
    # terms (Samuel, 23 Dec 11:49): the right-to-cancel sentence above the buy button, before payment, on screen with it
    pc = page.locator('#view #premCancel')
    ok(pc.count() == 1 and 'lose your 14-day right to cancel' in pc.inner_text() and pc.bounding_box()['y'] > bb['y'] and pc.bounding_box()['y'] + pc.bounding_box()['height'] <= 800, "Terms: 'Starts as soon as you buy it…' beside the buy button, in view with it (B326.18)")
    E("__t.st.pass = false; __t.st.offSeen = {}; __t.go('bookings')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok(('Premium can email' in v) == (mN > 0), "B263: the Bookings offer only when there are places to email")
    if mN:
        page.locator('[data-act="offNo"][data-arg="book"]').click(); page.wait_for_timeout(200)
        ok('Premium can email' not in page.inner_text('#view'), "B263: Not now hides the offer")

    # B251: the map link on the locked plan's Plan and costs
    E("__t.go('plan')"); page.wait_for_timeout(300)
    ok(page.locator('[data-act="wmOpen"]').count() >= 1, "B251: See the weekend on a map on the locked plan")

    # B259: never "Book with Known for"
    ok('Book with Known for' not in E("document.body.innerHTML"), "B259: no 'Book with Known for'")
    ok(E("__t.R.bookings().h.includes('Book with Known for')") is False, "B259: not on Bookings either")

    ok(not errs, f"no page errors ({errs[:3]})")
    b.close()

print(f"\n{len(FAILS)} failed" if FAILS else "\nall passed")
sys.exit(1 if FAILS else 0)
