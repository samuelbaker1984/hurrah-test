"""Settle up: the person owed adds how to pay them, reminds, and confirms the money arrived."""
import re

from common import new_page, sync_playwright, tap

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def toast(page):
    return page.inner_text('.toast') if page.locator('.toast').count() else ''


with sync_playwright() as p:
    # organiser, after the trip
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(7)"); page.wait_for_timeout(300)
    page.evaluate("__t.st.pass = false; __t.go('settle')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('How people pay you' in v and '04-00-04' in v and 'Only the people who owe you see this' in v, "Organiser sees how people pay them")
    ok('Pay ' in v and 'by bank transfer' in v and 'Sort code' in v, "'You pay' shows the other person's bank details")
    ok(page.locator('#view [data-act="remindPay"]').count() >= 1, "Remind on money owed to you")
    # Free: copy a message
    page.locator('#view [data-act="remindPay"]').first.click(); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    ok('Send this reminder yourself' in sh and 'you owe me £' in sh, "Free: a reminder message to copy")
    tap(page, '.sheet [data-act="remindCopied"]', wait=300)
    ok('Reminded today' in page.inner_text('#view'), "Then it shows 'Reminded today'")
    # Premium: the app sends it
    page.evaluate("__t.st.pass = true; __t.st.remD = {}; __t.render()"); page.wait_for_timeout(200)
    page.locator('#view [data-act="remindPay"]').first.click(); page.wait_for_timeout(300)
    ok('Reminder sent to' in toast(page) and 'Reminded today' in page.inner_text('#view'), "Premium: the app sends it, once a day")
    # paying someone: they confirm, not you
    page.locator('#view [data-act="settleMine"]').first.click(); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok(re.search(r'Sent\. \w+ confirms when it arrives', v) is not None, "Your payment waits for the person you paid")
    page.wait_for_timeout(4300)
    ok(re.search(r'\w+ confirmed your £[\d.]+ arrived', toast(page)) is not None, "They confirm it arrived")
    ok(page.locator('#view [data-act="settleMine"]').count() == 0 and 'Sent.' not in page.inner_text('#view'), "Then it's paid")
    # someone else's payment: the person paid confirms
    page.evaluate("__t.st.settle = {...__t.st.settle, p4: 'said', p5: 'open'}; __t.render()"); page.wait_for_timeout(200)
    ok(re.search(r'says they’ve paid\. \w+ confirms', page.inner_text('#view')) is not None, "Between others: the person paid confirms")
    # change details to a payment link
    tap(page, '#view [data-sheet="payDet"]', wait=300)
    tap(page, '.sheet [data-act="pdMode"][data-arg="bank"]', wait=200)
    page.fill('#pdSort', '123'); tap(page, '.sheet [data-act="pdSave"]', wait=200)
    ok('sort code is 6 numbers' in toast(page), "Checks the sort code")
    tap(page, '.sheet [data-act="pdMode"][data-arg="link"]', wait=200)
    page.fill('#pdLink', 'https://monzo.me/samtest'); tap(page, '.sheet [data-act="pdSave"]', wait=300)
    v = page.inner_text('#view')
    ok('monzo.me/samtest' in v and 'Changed just now' in v, "Saved a payment link; changes are flagged")
    ok('details changed' in toast(page), "Says the people who owe you are told")
    ok(not errs, f"No page errors (organiser): {errs}")
    # organiser's Home to-do wording, on the trip
    page.evaluate("__t.ACT.timeTo(6)"); page.wait_for_timeout(300)
    page.evaluate("__t.st.screen = 'todo'; __t.render()"); page.wait_for_timeout(200)
    ok(re.search(r'Confirm \w+ paid you', page.inner_text('#view')) is not None, "Home to-do: 'Confirm Raj paid you'")
    b.close()

    # friend on the trip
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.pTimeTo(4)"); page.wait_for_timeout(300)
    page.evaluate("__t.tabTo('bills')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('Pay Sam by bank transfer' in v and 'Sort code' in v, "Friend sees how to pay Sam")
    page.evaluate("__t.ACT.openAdd(); __t.st.ab.amt = 64; __t.st.ab.split = 'Equally'; __t.ACT.addBill()"); page.wait_for_timeout(300)
    page.evaluate("__t.tabTo('bills')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('owed to you' in v.lower() and page.locator('#view [data-act="remindPay"]').count() >= 1, "Friend owed money can remind")
    ok('Add how to pay you' in v, "Friend is asked to add how to pay them")
    page.evaluate("__t.st.screen = 'phome'; __t.render()"); page.wait_for_timeout(200)
    ok('Add how people pay you' in page.inner_text('#view'), "Friend's Home: add how people pay you")
    page.evaluate("__t.tabTo('bills')"); page.wait_for_timeout(300)
    tap(page, '#view [data-sheet="payDet"]', wait=300)
    ok('made-up details' in page.inner_text('.sheet'), "Sheet says to use made-up details")
    page.fill('#pdName', 'Test Person'); page.fill('#pdSort', '11 22 33'); page.fill('#pdAcct', '12345678')
    tap(page, '.sheet [data-act="pdSave"]', wait=300)
    ok('11-22-33' in page.inner_text('#view') and 'Only the people who owe you see this' in page.inner_text('#view'), "Friend's bank details saved")
    page.wait_for_timeout(4800)
    v = page.inner_text('#view')
    ok(toast(page).startswith('Sam marked £') and 'says they’ve paid. Check, then confirm' in v, "A friend's debtor marks it as paid")
    page.evaluate("__t.st.screen = 'phome'; __t.render()"); page.wait_for_timeout(200)
    ok(re.search(r'Confirm \w+ paid you', page.inner_text('#view')) is not None, "Friend's Home: confirm they paid you")
    page.evaluate("__t.tabTo('bills')"); page.wait_for_timeout(300)
    page.locator('#view [data-act="settleOk"]').first.click(); page.wait_for_timeout(300)
    ok('Paid and confirmed' in page.inner_text('#view'), "Friend confirms it arrived")
    ok('You’s' not in toast(page) and 'Sam’s payment is settled' in toast(page), f"Names read right in the friend's view: {toast(page)}")
    page.screenshot(path='/tmp/settle_friend.png')
    ok(not errs, f"No page errors (friend): {errs}")
    b.close()

# payment details are never sent with feedback: a comment pinned on them records a placeholder
with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(7)"); page.wait_for_timeout(300)
    page.evaluate("__t.go('settle')"); page.wait_for_timeout(300)
    sent = []
    page.route("**/formResponse", lambda r: (sent.append(r.request.post_data or ''), r.fulfill(status=200, body='')))
    page.evaluate("__t.fb.name = 'Test'")
    page.evaluate("__t.ACT.comStart && __t.ACT.comStart()"); page.wait_for_timeout(300)
    page.locator('#view [data-private]').first.click(position={'x': 20, 'y': 40}); page.wait_for_timeout(300)
    spot = page.evaluate("__t.fb.spot")
    print('   spot:', spot)
    ok(spot == 'Payment details (hidden)', "A comment pinned on payment details doesn't copy them")
    ok(not errs, f"No page errors (feedback): {errs}")
    b.close()
print("\nFAILED:" if fails else "\nALL PASSED", fails if fails else "")
