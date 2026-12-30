"""10 Dec (Samuel, 19:22-19:27): the same five tabs (Home, Plan, Group, Money, Photos; friends without Group) on every
screen once there's a stag or hen do; Money holds what everyone pays, Bills, the Kitty and Settle up, each saying when it
opens; the organiser always holds the kitty, everyone's in by default, the stag or hen toggle works and the sheet stays put."""
import sys
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
def tabs(page):
    return page.evaluate("[...document.querySelectorAll('.tabbar .tab > span:first-of-type')].map(x => x.textContent)")

with sync_playwright() as p:
    b, page, errs = new_page(p, 390, 844)
    five = ['Home', 'Plan', 'Group', 'Money', 'Photos']
    for k in [2, 3, 4, 6, 7]:
        page.evaluate(f"__t.ACT.timeTo({k})"); page.wait_for_timeout(300)
        bad = []
        for scr in ['home', 'group', 'money', 'lock', 'bookings', 'kittyPre', 'moneyTab', 'photos']:
            page.evaluate(f"__t.st.screen = '{scr}'; __t.render()"); page.wait_for_timeout(50)
            if tabs(page) != five: bad.append((scr, tabs(page)))
        ok(not bad, f"stage {k + 1}: the same five tabs on every screen {bad[:2]}")
    page.evaluate("localStorage.setItem('hurrah-news', JSON.stringify({first:'old', seen:null})); __t.ACT.timeTo(4)"); page.wait_for_timeout(300)  # B67: a returning user
    page.evaluate("__t.st.screen = 'home'; __t.render()")
    tap(page, '.tabbar [data-tab="money"]', wait=300)
    v = page.inner_text('#view')
    ok(page.evaluate("__t.st.screen") == 'money' and all(x in v for x in ['Collect the money', 'Bills', 'Kitty', 'Settle up']), "Money: Collect the money, with Bills, Kitty and Settle up as rows (27 Dec)")
    ok("Open on the trip" in v and "After the trip" in v, "parts not open yet say when they open")
    ok(page.locator('.tabbar [data-tab="photos"] [aria-label="Premium"]').count() == 1, "the Photos tab is marked as Premium")
    # kitty set-up
    page.evaluate("__t.st.kittySet = false; __t.st.kitty = {keeper:'SB', amt:40}; __t.render()")
    page.evaluate("__t.st.kittySet = false; __t.go('kittyPre')"); page.wait_for_timeout(250)  # 27 Dec: the Kitty row opens its set-up page
    tap(page, '#view [data-sheet="kittyset"]', wait=300)
    t = page.inner_text('.sheet')
    ok("Who holds it" not in t and page.locator('.sheet [data-act="keeper"]').count() == 0 and "You hold the kitty" in t, "no choice of who holds it: the organiser does")
    going = page.evaluate("__t.goingIds().length")
    ok(page.locator('.sheet [data-act="kIn"].on').count() == going - 1 and page.evaluate("__t.kitPick().includes('TS')"), "everyone's in by default, the stag or hen too")
    ok(f"from {going} people" in t, f"Save counts everyone ({going})")
    tap(page, '.sheet [data-act="kHon"]', wait=200)
    ok(not page.evaluate("__t.st.kitty.pick.includes('TS')") and "Out:" in page.inner_text('.sheet'), "the toggle takes him out")
    tap(page, '.sheet [data-act="kHon"]', wait=200)
    ok(page.evaluate("__t.st.kitty.pick.includes('TS')") and "In:" in page.inner_text('.sheet'), "and puts him back in")
    tap(page, '.sheet [data-act="kittySave"]', wait=300)
    ok(page.evaluate("__t.kittyIn().includes('TS')") and page.evaluate("__t.st.kitty.keeper") == 'SB', "saved with him in, held by the organiser")
    if page.locator('#view [data-tab="kitty"]').count(): tap(page, '#view [data-tab="kitty"]', wait=300)  # already on the kitty page (27 Dec)
    v = page.inner_text('#view')
    hon = page.evaluate("__t.st.d.name")
    ok(f"{hon} is in and tops up like everyone else" in v and "drinks are on everyone else" not in v, "the kitty page says he's in")
    ok(tabs(page) == five and page.evaluate("document.querySelector('.tabbar .tab.on [data-tab]') === null"), "the kitty page keeps the five tabs")
    ok(page.evaluate("document.querySelector('.tabbar .tab.on').dataset.tab") == 'money', "with Money lit")
    b.close()
    # friends: four tabs
    b, page, errs2 = new_page(p, 390, 844)
    page.evaluate("__t.ACT.pTimeTo(3)"); page.wait_for_timeout(400)
    ok(tabs(page) == ['Home', 'Plan', 'Money', 'Photos'], f"friends get Home, Plan, Money, Photos ({tabs(page)})")
    tap(page, '.tabbar [data-tab="money"]', wait=300)
    ok("your share" in page.inner_text('#view').lower(), "a friend's Money starts with their costs (Your share, Money tab v4)")
    ok(not errs and not errs2, f"no page errors {(errs + errs2)[:2]}")
    b.close()

# What's new card (Samuel's decision 2, 10 Dec 12:59)
fails_n = []
with sync_playwright() as p:
    b, page, errs = new_page(p, 390, 844)
    page.evaluate("localStorage.setItem('hurrah-news', JSON.stringify({first:'old', seen:null})); __t.ACT.timeTo(4)"); page.wait_for_timeout(300)  # B67: a returning user
    page.evaluate("__t.st.screen = 'home'; __t.render()")
    ok("New in this test version" in page.inner_text('#view'), "Home shows what's new")
    tap(page, '#view [data-act="newsSeen"]', wait=200)
    ok("New in this test version" not in page.inner_text('#view'), "Got it hides it")
    page.evaluate("__t.ACT.pTimeTo(3)"); page.wait_for_timeout(300)
    page.evaluate("localStorage.setItem('hurrah-news', JSON.stringify({first:'old', seen:null})); __t.st.newsSeen = null; __t.render()")  # B67: Got it is remembered, so reset it for the friend
    ok("New in this test version" in page.inner_text('#view'), "a friend's Home shows it too")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()

# the five tabs from the first plan, before it's saved (Samuel, 10 Dec 19:52)
with sync_playwright() as p:
    b, page, errs = new_page(p, 390, 844)
    tap(page, '[data-go="brief"]'); page.fill("#notes", "Amy's hen, 8 of us, Albufeira in July, 2 nights, £300 each.")
    tap(page, "#buildBtn", wait=1500)
    ok(page.locator('.tabbar').count() == 0, "no tabs before there's a plan (the brief and What we heard)")
    if page.locator('[data-act="honPick"]').count(): tap(page, '[data-act="honPick"][data-arg="0"]')
    tap(page, '[data-act="toPlan"]', wait=600)
    if page.locator('[data-act="flLater"], [data-act="flBuild"]').count(): tap(page, '[data-act="flLater"], [data-act="flBuild"]', wait=1500)
    for _ in range(40):
        if page.evaluate("__t.st.screen") == 'plan': break
        page.wait_for_timeout(300)
    ok(tabs(page) == ['Home', 'Plan', 'Group', 'Money', 'Photos'], f"the first plan has the five tabs ({tabs(page)})")
    tap(page, '.tabbar [data-tab="home"]', wait=300)
    ok("Save your plan to get started" in page.inner_text('#view'), "Home before saving says to save the plan")
    tap(page, '.tabbar [data-tab="group"]', wait=300)
    ok("Invite your group next" in page.inner_text('#view'), "Group before saving says what comes next")
    tap(page, '#view [data-act="save"]', wait=300)
    ok(page.evaluate("__t.st.sheet") == 'signin', "Save and pick dates works from there")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\n" + ("All passed (first plan)" if not fails else f"{len(fails)} failed")); sys.exit(1 if fails else 0)
