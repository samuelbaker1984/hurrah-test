"""Samuel's test of Ryan's stag (9 Dec, 22:19-22:44): the guest of honour toggle works and prices follow; what happens
next instead of how the money works; your own deposit starts unpaid and you mark it yourself; the money page in order
(what each pays, the deposit, the balance, who's paid; simplified 10 Dec); one cost figure across screens; the kitty's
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
    ok(page.locator('#view [data-sheet="lockMeans"]').count() == 1 and 'How the money works' not in v, "Lock screen: what happens next behind 'What locking means' (L3), not how the money works")
    page.evaluate("__t.st.sheet = 'lockMeans'; __t.render()"); page.wait_for_timeout(200)
    ok('what happens next' in page.inner_text('.sheet').lower(), "...which says what happens next"); page.evaluate("__t.st.sheet = null; __t.render()")
    # rec 4 (25 Dec): before locking, Lock shows who's said yes and the planned group's price; "Locking now counts…" what it comes to
    m0 = re.search(r'· about £([\d,]+) each', v); p0 = page.evaluate("__t.C().pay")
    n0 = re.search(r'Locking now counts the (\d+) going[^:]*: about £([\d,]+) each', v)
    h0 = page.evaluate("__t.st.honPays")
    tap(page, '#view [data-act="honTog"]', wait=300)
    v1 = page.inner_text('#view')
    m1 = re.search(r'· about £([\d,]+) each', v1); p1 = page.evaluate("__t.C().pay")
    ok(page.evaluate("__t.st.honPays") != h0, "The guest of honour toggle switches")
    ok(m0 and m1 and p0 != p1 and m0.group(1) != m1.group(1), f"...and the paying count and price follow ({p0}, {m0 and m0.group(1)} -> {p1}, {m1 and m1.group(1)})")
    tap(page, '#view [data-act="honTog"]', wait=300)
    ok(page.evaluate("__t.st.honPays") == h0, "...and switches back")
    lock_price = n0.group(2) if n0 else (m0.group(1) if m0 else None)
    tap(page, '#view [data-act="lock"]', wait=400)
    if page.locator('#view [data-act="premNo"]').count():
        tap(page, '#view [data-act="premNo"]', wait=400)
    page.evaluate("__t.render()"); page.wait_for_timeout(200)
    ok(page.evaluate("__t.st.dep.SB") == 'paid', "Locking marks your own deposit as paid (Samuel, 24 Dec: the organiser holds the money)")
    page.evaluate("__t.tabTo('group')"); page.wait_for_timeout(300)
    ok('I’ve paid my deposit' not in page.inner_text('#view'), "Group: no 'I've paid my deposit' on your own row")

    page.evaluate("__t.go('money')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    # the money page made simple (Samuel, 10 Dec): what each pays, the deposit, the balance, who's paid, how it's worked out
    vl = v.lower()
    # Money tab v4 (Samuel, 22 Dec): who needs checking, then the deposit or balance with everyone's status, then How it's worked out
    idx = [vl.find(x) for x in ['\ndeposit\n', 'remaining balance', 'each · due' if 'each · due' in vl else 'not asked for yet', 'how it’s worked out']]  # 24 Dec: before the deposit is asked, 'Not asked for yet' with the button
    ok(-1 not in idx and idx == sorted(idx), f"Money page in order: deposit and balance switch, then How it's worked out ({idx})")
    ok('Remind anyone who hasn’t paid' not in v and 'Premium' not in v, "No Premium reminder switches on the money page")
    mm = re.search(r'how it’s worked out\s+£([\d,]+)(?:\.\d\d)? each', vl)
    fl = page.evaluate("__t.flPart()")
    lp = int(lock_price.replace(',', '')) if lock_price else None
    ok(mm and lp is not None and abs(int(mm.group(1).replace(',', '')) + fl - lp) <= 1, f"What each pays (plus their flights) matches the lock screen ({mm and mm.group(1)} + {fl} vs {lock_price})")
    tap(page, '#view [data-sheet="moneyHow"]', wait=300)
    sh = page.inner_text('.sheet')
    ok('what each person pays' in sh.lower() and 'deposit' in sh.lower() and 'balance' in sh.lower() and 'the whole group' in sh.lower(), "How it's worked out: one place, three answers")
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)
    if page.locator('#view [data-act="nudge"]').count():
        tap(page, '#view [data-act="nudge"]', wait=300)
        sh = page.inner_text('.sheet')
        ok('Share to WhatsApp' in sh and 'deposit' in sh.lower() and 'Premium' not in sh, "Send a reminder: written for you, sent by you on WhatsApp")
        page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)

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
    ok(page.locator('[data-tab="money"]').count() > 0 and page.locator('[data-tab="kitty"]').count() == 0, "(B75: since 13 Dec the kitty and bills live in the Money tab) the Money tab is there, no separate Kitty tab")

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
