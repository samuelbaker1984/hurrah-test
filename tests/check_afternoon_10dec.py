"""Samuel's 10 Dec midday test (12:27–12:28): the account menu's arrows on the right and its two deletes apart; your
initials on every page once signed in; both invite links at the top; the brief's chips can be changed, removed and added
to; going back keeps your place; flights say plainly when live prices are switched off."""
import json
import re

from common import new_page, sync_playwright

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.set_viewport_size({"width": 412, "height": 900})

    # 1. account menu
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.members = []; __t.st.orgName = 'Brian'; __t.st.signed = true; __t.st.email = 'brian@example.org'; __t.sheet('acct')"); page.wait_for_timeout(300)
    gaps = page.evaluate("""(() => [...document.querySelectorAll('.sheet .item')].filter(e => e.querySelector('svg') && !e.innerText.includes('Start a new one')).map(e => { const a = [...e.querySelectorAll('svg')].pop(); return Math.round(e.getBoundingClientRect().right - a.getBoundingClientRect().right); }))()""")
    ok(gaps and max(gaps) <= 8, f"Account menu: every arrow sits on the right ({gaps})")
    order = page.evaluate("""(() => { const t = document.querySelector('.sheet').innerText; return [t.indexOf('Delete your'), t.indexOf('Help and privacy'.toUpperCase()) >= 0 ? t.indexOf('HELP AND PRIVACY') : t.indexOf('Help and privacy'), t.lastIndexOf('Delete your account')]; })()""")
    cards = page.evaluate("""(() => { const c = [...document.querySelectorAll('.sheet .card')]; const a = c.findIndex(x => x.innerText.includes('Delete your stag do')); const b = c.findIndex(x => x.innerText.includes('Delete your account')); return [a, b]; })()""")
    ok(cards[0] >= 0 and cards[1] >= 0 and cards[0] != cards[1] and order[1] < order[0] < order[2], f"Account menu: the two deletes are in separate boxes, both below Help and privacy (night run 26 Dec, L8) ({cards}, {order})")

    # 2. initials on every page once signed in
    page.evaluate("__t.st.sheet = null; __t.go('brief')"); page.wait_for_timeout(300)
    ok(page.locator('#view .top [aria-label="Your account"]').count() == 1, "Signed in: initials top right on the brief")
    page.evaluate("__t.go('playback')"); page.wait_for_timeout(300)
    ok(page.locator('#view .top [aria-label="Your account"]').count() == 1, "...and on What we heard")
    page.evaluate("__t.st.signed = false; __t.render()"); page.wait_for_timeout(200)
    ok(page.locator('#view .top [aria-label="Your account"]').count() == 0, "Not signed in: no initials")
    page.evaluate("__t.st.signed = true; __t.go('start')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok(page.locator('#view [aria-label="Your account"]').count() == 1 and 'I already have an account' not in v, "Start page when signed in: initials, no 'I already have an account'")

    # 3. invite: both links at the top
    page.evaluate("__t.ACT.timeTo(2)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.members = []; __t.st.honMember = null; __t.render(); __t.go('invite')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    hon = page.evaluate("__t.st.d.name")
    # screens review (27 Dec): one card for everyone else, then his own card
    i1, i2, i3 = v.find('Your friends'), v.find(f'{hon}\n'), v.find('Who’s answered')
    ok(0 <= i1 < i2 and i3 == -1, f"Invite: the group's link, then {hon}'s own link; who's answered only once the list is locked (B256) ({i1}, {i2}, {i3})")
    ok(page.locator('#view [data-lkrow]').count() == 2 and page.locator('#view [data-act="share"], #view [data-sheet="orgNameAsk"]').count() >= 1 and ('Sees ' in v or 'Choose what to show' in v or 'Just the dates' in v), "Invite: each link says who it's for, with its own button (B225: what he sees is asked first)")
    # 4. the brief's chips
    page.evaluate("__t.ACT.restart && __t.ACT.restart()"); page.wait_for_timeout(300)
    page.evaluate("__t.st.sheet = null; __t.go('brief')"); page.wait_for_timeout(300)
    page.fill('#notes', "Tom's stag, 10 of us, Prague in May, go-karting"); page.wait_for_timeout(500)
    chip = page.locator('#view [data-act="ovList"][data-arg="must"]')
    ok(chip.count() == 1, "The Must-dos chip opens the list")
    chip.click(); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    first = page.evaluate("__t.st.d.must[0]")
    ok(first and first in t and 'Change' in t and 'Remove' in t and page.locator('.sheet #listAdd').count() == 1, f"The list shows each must-do with Change and Remove, and an Add box ({first})")
    page.fill('.sheet #listAdd', 'Paintball'); page.click('.sheet [data-act="listAdd"]'); page.wait_for_timeout(300)
    musts = page.evaluate("__t.effD().must")
    ok('Paintball' in musts and first in musts, f"Add another: both kept ({musts})")
    page.click(f'.sheet [data-act="listDel"][data-arg="must|0"]'); page.wait_for_timeout(300)
    musts = page.evaluate("__t.effD().must")
    ok(first not in musts and 'Paintball' in musts, f"Removing the one the text gave sticks ({musts})")
    page.click('.sheet [data-act="ovItem"][data-arg="must|0"]'); page.wait_for_timeout(300)
    ok(page.locator('.sheet #chipv').input_value() == 'Paintball', "Change opens the item")
    page.fill('.sheet #chipv', 'Laser tag'); page.click('.sheet [data-act="chipSave"]'); page.wait_for_timeout(300)
    ok(page.evaluate("__t.st.sheet") == 'listEdit' and 'Laser tag' in page.inner_text('.sheet'), "Done goes back to the list, changed")
    page.click('.sheet [data-act="listDone"]'); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('Laser tag' in v and first not in v.split('PICKED UP')[-1], "The chip shows the list as changed")
    if page.locator('#view [data-act="p1more"]').count(): page.click('#view [data-act="p1more"]'); page.wait_for_timeout(250)  # 27 Dec: Bring waits behind "Add more"
    empty = page.locator('#view [data-act="ovList"][data-arg="bring"]')
    ok(empty.count() == 1, "The empty Must bring chip opens its list too")
    empty.click(); page.wait_for_timeout(300)
    ok(page.locator('.sheet #listAdd').count() == 1 and 'add something to bring' in page.inner_text('.sheet').lower() and 'Remove' not in page.inner_text('.sheet'), "An empty list opens straight to its Add box")
    page.evaluate("__t.st.sheet = null; __t.render()")
    page.fill('#notes', "Tom's stag, 10 of us, Prague in May, go-karting, bring passports"); page.wait_for_timeout(500)
    ok(first not in page.evaluate("__t.effD().must"), "Typing more doesn't bring a removed must-do back")

    # 5. going back keeps your place
    page.evaluate("__t.ACT.timeTo(1)"); page.wait_for_timeout(500)
    page.evaluate("__t.st.signed = false; __t.st.screen = 'plan'; __t.render()"); page.wait_for_timeout(300)
    page.evaluate("__t.go('playback')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('Back to your plan' in v and page.locator('#view .top [data-act="fwdPlan"]').count() == 1, "Back on What we heard with nothing changed: Back to your plan, and Your plan top right")
    page.click('#view .btn[data-act="fwdPlan"]'); page.wait_for_timeout(300)
    ok(page.evaluate("__t.st.screen") == 'plan', "...which goes straight to the plan, no rebuild")
    page.evaluate("__t.go('playback')"); page.wait_for_timeout(200)
    page.evaluate("__t.st.d.n = (__t.st.d.n || 10) + 1; __t.render()"); page.wait_for_timeout(200)
    v = page.inner_text('#view')
    ok('Back to your plan' not in v and re.search('Build the plan|Next', v), "Once something changes, it builds the plan again")

    # 6. flights when live prices are switched off
    page.evaluate("__t.ACT.timeTo(2)"); page.wait_for_timeout(400)
    page.route(re.compile(r".*functions/v1/flights.*"), lambda r: r.fulfill(status=200, content_type="application/json", body=json.dumps({"ok": False, "why": "setup"}), headers={"Access-Control-Allow-Origin": "*"}))
    page.evaluate("Object.keys(__t.FLC).forEach(k => delete __t.FLC[k]); __t.st.d.where = 'Majorca'; __t.st.city = 'London'; __t.st.airport = 'Any'; __t.st.flights = null; __t.st.d.from = null; __t.st.citySet = false; __t.st.flWk = null; __t.render(); __t.go('flights')"); page.wait_for_timeout(1500)
    v = page.inner_text('#view')
    ok('Where are you flying from?' in v and 'we’ll ask what price you found' not in v, "B260: with no airport picked, Skyscanner asks the airport first")
    page.locator('[data-act="fromPick"][data-arg="London"]').first.click(); page.wait_for_timeout(400)
    if page.evaluate("__t.st.date") is None and page.locator('[data-act="flWk"]').count(): page.locator('[data-act="flWk"]').first.click(); page.wait_for_timeout(400)
    v = page.inner_text('#view')
    ok('We’ll ask what you found when you come back' in v and 'switched on yet' not in v, "Flights: with no live prices, Skyscanner is the step and the price is asked on return (B227)")

    ok(not errs, f"No page errors ({errs[:2]})")
    b.close()

print("\n" + ("ALL PASS" if not fails else f"{len(fails)} FAILED"))
