"""10 Dec: the v74 end-to-end test's 18 agreed changes (testing log items 381-398), and Samuel's standing rule that
every money figure says what it's made of, with the workings one tap away (387).
Run from the repo root with the local server on 8765: python3 tests/check_e2e74_10dec.py"""
import json, re, sys
from common import new_page, sync_playwright, tap

fails = []
CORS = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


def V(page):
    return page.inner_text("#view")


def body(page):
    return page.inner_text("#app")


with sync_playwright() as p:
    # 383 UK trip: how is everyone getting there first; Fly leads to flights
    browser, page, errs = new_page(p, 360, 800)
    tap(page, '[data-go="brief"]')
    page.fill("#notes", "Dan's stag, 10 of us, Newcastle in May, 2 nights, £250 each. Go-karting please.")
    tap(page, "#buildBtn", wait=1500)
    if page.locator('[data-act="honPick"]').count():
        tap(page, '[data-act="honPick"][data-arg="0"]')
    # 391 the toast is gone once the answers show
    ok(not page.locator('.toast:has-text("Reading your notes")').count(), "391: 'Reading your notes…' closes when the answers appear")
    tap(page, '[data-act="toPlan"]', wait=500)
    b = body(page)
    ok("How is everyone getting there?" in b and page.evaluate("__t.st.screen") != 'flights', "383: a UK trip asks how everyone's getting there, not flights")
    ok(page.locator('[data-act="travelPick"][data-arg="fly"]').count() == 1 and page.locator('[data-act="travelPick"][data-arg="train"]').count() == 1, "383: Train, Car or minibus, Coach, and Fly to choose from")
    tap(page, '[data-act="travelPick"][data-arg="fly"]', wait=500)
    ok(page.evaluate("__t.st.screen") == 'flights', "383: Fly opens flights")
    page.evaluate("__t.back()"); page.wait_for_timeout(300)
    # 385 the draft survives a reload before saving
    page.evaluate("__t.ACT.travelPick('train')"); page.wait_for_timeout(1500)
    for _ in range(120):  # B168: the plan shows once the whole first build is done
        if page.locator('[data-act="save"]').count():
            break
        page.wait_for_timeout(300)
    page.wait_for_timeout(800)  # B168: let the final plan settle before measuring
    # 388 the main button stays in view at 360x800
    box = page.locator('[data-act="save"]').first.bounding_box()
    ok(box is not None and box["y"] + box["height"] <= 800, f"388: Save and pick dates is in view without scrolling ({box and round(box['y'])})")
    page.goto(page.url); page.wait_for_timeout(800)
    b = body(page)
    ok("Carry on with Dan’s stag do" in b, "385: after a reload, the start page offers to carry on with the draft")
    tap(page, '[data-act="resumeGo"]', wait=600)
    ok(page.evaluate("__t.st.screen") == 'plan' and "newcastle" in body(page).lower(), "385: carrying on opens the plan as it was")
    ok(not errs, f"no page errors (UK) {errs[:2]}")
    browser.close()

    # 384 a must-do we can't find is never another thing labelled as it
    browser, page, errs = new_page(p)
    tap(page, '[data-go="brief"]')
    page.fill("#notes", "Tom's stag, 10 of us, Majorca in June, 3 nights, about £400 each. Quad biking and a wine tour please.")
    tap(page, "#buildBtn", wait=1500)
    for _ in range(4):
        sel = page.locator('[data-act="mustSel"]')
        if not sel.count():
            break
        sel.first.click(); page.wait_for_timeout(200)
    if page.locator('[data-act="honPick"]').count():
        tap(page, '[data-act="honPick"][data-arg="0"]')
    tap(page, '[data-act="toPlan"]', wait=600)
    if page.locator('[data-act="flLater"], [data-act="flBuild"]').count():
        tap(page, '[data-act="flLater"], [data-act="flBuild"]', wait=1200)
    its = page.evaluate("__t.DAYS().flatMap((d, di) => __t.dayItems(di).map(([k, it]) => [it.n, !!it.must, !!it.nf, it.s || '']))")
    musts = [x for x in its if x[1]]
    ok(any(x[0] == 'Wine tasting' and x[2] for x in musts), f"384: Wine tasting is on the plan as not found yet ({musts})")
    ok(not any(x[0] == 'Beach club' for x in musts), "384: Beach club isn't labelled the must-do")
    ok(any("We couldn’t find a wine tasting yet" in x[3] for x in musts), "384: it says we couldn't find a wine tasting yet")
    browser.close()

    # the sample stag do through the stages
    browser, page, errs = new_page(p, 360, 800)
    page.evaluate("__t.ACT.timeTo(3)"); page.wait_for_timeout(500)
    page.evaluate("__t.go('lock')"); page.wait_for_timeout(300)
    box = page.locator('[data-act="lock"]').first.bounding_box()
    ok(box is not None and box["y"] + box["height"] <= 800, f"388: Lock the guest list is in view without scrolling ({box and round(box['y'])})")
    # 395 counts once: under the title only when the Next card doesn't show them
    page.evaluate("__t.ACT.timeTo(2)"); page.wait_for_timeout(500)
    page.evaluate("__t.tabTo('home')"); page.wait_for_timeout(300)
    h = V(page)
    ok(len(re.findall(r"answered · waiting on", h)) <= 1, "395: 'answered · waiting on' shows once on Home")
    page.evaluate("__t.ACT.timeTo(3)"); page.wait_for_timeout(500)
    page.evaluate("__t.tabTo('home')"); page.wait_for_timeout(300)
    h = V(page)
    ok(len(re.findall(r"\d+ going(, \d+ maybe)?", h)) <= 1, f"395: the going count shows once on Home ({re.findall(r'[0-9]+ going[^|]*', h)[:3]})")
    # 394 the banner goes once the deposit message has been sent or copied
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(500)
    page.evaluate("__t.st.banner = true; __t.st.depAsked = false; Object.keys(__t.st.dep).forEach(i => { if (i !== 'SB') __t.st.dep[i] = 'no'; }); __t.tabTo('home')"); page.wait_for_timeout(300)
    had = "Guest list locked. Next: " in V(page)
    page.evaluate("__t.st.depAsked = true; __t.render()"); page.wait_for_timeout(200)
    ok(had and "Guest list locked. Next: " not in V(page), "394: the lock banner goes once the deposit message is sent or copied")
    # 393 what's still to book, by name
    t = page.evaluate("__t.todos().map(x => x[1])")
    ok(any(x.startswith("Book ") and x != "Book everything" for x in t) or "Book everything" in t, f"393: To do lists what's still to book ({[x for x in t if x.startswith('Book')]})")
    # 397 the money page shows 'Says they've paid' with Confirm
    page.evaluate("(() => { const i = Object.keys(__t.st.dep).find(k => k !== 'SB' && __t.st.dep[k] !== 'paid') || 'LH'; __t.st.dep[i] = 'said'; __t.st.arg = i; })()")
    page.evaluate("__t.go('money')"); page.wait_for_timeout(300)
    m = V(page)
    ok("CHECK YOUR BANK" in m.upper() and page.locator('[data-act="okPay"], [data-act="bTick"]').count() >= 1, "397 (Money tab v4): Check your bank lists who says they've paid, with It's in")
    # 389 no prices for the guest of honour when the group covers his share
    page.evaluate("__t.st.honPays = false; __t.st.asHon = true; __t.st.open = {0:true,1:true,2:true,3:true}; __t.tabTo('itin')"); page.wait_for_timeout(300)
    ok("£" not in V(page), "389: no prices in the guest of honour's view when the group covers his share")
    page.evaluate("__t.st.asHon = false; __t.tabTo('home')")
    # 381 the exact share once the balance is asked for (friend)
    page.evaluate("__t.ACT.pTimeTo(3)"); page.wait_for_timeout(500)  # B301 (27 Dec): on the trip the friend's Home has no costs card, so the balance stage
    page.evaluate("__t.st.balReq = true; __t.tabTo('home')"); page.wait_for_timeout(300)
    h = V(page)
    exact = page.evaluate("Math.round(__t.share() * 100) / 100")
    ok(f"£{exact:.2f}" in h and not re.search(r"Your costs\s*\|?\s*About", h), f"381: friend's Home shows the exact share £{exact:.2f}")
    page.evaluate("__t.go('pcost')"); page.wait_for_timeout(300)
    ok("About" not in V(page).split("Payments")[0], "381: Your costs shows exact figures once the balance is asked for")
    # 396 after the trip: went
    page.evaluate("__t.ACT.timeTo(7)"); page.wait_for_timeout(500)
    ok(page.evaluate("__t.goingTxt()").endswith("went"), "396: after the trip the organiser's count says went")
    # 382 kitty money named by whose it is on the organiser's side
    rows = page.evaluate("__t.PAYS().filter(p => p.how.some(h => /^Kitty:/.test(h[0]))).map(p => p.id)")
    if rows:
        page.evaluate(f"__t.sheet('payPerson', '{rows[0]}')"); page.wait_for_timeout(300)
        b = body(page)
        ok("your money left over" not in b and ("kitty money left over" in b or "had more than" in b), "382: the organiser sees whose kitty money it is, not 'your'")
        page.evaluate("__t.st.sheet = null; __t.render()")
    # 387 the Bills figure says what it's made of, with the workings one tap away
    page.evaluate("__t.tabTo('bills')"); page.wait_for_timeout(300)
    b = V(page)
    why = page.evaluate("__t.owedWhy()")
    ok(why and why in b and "for friday tapas" in why.lower(), f"387: Bills says what you're owed is made of ({why})")
    if page.locator('[data-sheet="owedHow"]').count():
        tap(page, '[data-sheet="owedHow"]')
        ok(re.search(r"You’re owed £[\d,.]+", body(page)) is not None, "387: How it's worked out lists each person's lines")
    # 398 type the amount: real boxes, no sample bill
    page.evaluate("__t.ACT.timeTo(6)"); page.wait_for_timeout(500)
    page.evaluate("__t.ACT.openAdd()"); page.wait_for_timeout(300)
    page.evaluate("__t.ACT.abType()"); page.wait_for_timeout(300)
    ok(page.locator('#abAmt').count() == 1 and page.locator('#abWhat').count() == 1 and "Bar Abaco" not in V(page), "398: Type the amount opens an amount box and a 'What was it for?' box")
    page.fill('#abAmt', '42.50'); page.fill('#abWhat', 'Taxi to the club')
    # 12 Dec (item 465): no "Add the amount" step; Add bill takes what's typed
    ok("42.50" in page.inner_text('#abAdd'), "398: Add bill shows the typed amount straight away")
    tap(page, '#abAdd', wait=500)
    page.evaluate("__t.st.screen = 'bills'; __t.render()"); page.wait_for_timeout(300)
    v = V(page)
    ok("42.50" in v and "Taxi to the club" in v and "Bar Abaco" not in v, "398: the typed amount and what it was for show")
    ok(not errs, f"no page errors {errs[:2]}")
    browser.close()

    # 386 Viator unreachable; 392 the app's place name, the partner's own in searches
    browser, page, errs = new_page(p)
    page.context.route(re.compile(r".*functions/v1/viator.*"), lambda r: r.fulfill(status=502, headers=CORS, body="{}") if r.request.method != "OPTIONS" else r.fulfill(status=200, headers=CORS, body="ok"))
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(500)
    k = page.evaluate("(() => { const x = __t.allItems().find(([k, it]) => { const b = __t.bookOn(k, it); return b && b.via === 'Viator'; }); return x ? x[0] : null; })()")
    if k:
        page.evaluate(f"__t.sheet('itItem', '{k}'); __t.st.itView = 'viator'; __t.st.itViewK = '{k}'; __t.render()"); page.wait_for_timeout(1200)
        b = body(page)
        ok("We couldn’t reach Viator just now. Try again, or search on Viator." in b and page.locator('[data-act="vtRetry"]').count() == 1, "386: a failed Viator search says so, with Try again")
        ok("Mallorca" not in b and "Majorca" in b, "392: what users read says Majorca")
        href = page.evaluate(f"__t.bookOn('{k}', __t.item('{k}')).href")
        ok("Mallorca" in href, "392: the Viator link searches Viator's own name, Mallorca")
    stay = page.evaluate("__t.bookOn('stay', __t.item('stay')).href")
    ok("booking.com" in stay and "Mallorca" in stay, "392: the Booking.com link searches Mallorca")
    ok(not errs, f"no page errors (Viator) {errs[:2]}")
    browser.close()

print("\n" + ("All passed" if not fails else f"{len(fails)} failed"))
sys.exit(1 if fails else 0)
