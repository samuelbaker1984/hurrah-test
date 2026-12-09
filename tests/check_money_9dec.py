"""Samuel's test of Ryan's stag (9 Dec, 22:19-22:44): the guest of honour toggle works and prices follow; what happens
next instead of how the money works; your own deposit starts unpaid and you mark it yourself; the money page in order
(budget, the cost now, the deposit, the balance) with reminder toggles; one cost figure across screens; the kitty's
who's in; the Kitty tab once it's set up; supplier messages you can edit and check; see the plan as someone else."""
import re

from common import new_page, sync_playwright, tap

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(3)"); page.wait_for_timeout(400)
    page.evaluate("__t.go('lock')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('What happens next' in v and 'How the money works' not in v, "Lock screen: what happens next, not how the money works")
    m0 = re.search(r'(\d+) going · (\d+) paying · about £([\d,]+) each', v)
    h0 = page.evaluate("__t.st.honPays")
    tap(page, '#view [data-act="honTog"]', wait=300)
    v1 = page.inner_text('#view')
    m1 = re.search(r'(\d+) going · (\d+) paying · about £([\d,]+) each', v1)
    ok(page.evaluate("__t.st.honPays") != h0, "The guest of honour toggle switches")
    ok(m0 and m1 and m0.group(2) != m1.group(2) and m0.group(3) != m1.group(3), f"...and the paying count and price follow ({m0 and m0.groups()} -> {m1 and m1.groups()})")
    tap(page, '#view [data-act="honTog"]', wait=300)
    ok(page.evaluate("__t.st.honPays") == h0, "...and switches back")
    lock_price = m0.group(3) if m0 else None
    tap(page, '#view [data-act="lock"]', wait=400)
    if page.locator('#view [data-act="premNo"]').count():
        tap(page, '#view [data-act="premNo"]', wait=400)
    ok(page.evaluate("__t.st.dep.SB") != 'paid', "Locking doesn't mark your own deposit as paid")
    page.evaluate("__t.tabTo('group')"); page.wait_for_timeout(300)
    ok('I’ve paid my deposit' in page.inner_text('#view'), "Group: 'I've paid my deposit' on your row")
    tap(page, '#view [data-act="myDep"]', wait=300)
    ok(page.evaluate("__t.st.dep.SB") == 'paid', "...which marks it paid, with no approval step")

    page.evaluate("__t.go('money')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    idx = [v.find(x) for x in ['1 · YOUR BUDGET', '2 · THE COST NOW', '3 · THE DEPOSIT', '4 · THE BALANCE']]
    if -1 in idx:
        idx = [v.lower().find(x) for x in ['1 · your budget', '2 · the cost now', '3 · the deposit', '4 · the balance']]
    ok(-1 not in idx and idx == sorted(idx), f"Money page in order: budget, the cost now, the deposit, the balance ({idx})")
    ok(v.count('Remind anyone who hasn’t paid') == 2, "A reminder toggle for the deposit and for the balance")
    mm = re.search(r'About £([\d,]+) each', v)
    ok(mm and lock_price and mm.group(1) == lock_price, f"The cost now matches the lock screen ({mm and mm.group(1)} vs {lock_price})")
    ok('How it’s worked out' in v, "How it's worked out, one tap away")
    if not page.evaluate("__t.st.pass"):
        tap(page, '#view [data-act="autoRem"][data-arg="dep"]', wait=300)
        ok(page.evaluate("__t.st.screen") == 'premium', "On Free, the reminder toggle opens Premium")

    # the kitty: who's in, the guest of honour toggle, and the tab once it's set up
    page.evaluate("__t.st.screen = 'home'; __t.st.stack = []; __t.render(); __t.sheet('kittyset')"); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    ok('who’s in?' in sh.lower() and ('deselect all' in sh.lower() or 'select all' in sh.lower()), "Kitty set-up: who's in, with select or deselect all")
    n0 = page.evaluate("__t.kitPick().length")
    tap(page, '.sheet [data-act="kAll"]', wait=200)
    n1 = page.evaluate("__t.kitPick().length")
    ok(n1 != n0, f"Select or deselect all changes who's in ({n0} -> {n1})")
    if n1 < n0:
        tap(page, '.sheet [data-act="kAll"]', wait=200)
    hon0 = page.evaluate("__t.kitPick().includes('TS')")
    tap(page, '.sheet [data-act="kHon"]', wait=200)
    ok(page.evaluate("__t.kitPick().includes('TS')") != hon0, "The guest of honour has their own in or out toggle")
    if page.evaluate("__t.kitPick().includes('TS')"):
        tap(page, '.sheet [data-act="kHon"]', wait=200)
    ok(not page.evaluate("__t.kittyIn().includes('TS')"), "Out of the kitty means never asked for a top-up")
    tap(page, '.sheet [data-act="kittySave"]', wait=300)
    page.evaluate("__t.tabTo('home')"); page.wait_for_timeout(300)
    ok(page.locator('[data-tab="kitty"]').count() > 0 and page.locator('[data-tab="bills"]').count() == 0, "The Kitty tab shows once it's set up; Bills only near the trip")

    # supplier messages: edit, read back, confirm
    page.evaluate("__t.st.pass = true; __t.render(); __t.sheet('askAll')"); page.wait_for_timeout(300)
    if page.locator('.sheet [data-act="askEdit"]').count():
        tap(page, '.sheet [data-act="askEdit"]', wait=300)
        page.fill('#askT', 'Can we come at 2pm instead? What is the group price?')
        tap(page, '.sheet [data-act="askRead"]', wait=300)
        sh = page.inner_text('.sheet')
        ok('Here’s what we’ll ask' in sh and 'Can we come at 2pm instead?' in sh and 'What is the group price?' in sh, "An edited message is read back as what we'll ask")
        ok(page.locator('.sheet [data-act="sendAll"][disabled]').count() == 1, "...and nothing can be sent until it's confirmed")
        tap(page, '.sheet [data-act="askOk"]', wait=300)
        ok(page.locator('.sheet [data-act="sendAll"][disabled]').count() == 0 and 'Edited' in page.inner_text('.sheet'), "That's right: saved, and Send is back")
    else:
        ok(False, "Check before we send has Edit on each message")
    page.evaluate("__t.st.sheet = null; __t.render()")

    # see the plan as someone else
    page.evaluate("__t.tabTo('itin')"); page.wait_for_timeout(300)
    tap(page, '#view [data-sheet="seeAs"]', wait=300)
    sh = page.inner_text('.sheet')
    ok('As a friend sees it' in sh and 'sees it' in sh, "See it as: a friend, or the guest of honour")
    tap(page, '.sheet [data-act="seeFriend"]', wait=300)
    ok('This is what your friends see' in page.inner_text('#view') and 'Not asked yet' not in page.inner_text('#view'), "As a friend: no booking details")
    tap(page, '#view [data-act="seeMine"]', wait=300)
    ok('This is what your friends see' not in page.inner_text('#view'), "Back to your view")
    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

print(f"\n{len(fails)} failed" if fails else "\nALL PASS")
