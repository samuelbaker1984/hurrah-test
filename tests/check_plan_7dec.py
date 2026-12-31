import re
"""7 Dec plan screen and flights choice (Samuel's review of the first real-app test).
Krakow stag do with a £300 budget that includes flights: build without flights, then add them,
make it cheaper, take them out again; Home with one Next card and three tabs; grouped account menu.
Run from the repo root with the local server on 8765: python3 tests/check_plan_7dec.py [--shots]"""
import sys

from common import new_page, sync_playwright, tap

SHOTS = "--shots" in sys.argv
fails = []


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


def shot(page, name, full=False):
    if SHOTS:
        page.screenshot(path=f"/tmp/p7_{name}.png", full_page=full)


def view(page):
    return page.inner_text("#view")


with sync_playwright() as p:
    browser, page, errs = new_page(p)
    tap(page, '[data-go="brief"]')
    page.fill("#notes", "Stag do, 10 of us, Krakow in June, 3 nights, about £300 each including flights from London. Must do a shooting range and go-karting.")
    page.wait_for_timeout(300)
    tap(page, "#buildBtn", wait=900)
    for _ in range(4):
        if not page.locator('[data-act="mustSel"]').count():
            break
        tap(page, '[data-act="mustSel"]')
    if page.locator('[data-act="whereOk"]').count():
        tap(page, '[data-act="whereOk"]')
    t = view(page)
    ok("Who pays" not in t and page.locator('[data-act="toPlan"]').count() == 1 and "goes free" in view(page), "the group covers the stag's share by default, and Build the plan is enabled (v62 test)")
    tap(page, '[data-act="toPlan"]', wait=600)
    t = view(page)
    ok("Add flights later" in t and "We’re not flying" in t, "flights step: Add flights later and We're not flying as small links (27 Dec: no footnote)")
    tap(page, '[data-act="flLater"], [data-act="flBuild"]', wait=600)
    for _ in range(40):
        if page.locator('[data-act="save"]').count():
            break
        page.wait_for_timeout(300)
    t = view(page)
    ok(re.search(r'About £[\d,]+', t) is not None, "price card: about £X each (27 Dec: said once)")
    ok("Flights, not added" in t and page.locator('#view [data-go="flights"]').count() >= 1, "one amber row with Add flights (27 Dec)")
    ok("over your" not in t or "before flights" in t, "no guessed over-budget figure before flights: only the plan itself being over (29 Dec, problem 6)")
    ok("Day by day" in t.replace('DAY BY DAY', 'Day by day') and "Where you stay" in t, "Day by day, and How it's worked out from the price (one price block, L1)")
    ok("Real place, estimated price" not in t and "Price options" not in t and "plans built from" not in t and "Help us find" not in t, "legend, price options, banner and help card gone from the page")
    ok(page.locator('[data-act="day"][aria-expanded="false"]').count() == page.locator('[data-act="day"]').count() > 0, "every day starts closed")
    ok(page.locator('[data-sheet="versions"]').count() >= 1, "a link for other versions (B14.1's line adds 'See what else you could take out' when over)")
    ok("Save and pick dates" in t, "Save and pick dates")
    tap(page, '[data-sheet="versions"]', wait=500)
    vs = page.inner_text(".sheet")
    ok("Now, each" in vs and "Keep my plan" in vs and page.locator('.sheet [role="tab"]').count() == 2, "opens straight to the list, with Take out and Add, and the price each now (B326.3)")
    shot(page, "1b_versions")
    tap(page, ".sheet [data-close]", wait=300)
    ok(t.find("Itinerary") < t.lower().find("where you’re staying"), "the days come before the stay (L1)")
    shot(page, "1_plan", True)
    st = page.evaluate("__t.st")
    tap(page, '#view [data-sheet="pline"]', wait=400); tap(page, '.sheet [data-sheet="share"]', wait=400)
    ok("each person pays" in page.inner_text('.sheet').lower(), "How it's worked out: the costs, stay and activities, to the total (L1: from the one price block)")
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)
    t = view(page)
    tap(page, '[data-act="day"][data-arg="1"]')
    t = view(page)
    ok("Pay on the night" in t and "Kitty" not in t[t.upper().find("DAY BY DAY"):], # the price card has its own Kitty box (B319)
        "night out says Pay on the night, not Kitty")
    shot(page, "2_costs_open", True)
    nf = page.evaluate("Object.values(__t.st.swaps).filter(x => x && x.nf).length")
    ok(nf == 0 or "not found yet" in t, "a must-do that wasn't found shows in its day")

    # add flights from the plan
    tap(page, '#view [data-go="flights"]', wait=500)
    tap(page, '[data-act="useFlight"]', wait=600)
    sheet = page.inner_text(".sheet") if page.locator(".sheet").count() else ""
    prop = page.evaluate("__t.st.flProp")
    n = len(prop["ch"]) if prop else 0
    ok("Flights added" in sheet and "Keep my plan" in sheet and "Change my budget" in sheet, "adding flights asks first: keep / budget")
    ok(page.locator('.sheet [data-act="flRemove"]').count() == 1, "and Take the flights out again (B326.3)")
    shot(page, "3_choice")
    # 25 Dec: with the plan already fitted with room for the kitty (rec 29) and no hostel nobody asked for (rec 27), there may be nothing cheaper to offer
    if n == 0:
        ok("Make room for them" not in sheet, "nothing cheaper to swap: no Make room for them, only things to take out")
        tap(page, '.sheet [data-act="flKeep"]', wait=500)
    else:
        ok("Make room for them" in sheet, "adding flights offers to make room for them")
        ok(all(not x["from"].get("must") for x in prop["ch"]), "never proposes changing a must-do")
        tap(page, '[data-act="cheapApply"]', wait=500)
        t = view(page)
        ok(f"{n} thing" in t and "Put " in t, "note says what changed, with Put them back")
        ok("Flights, not added" not in t and "Flights" in t, "price card now has the flights in it")
        ok("changed" in t, "changed items are marked in the itinerary")
    shot(page, "4_cheaper", True)
    t = view(page)
    ok(page.locator('[data-pricecard] [data-go="flights"]').count() == 1 and "Flights" in t, "the price card: flights included, with Change flights (the budget bar, B319)")
    tap(page, '[data-pricecard] [data-go="flights"]', wait=500); ok("Take them out" in view(page), "Take them out is on the Flights screen (B319)")
    tap(page, '[data-act="flOut"]', wait=500)
    t = view(page)
    st2 = page.evaluate("__t.st")
    ok(st2["flights"] is None and "Flights, not added" in t and not st2.get("cheapNote"), "taking flights out puts the plan back")
    ok(st2["swaps"] == st["swaps"], "plan is exactly as it was before flights")

    # keep my plan path
    tap(page, '#view [data-go="flights"]', wait=500)
    tap(page, '[data-act="useFlight"]', wait=600)
    tap(page, '[data-act="flKeep"]', wait=400)
    st3 = page.evaluate("__t.st")
    ok(st3["swaps"] == st["swaps"] and st3["flights"], "Keep my plan changes nothing")

    # save and go home
    tap(page, '[data-act="save"]', wait=400)
    if page.locator('[data-act="signin"]').count():
        tap(page, '[data-act="signin"]', wait=500)
    elif page.locator('[data-act="emailMode"]').count():
        page.evaluate("__t.ACT.signin()")
        page.wait_for_timeout(400)
    page.evaluate("__t.st.stack = []; __t.st.screen = 'hub'; __t.render()")
    page.wait_for_timeout(300)
    t = view(page)
    tabs = page.locator(".tabbar .tab").all_inner_texts()
    ok([x.strip().split("\n")[0] for x in tabs] == ["Home", "Plan", "Group", "Money", "Photos"], f"the same five tabs from the start (Samuel, 10 Dec): {tabs}")
    ok("next" in t.lower() and "To do ·" not in t and re.search(r'Step 3 of 8', t) and "Your plan" in t, "Home: one Next card, progress, your plan")
    ok("Your do" not in t, "no 'Your do' on Home")
    shot(page, "5_home", True)
    tap(page, '[data-act="jAll"]')
    ok("Lock the guest list" in view(page), "See all steps opens the list")
    page.evaluate("__t.ACT.hme ? 0 : 0")
    page.evaluate("__t.st.sheet = 'acct'; __t.render()")
    page.wait_for_timeout(300)
    page.click('.sheet [data-arg="set"]'); page.wait_for_timeout(200)
    sh = page.inner_text(".sheet")
    sh = sh.lower()
    ok("open now" in sh and "and privacy" in sh and "delete a stag or hen do" in sh and "delete your account" in sh and "your dos" not in sh, "account menu grouped, with both deletes")
    shot(page, "6_account")
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()

print("\n" + ("All passed" if not fails else f"{len(fails)} failed"))
sys.exit(1 if fails else 0)
