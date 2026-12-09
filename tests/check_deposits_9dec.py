"""Deposits (Samuel, 9 Dec: "What booking needs"): each person's deposit is their share of what the suppliers
need to book, item by item (about 30% of each booking), not a flat £75; an estimate ("about") until the guest
list is locked, then fixed, with any later difference in the balance. The organiser picks when friends pay
back their share of Premium: with their deposit (default), their balance, or at settle up."""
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
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(3)"); page.wait_for_timeout(400)
    lines = page.evaluate("__t.depLines()")
    dep = page.evaluate("__t.depOf()")
    ok(len(lines) >= 3 and all(not c for _, _, c in lines) and abs(sum(v for _, v, _ in lines) - dep) < 0.01, f"Before locking: {len(lines)} items, all estimates, adding up to £{dep}")
    ok(dep != 75 and 40 < dep < 200, f"Not a flat £75: £{dep}")
    page.evaluate("__t.go('lock')"); page.wait_for_timeout(300)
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
    ok(page.evaluate("(() => { const v = document.querySelector('#view'); return v.scrollHeight <= v.clientHeight + 1; })()"), "Free vs Premium still fits on one screen")
    tap(page, '#view [data-sheet="feeWhen"]', wait=300)
    sh = page.inner_text('.sheet')
    ok('When do friends pay you back?' in sh and 'With their deposit' in sh and 'With their balance' in sh and 'At settle up' in sh, "Change: deposit, balance or settle up")
    bal0 = page.evaluate("__t.balOf()")
    tap(page, '.sheet [data-act="feeWhen"][data-arg="bal"]', wait=300)
    ok('Everyone pays you back £%.2f with their balance' % fee in page.inner_text('#view') and abs(page.evaluate("__t.depOf()") - fixed) < 0.01 and abs(page.evaluate("__t.balOf()") - (bal0 + fee)) < 0.02, "With their balance: out of the deposit, into the balance")
    page.evaluate("__t.sheet('feeWhen')"); page.wait_for_timeout(200)
    tap(page, '.sheet [data-act="feeWhen"][data-arg="settle"]', wait=300)
    ok('at settle up, after the trip' in page.inner_text('#view') and abs(page.evaluate("__t.depOf()") - fixed) < 0.01 and abs(page.evaluate("__t.balOf()") - bal0) < 0.02, "At settle up: in neither the deposit nor the balance")
    tap(page, '#view [data-act="premYes"]', wait=400)
    page.evaluate("__t.ACT.timeTo(7)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.split = true; __t.st.feeWhen = 'settle'; __t.render()"); page.wait_for_timeout(200)
    rows = page.evaluate("__t.PAYS().filter(r => r.to === 'SB' && r.how.some(h => /Premium: your share/.test(h[0]))).length")
    ok(rows >= 5, f"Settle up: each friend owes their share of Premium ({rows} people)")
    page.evaluate("__t.st.feeWhen = 'dep'; __t.render()"); page.wait_for_timeout(200)
    ok(page.evaluate("__t.PAYS().filter(r => r.how.some(h => /Premium: your share/.test(h[0]))).length") == 0, "...and not when it's paid with the deposit")
    ok(not errs, f"No page errors (organiser): {errs}")
    b.close()

    # ---- a friend pays their deposit
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.pTimeTo(3)"); page.wait_for_timeout(400)
    page.evaluate("delete __t.st.dep[__t.me()]; __t.st.sheet = null; __t.st.arg = 'dep'; __t.st.screen = 'ppay'; __t.render()"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    dep = page.evaluate("__t.depOf()")
    amt = re.search(r'Amount\s+£([\d,]+\.\d\d)', v)
    ok(amt is not None and abs(money(amt.group(1)) - dep) < 0.01, f"Friend's deposit is the worked-out amount (£{dep})")
    ok('what it pays for' in v.lower() and 'usually about 30%' in v and 'Anything left is in your balance' in v, "Friend sees what it pays for")
    names = [n for n, _, _ in page.evaluate("__t.depLines()")]
    ok(all(n in v for n in names), f"...item by item ({len(names)})")
    ok(('Pay £%s from your banking app' % (('%d' % dep) if dep == int(dep) else '%.2f' % dep)) in v, "The pay button asks for the deposit")
    # the friend's web page
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.locked = true; __t.st.gPaid = false; __t.go('guest')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    d = page.evaluate("__t.depOf()")
    label = ('£%d' % d) if d == int(d) else '£%.2f' % d
    ok(f'Pay Sam your {label} deposit' in v and 'What it pays for' in v, f"Web page: Pay Sam your {label} deposit, and what it pays for")
    tap(page, '#view [data-sheet="depWhy"]', wait=300)
    ok('What the deposit pays for' in page.inner_text('.sheet') and 'usually about 30%' in page.inner_text('.sheet'), "What it pays for: a sheet with each item")
    ok(not errs, f"No page errors (friend): {errs}")
    b.close()

print("\nFAILED:" if fails else "\nALL PASSED", fails if fails else "")
