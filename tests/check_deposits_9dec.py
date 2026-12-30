"""Deposits (Samuel, 9 Dec: "What booking needs"): each person's deposit is their share of what the suppliers
need to book, item by item (about 30% of each booking), not a flat £75; an estimate ("about") until the guest
list is locked, then fixed, with any later difference in the balance. The organiser picks when friends pay
back their share of Premium: with their deposit (default), their balance, or at settle up.
Costs under the plan (Samuel, 11:13): the organiser gives the difference back, off everyone's balance (default)
or into the kitty; anyone who paid more than their share gets it back at settle up. Friends see how their
deposit is worked out: paid before booking, part of their share, and what happens if costs come in lower."""
import math
import re

from common import new_page, sync_playwright, tap

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def money(t):
    return float(t.replace('£', '').replace(',', ''))


with sync_playwright() as p:
    # ---- organiser: before locking, the deposit is a live estimate, item by item
    b, page, errs = new_page(p); page.add_init_script("window.__pbbOn = true"); page.evaluate("window.__pbbOn = true")  # pay by bank tests: on for these (off in the app until a provider is signed, 11 Dec)
    page.evaluate("__t.ACT.timeTo(3)"); page.wait_for_timeout(400)
    lines = page.evaluate("__t.depLines()")
    dep = page.evaluate("__t.depOf()")
    ok(len(lines) >= 3 and all(not c for _, _, c in lines) and abs(sum(v for _, v, _ in lines) - dep) < 0.01, f"Before locking: {len(lines)} items, all estimates, adding up to £{dep}")
    ok(dep != 75 and 40 < dep < 200, f"Not a flat £75: £{dep}")
    page.evaluate("__t.go('lock')"); page.wait_for_timeout(300)
    dep = page.evaluate("(() => { const sv = __t.st.lockedGoing; __t.st.lockedGoing = __t.goingFor(__t.st.date); try { return __t.depOf(); } finally { __t.st.lockedGoing = sv; } })()")  # rec 4 (25 Dec): locking counts only the yeses
    tap(page, '#view [data-act="lock"]', wait=400)
    fixed = page.evaluate("__t.depOf()")
    ok(abs(fixed - dep) < 0.01 and all(c for _, _, c in page.evaluate("__t.depLines()")), f"Locking fixes the deposit (£{fixed}); no 'about' once it's asked for")
    # the split, and when friends pay back their share of Premium
    tap(page, '#view [data-act="split"]', wait=250)
    v = page.inner_text('#view')
    each = re.search(r'Everyone pays you back £(\d+\.\d\d) with their deposit', v)
    ok(each is not None and page.evaluate("__t.feeWhen()") == 'dep', "Split on: paid back with the deposit by default")
    fee = float(each.group(1)) if each else 0
    ok(abs(page.evaluate("__t.depOf()") - (fixed + fee)) < 0.01, f"...so each deposit is £{fixed} + £{fee}")
    bb = page.locator('#view [data-sheet="gpay"]').bounding_box()
    ok(bb is not None and bb['y'] + bb['height'] <= page.viewport_size['height'], "B263: the Premium screen's main button stays on screen")
    tap(page, '#view [data-sheet="feeWhen"]', wait=300)
    sh = page.inner_text('.sheet')
    ok('When do friends pay you back?' in sh and 'With their deposit' in sh and 'With their balance' in sh and 'At settle up' in sh, "Change: deposit, balance or settle up")
    bal0 = page.evaluate("__t.balOf()")
    tap(page, '.sheet [data-act="feeWhen"][data-arg="bal"]', wait=300)
    ok('Everyone pays you back £%.2f with their balance' % fee in page.inner_text('#view') and abs(page.evaluate("__t.depOf()") - fixed) < 0.01 and abs(page.evaluate("__t.balOf()") - (bal0 + fee)) < 0.02, "With their balance: out of the deposit, into the balance")
    page.evaluate("__t.sheet('feeWhen')"); page.wait_for_timeout(200)
    tap(page, '.sheet [data-act="feeWhen"][data-arg="settle"]', wait=300)
    ok('at settle up, after the trip' in page.inner_text('#view') and abs(page.evaluate("__t.depOf()") - fixed) < 0.01 and abs(page.evaluate("__t.balOf()") - bal0) < 0.02, "At settle up: in neither the deposit nor the balance")
    tap(page, '#view [data-sheet="gpay"]', wait=300)  # Samuel, 9 Dec: Add Premium asks for payment straight away
    ok('Google Play' in page.inner_text('.sheet') and 'nothing is charged' in page.inner_text('.sheet'), "Add Premium opens the store's payment step")
    tap(page, '.sheet [data-act="premYes"]', wait=400)
    page.evaluate("__t.ACT.timeTo(7)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.split = true; __t.st.feeWhen = 'settle'; __t.render()"); page.wait_for_timeout(200)
    rows = page.evaluate("__t.PAYS().filter(r => (r.to === 'SB' || r.from === 'SB') && r.how.some(h => /Premium: your share/.test(h[0]))).length")
    ok(rows >= 5, f"Settle up: each friend's share of Premium is in their settling up, netted with the kitty's leftover money ({rows} people)")
    page.evaluate("__t.st.feeWhen = 'dep'; __t.render()"); page.wait_for_timeout(200)
    ok(page.evaluate("__t.PAYS().filter(r => r.how.some(h => /Premium: your share/.test(h[0]))).length") == 0, "...and not when it's paid with the deposit")
    ok(not errs, f"No page errors (organiser): {errs}")
    b.close()

    # ---- a friend pays their deposit
    b, page, errs = new_page(p); page.add_init_script("window.__pbbOn = true"); page.evaluate("window.__pbbOn = true")  # pay by bank tests: on for these (off in the app until a provider is signed, 11 Dec)
    page.evaluate("__t.ACT.pTimeTo(3)"); page.wait_for_timeout(400)
    page.evaluate("delete __t.st.dep[__t.me()]; __t.st.sheet = null; __t.st.arg = 'dep'; __t.st.screen = 'pmoney'; __t.render()"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    dep = page.evaluate("__t.depOf()")
    # rec 8 (25 Dec): one pay screen, the Money tab's: the old pay screen now shows it
    page.evaluate("__t.st.depAsked = true; __t.render()"); page.wait_for_timeout(200)
    v = page.inner_text('#view')
    due = page.inner_text('#pDue') if page.locator('#pDue').count() else ''
    lbl = ('£%d' % dep) if dep == int(dep) else '£%.2f' % dep
    ok(lbl in due or ('£%.2f' % dep) in due, f"Friend's deposit is the worked-out amount (£{dep}; {due[:80]!r})")
    ok('Holds the bookings' in due and 'part of your share' in due, "Friend sees what the deposit is for")
    # the friend's web page
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.locked = true; __t.st.gPaid = false; __t.go('guest')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    d = page.evaluate("__t.depOf()")
    label = ('£%d' % d) if d == int(d) else '£%.2f' % d
    ok(f'Pay Sam your {label} deposit' in v and 'How it’s worked out' in v and 'Part of your share, paid before anything is booked.' in v, f"Web page: Pay Sam your {label} deposit, how it's worked out, paid before booking, part of the share")
    tap(page, '#view [data-sheet="depWhy"]', wait=300)
    ok('How the deposit is worked out' in page.inner_text('.sheet') and 'about 30% to hold a booking' in page.inner_text('.sheet') and 'If costs come in lower' in page.inner_text('.sheet'), "How it's worked out: a sheet with each item and what happens if costs come in lower")
    ok(not errs, f"No page errors (friend): {errs}")
    b.close()

    # ---- costs under the plan: the organiser gives the difference back
    b, page, errs = new_page(p); page.add_init_script("window.__pbbOn = true"); page.evaluate("window.__pbbOn = true")  # pay by bank tests: on for these (off in the app until a provider is signed, 11 Dec)
    page.evaluate("__t.ACT.timeTo(5)"); page.wait_for_timeout(400); page.evaluate("(() => { const s = __t.st; s.balReq = false; s.bal = {}; s.balAmt = {}; __t.render(); })()")  # B330.1: the choice is there until the balance is asked for
    sv = page.evaluate("__t.saving()")
    ok(sv >= 0.5, f"Bookings came in under the plan in the example: £{sv} each")
    page.evaluate("__t.st.screen = 'todo'; __t.render()"); page.wait_for_timeout(200)
    ok('Costs came in under the plan' in page.inner_text('#view'), "Organiser's to-do: costs came in under the plan")
    page.evaluate("__t.go('money')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('Costs came in under the plan' in v and 'Off everyone’s balance' in v and 'Into the kitty' in v, "Money screen: off everyone's balance, or into the kitty")
    bal_off = page.evaluate("__t.balOf()"); kin0 = page.evaluate("__t.kIn()")
    tap(page, '#view [data-act="credit"][data-arg="kitty"]', wait=300)
    bal_k = page.evaluate("__t.balOf()"); kin1 = page.evaluate("__t.kIn()")
    ok(abs(bal_k - (bal_off + sv)) < 0.02, f"Into the kitty: balances stay as planned (£{bal_off} -> £{bal_k})")
    ok(kin1 > kin0 + 0.5, f"...and the kitty has more in it ({kin0:.2f} -> {kin1:.2f})")
    page.evaluate("__t.st.mSeg = 'bal'; __t.st.credit = 'kitty'; __t.go('money')"); page.wait_for_timeout(150)
    ok('each of it goes into the kitty' in page.inner_text('#view') or print(page.evaluate('[__t.st.mSeg,__t.st.credit,__t.saving(),__t.creditOpen(),__t.st.balReq]'), page.inner_text('#view')[:300]), "The money page says how much of the balance is for the kitty")
    page.evaluate("__t.st.screen = 'todo'; __t.render()"); page.wait_for_timeout(200)
    ok('Costs came in under the plan' not in page.inner_text('#view'), "Choosing clears the to-do")
    page.evaluate("__t.go('money')"); page.wait_for_timeout(300)
    tap(page, '#view [data-act="credit"][data-arg="bal"]', wait=300)
    ok(abs(page.evaluate("__t.balOf()") - bal_off) < 0.02, "Off everyone's balance: back to the lower balance")
    # a deposit bigger than the (lower) share comes back at settle up
    page.evaluate("__t.st.depFix = __t.st.depFix.map((x, n) => n ? x : [x[0], x[1] + 400, true]); __t.st.depAmt = {}; __t.render()"); page.wait_for_timeout(200)  # money review (28 Dec): what was paid is kept, so they paid this bigger deposit
    backs = page.evaluate("__t.PAYS().filter(r => r.from === 'SB' && r.how.some(h => /Deposit back/.test(h[0]))).length")
    ok(backs >= 1, f"Paid more than their share: the deposit difference comes back at settle up ({backs} people)")
    ok(not errs, f"No page errors (money back): {errs}")
    b.close()

    # ---- friends: how the deposit is worked out, and where a saving went
    b, page, errs = new_page(p); page.add_init_script("window.__pbbOn = true"); page.evaluate("window.__pbbOn = true")  # pay by bank tests: on for these (off in the app until a provider is signed, 11 Dec)
    page.evaluate("__t.ACT.pTimeTo(3)"); page.wait_for_timeout(400)
    page.evaluate("delete __t.st.dep[__t.me()]; __t.st.arg = 'dep'; __t.st.screen = 'ppay'; __t.st.sheet = 'depOrg'; __t.render()"); page.wait_for_timeout(300)  # rec 8 (25 Dec): one pay screen; the workings are its sheet
    v = page.inner_text('.sheet')
    ok('how the deposit is worked out' in v.lower() and 'Suppliers usually want about 30% to hold a booking' in v, "Deposit: how it's worked out")
    ok('before anything is booked' in v and 'part of each person’s share, not extra' in v and 'If costs come in lower, Sam takes the difference off your balance or puts it in the kitty' in v, "Deposit: paid before booking, part of the share, and what happens if costs come in lower")
    page.evaluate("__t.ACT.pTimeTo(5)"); page.wait_for_timeout(400)
    if page.evaluate("__t.saving()") >= 0.5:
        page.evaluate("__t.st.credit = 'kitty'; __t.st.screen = 'pcost'; __t.render()"); page.wait_for_timeout(300)
        ok('Costs came in under the plan' in page.inner_text('#view') and 'put it in the kitty for you' in page.inner_text('#view'), "Friend's costs: where the saving went")
    else:
        ok(True, "Friend's costs: no saving at this stage in the example")
    ok(not errs, f"No page errors (friend money back): {errs}")
    b.close()

print("\nFAILED:" if fails else "\nALL PASSED", fails if fails else "")
