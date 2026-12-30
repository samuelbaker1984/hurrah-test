"""Fixes from the 6 Dec end-to-end walk-through: a new organiser, a returning organiser and a friend."""
import re

import common
from common import new_page, sync_playwright

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def view(page):
    return page.inner_text('#view')


def screen(page):
    return page.evaluate("__t.st.screen")


BRIEF = ("Jake's stag, 12 of us, Lisbon in June for 3 nights, around £450 each including flights from Manchester. "
         "He'd love go-karting and a boat party. Please bring passports.")

with sync_playwright() as p:
    b, page, errs = new_page(p); page.add_init_script("window.__pbbOn = true"); page.evaluate("window.__pbbOn = true")  # pay by bank tests: on for these (off in the app until a provider is signed, 11 Dec)
    page.click('[data-go="brief"]')
    ok('Step 1 of' not in view(page), "No setup step counter on the brief")
    page.fill('#notes', BRIEF); page.wait_for_timeout(200)
    page.click('#buildBtn'); page.wait_for_timeout(900)
    ok('Step 2 of' not in view(page), "No setup step counter on What we heard")
    if page.locator('[data-act="honPick"]').count(): page.locator('[data-act="honPick"]').first.click(); page.wait_for_timeout(200)
    page.click('[data-act="toPlan"]'); page.wait_for_timeout(600)
    v = view(page)
    ok('From\nManchester' in v and 'LONDON' not in v.upper(), "Travel step: flights from Manchester on first view (27 Dec: the From row)")
    ok(v.find('return') < v.find('Flight times') or v.upper().find('MANCHESTER → LISBON') < v.find('Flight times'), "Travel step: flights come before the time filters")
    ok('Leave' not in v.split('Flight times')[1][:40], "Times are folded away")
    page.click('[data-act="flFilt"]'); page.wait_for_timeout(200)
    ok('Early is before 07:00' in view(page), "Times open on tap")
    page.click('[data-act="useFlight"]'); page.wait_for_timeout(600)
    for _ in range(60):
        if screen(page) == 'plan':
            break
        page.wait_for_timeout(500)
    v = view(page)
    tile = v[v.find('About £'):v.upper().find('DAY BY DAY')]  # 27 Dec: the price said once, before Day by day
    print('   price box:', tile.replace('\n', ' | ')[:300])
    ok(len(re.findall('Flights', tile)) == 1 and 'not added' not in tile.lower(), "Plan: one all-in price; flights listed once, as a line of the price (B326.2)")
    ok('Over budget? Tap any item' not in tile, "Plan: no heavy warning when only just over budget")
    ok('within 0 km' not in v, "No 'within 0 km'")
    ok('Step 4 of' not in v, "No setup step counter on the plan")
    flex = re.findall(r'(?:Cheaper|Sweet spot|Pricier|Priciest)\n£([\d,]+)', v)
    head = int(re.search(r'About £([\d,]+)', tile).group(1).replace(',', ''))
    print('   headline', head, 'levels', flex)
    ok(not flex or min(abs(int(x.replace(',', '')) - head) for x in flex) <= 2, "Budget levels use the same basis as the headline")
    page.locator('[data-act="save"]').first.click(); page.wait_for_timeout(300)
    page.locator('[data-act="signin"]').first.click(); page.wait_for_timeout(400)
    page.evaluate("__t.st.screen = 'todo'; __t.render()"); page.wait_for_timeout(200)
    td = view(page)
    nf = page.evaluate("__t.st.d.must.length")
    print('   to-dos:', td.replace('\n', ' | ')[:300])
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(400)
    page.evaluate("__t.go('bookings')"); page.wait_for_timeout(300)
    v = view(page)
    ok('A café in' not in v, "Bookings: nothing emailed for an item with no place")
    page.evaluate("__t.ACT.timeTo(5)"); page.wait_for_timeout(400)
    page.evaluate("__t.tabTo('group')"); page.wait_for_timeout(300)
    v = view(page)
    print('   group:', v[v.find('STILL TO PAY'):][:260].replace('\n', ' | '))
    ok(re.search(r'£[\d,]+(?:\.\d\d)? deposit\s+(Was due|due) \w+ \d+ \w+\s+then £[\d.,]+ balance, due', v) is not None or 'STILL TO PAY' not in v, "Group: deposit and balance shown with their own dates")
    page.evaluate("__t.tabTo('home')"); page.wait_for_timeout(300)
    v = view(page)
    ok(re.search(r'On step \d of', v) is not None and 'Tell us the idea' not in v, "Home: steps folded away behind See all steps")
    page.click('[data-act="jAll"]'); page.wait_for_timeout(200)
    ok('Tell us the idea' in view(page), "Home: tap shows them")
    page.evaluate("__t.ACT.timeTo(3)"); page.wait_for_timeout(400)
    page.evaluate("__t.go('lock')"); page.wait_for_timeout(300)
    ok(re.search(r'Does \w+ pay his own share\?', view(page)) is not None, "Lock: 'his own share'")
    page.evaluate("__t.ACT.timeTo(6)"); page.wait_for_timeout(400)
    page.evaluate("__t.ACT.openAdd()"); page.wait_for_timeout(300)
    ok(page.evaluate("__t.st.ab.split") == 'Equally', "A new bill splits equally")
    ok(not errs, f"No page errors (organiser): {errs}")
    b.close()

    # a must-do with no place goes on Home (the test map finds nothing for 'medieval joust')
    b, page, errs = new_page(p); page.add_init_script("window.__pbbOn = true"); page.evaluate("window.__pbbOn = true")  # pay by bank tests: on for these (off in the app until a provider is signed, 11 Dec)
    page.click('[data-go="brief"]')
    page.fill('#notes', "Sam's stag, 10 of us, Krakow in May, 2 nights, £300 each including flights from London. He wants a medieval joust.")
    page.wait_for_timeout(200); page.click('#buildBtn'); page.wait_for_timeout(900)
    for _ in range(4):
        sel = page.locator('[data-act="mustSel"]')
        if not sel.count():
            break
        sel.first.click(); page.wait_for_timeout(200)
    if page.locator('[data-act="honPick"]').count(): page.locator('[data-act="honPick"]').first.click(); page.wait_for_timeout(200)
    page.click('[data-act="toPlan"]'); page.wait_for_timeout(600)
    page.locator('[data-act="useFlight"]').first.click(); page.wait_for_timeout(600)
    for _ in range(80):
        if screen(page) == 'plan':
            break
        page.wait_for_timeout(500)
    nf = page.evaluate("Object.values(__t.st.swaps).filter(x => x && x.must && (x.nf || x.ph)).length")
    page.locator('[data-act="save"]').first.click(); page.wait_for_timeout(300)
    page.locator('[data-act="signin"]').first.click(); page.wait_for_timeout(400)
    page.evaluate("__t.st.screen = 'todo'; __t.render()"); page.wait_for_timeout(200)
    td = view(page)
    print('   unfound must-dos:', nf, '| to-dos:', td.replace('\n', ' | ')[:240])
    ok(nf == 0 or re.search(r': no place yet', td) is not None, "Home: a must-do with no place is a to-do")
    ok(not errs, f"No page errors (must-do): {errs}")
    b.close()

    # friend
    b, page, errs = new_page(p); page.add_init_script("window.__pbbOn = true"); page.evaluate("window.__pbbOn = true")  # pay by bank tests: on for these (off in the app until a provider is signed, 11 Dec)
    page.goto(common.BASE + '?invite'); page.wait_for_timeout(600)
    page.fill('#gname', 'Alex'); page.wait_for_timeout(100)
    page.click('[data-act="gJoin"]'); page.wait_for_timeout(300)
    for i in range(3):
        page.locator('[data-act="gAns"]').nth(i * 3).click(); page.wait_for_timeout(100)
    page.click('[data-act="gNext"]'); page.wait_for_timeout(300)
    v = view(page)
    ok('Add an email or mobile to send' in v and 'Needed so Sam can tell you the date' in v, "Friend: says why the contact is needed")
    page.evaluate("__t.ACT.pTimeTo(2)"); page.wait_for_timeout(400)
    v = view(page)
    cost = v.split('Your costs')[1][:90]
    print('   costs:', cost.replace('\n', ' | '))
    ok(re.search(r'£[\d.]+ paid|Nothing paid yet', cost) is not None and '£0.00' not in cost, "Friend's costs say 'paid' (or 'Nothing paid yet', never £0.00)")
    ok('Your answers' not in v, "Friend's Home: no 'Your answers' once dates are set")
    page.evaluate("__t.ACT.pTimeTo(4)"); page.wait_for_timeout(400)
    page.evaluate("__t.tabTo('kitty')"); page.wait_for_timeout(300)
    v = view(page)
    ok(re.search(r'Pay £[\d.]+ from your banking app', v) is not None and 'Bank transfer' in v, "Friend's kitty: pay Sam from your banking app, or by bank transfer")
    page.evaluate("__t.tabTo('bills')"); page.wait_for_timeout(300)
    v = view(page)
    ok('OWED TO YOU' not in v.upper().split('YOU OWE')[0] and 'Nobody' not in v, "Friend's Bills: no 'Owed to you £0.00'")
    ok(not errs, f"No page errors (friend): {errs}")
    b.close()

print("\nFAILED:" if fails else "\nALL PASSED", fails if fails else "")
