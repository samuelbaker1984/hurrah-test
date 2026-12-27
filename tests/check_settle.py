"""Settle up: a summary, 'You owe' and 'Owed to you' (tap a person for the details and how to
pay), payment details inside 'Owed to you', reminders, and the person paid confirms."""
import re

from common import new_page, sync_playwright, tap

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def toast(page):
    return page.inner_text('.toast') if page.locator('.toast').count() else ''


def sheet(page):
    return page.inner_text('.sheet') if page.locator('.sheet').count() else ''


with sync_playwright() as p:
    # organiser, after the trip
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(7)"); page.wait_for_timeout(300)
    page.evaluate("__t.st.pass = false; __t.go('settle')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    print('   top:', v[:260].replace('\n', ' | '))
    # screens review (27 Dec): one total ("Overall, …"), then each person: to confirm, you owe, kitty money back, owed to you
    m = re.search(r'OVERALL, (COMES BACK TO YOU|YOU PAY OUT|YOU’RE EVEN)\s+£([\d,.]+)', v)
    sc = page.locator('#view [data-settlecard]')
    amts = [float(x.replace('−', '-').replace('£', '').replace(',', '')) for x in re.findall(r'−?£[\d,]+(?:\.\d\d)?', ' '.join(sc.locator('.owa').all_inner_texts()))]
    tot = float(m.group(2).replace(',', '')) if m else None
    ok(m is not None and amts and abs(abs(sum(amts)) - tot) < 0.02 and (sum(amts) < 0) == (m.group(1) == 'YOU PAY OUT'), f"Summary: one total, and the rows add up to it ({m and m.group(0)}; {amts})")
    ok(-1 < v.find('You owe ') < v.find(' owes you') < v.rfind('Between others'), "Order: what you owe, then what you're owed, then Between others")
    ok('pays Jack' not in v and re.search(r'Between others\s+\d+ payments · \d+ settled', v) is not None, "Between others is folded away")
    ok('How they pay you' in v and '04-00-04' in v, "Your payment details sit in 'Owed to you'")
    ok('Sort code' not in v, "Other people's bank details aren't on the main page")
    # drill into the person you owe
    page.locator('#view [data-sheet="payPerson"]').first.click(); page.wait_for_timeout(300)
    sh = sheet(page)
    ok(re.search(r'You owe \w+ £[\d.]+', sh) is not None and 'what it’s for' in sh.lower() and 'by bank transfer' in sh and 'Sort code' in sh, "Their page: amount, what it's for, how to pay them")
    tap(page, '.sheet [data-act="settleMine"]', wait=300)
    ok(re.search(r'You’ve marked it as paid\. \w+ confirms when it arrives', sheet(page)) is not None, "Your payment waits for the person you paid")
    page.wait_for_timeout(4300)
    ok(re.search(r'\w+ confirmed your £[\d.]+ arrived', toast(page)) is not None and 'Paid and confirmed' in sheet(page), "They confirm it arrived")
    tap(page, '.sheet [data-close]', wait=300)
    # someone who owes you: drill in and remind (Free: copy a message)
    rows = page.locator('#view [data-sheet="payPerson"]', has_text='Not paid yet')
    sh = ''
    for i in range(rows.count()):  # the kitty money now comes back through settling up, so Sam owes several people too
        rows.nth(i).click(); page.wait_for_timeout(300)
        sh = sheet(page)
        if re.search(r'\w+ owes you £', sh):
            nm_owed = re.search(r'(\w+) owes you £', sh).group(1)
            break
        page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(150)
    ok(re.search(r'\w+ owes you £[\d.]+', sh) is not None and 'Remind' in sh, "Their page: what they owe and Remind")
    tap(page, '.sheet [data-act="remindPay"]', wait=300)
    ok('Send this reminder yourself' in sheet(page) and 'you owe me £' in sheet(page), "Free: a reminder message to copy")
    tap(page, '.sheet [data-act="remindCopied"]', wait=300)
    page.locator('#view [data-sheet="payPerson"]', has_text=nm_owed).first.click(); page.wait_for_timeout(300)
    ok('Reminded today' in sheet(page), "Reminded once today")
    tap(page, '.sheet [data-close]', wait=300)
    # Remind all: the app writes one message for the group chat, the organiser sends it (10 Dec: we send nothing ourselves)
    page.evaluate("__t.st.remD = {}; __t.render()"); page.wait_for_timeout(200)
    if page.locator('#view [data-act="remindAll"]').count():  # only with two or more owing you (27 Dec); one person has Remind on their row
        tap(page, '#view [data-act="remindAll"]', wait=300)
        ok('Hi all, a quick reminder' in sheet(page) and 'Share to WhatsApp' in sheet(page) and 'Premium' not in sheet(page), "Remind all: one message for the group chat, shared by you")
    page.evaluate("__t.st.sheet = null; __t.st.pass = true; __t.render()"); page.wait_for_timeout(200)   # Premium's own view, below
    # someone says they've paid you: Confirm on the row
    page.evaluate("__t.st.settle = {...__t.st.settle, p3: 'said', p4: 'said'}; __t.render()"); page.wait_for_timeout(200)
    v = page.inner_text('#view')
    ok('ACTION NEEDED' in v.upper() and page.locator('#view [data-act="settleOk"]').count() == 1, "The card says action needed; Confirm on the row")
    tap(page, '#view [data-act="othToggle"]', wait=300)
    ok(re.search(r'Says they’ve paid\. \w+ confirms', page.inner_text('#view')) is not None, "Between others opens and says who confirms")
    page.locator('#view [data-act="settleOk"]').click(); page.wait_for_timeout(300)
    ok('payment is settled' in toast(page), "Confirmed from the row")
    # change details: bank details plus an optional Monzo.me or PayPal.Me link
    tap(page, '#view [data-sheet="payDet"]', wait=300)
    ok(page.locator('.sheet [data-act="pdMode"]').count() == 0 and page.locator('.sheet #pdSort').count() == 1 and page.locator('.sheet #pd_monzo').count() == 1, "Payment details: bank details and a link together, no either-or switch")
    page.fill('#pdSort', '123'); tap(page, '.sheet [data-act="pdSave"]', wait=200)
    ok('sort code is 6 numbers' in toast(page), "Checks the sort code")
    page.fill('#pdSort', '04-00-04'); page.fill('#pd_monzo', 'https://monzo.me/samtest'); tap(page, '.sheet [data-act="pdSave"]', wait=300)
    v = page.inner_text('#view')
    ok('monzo.me/samtest' in v and '04-00-04' in v and 'Changed just now' in v and 'details changed' in toast(page), "Saved bank details and a payment link; changes are flagged")
    tap(page, '#view [data-sheet="settleHow"]', wait=300); hs = page.inner_text('div.sheet')  # B300 (27 Dec): the explanation is behind "How settling up works"
    ok('They get buttons to pay you with PayPal, Monzo or Revolut' in hs and 'banking app' not in hs and 'They get buttons' not in v, "Says friends get PayPal, Monzo and Revolut buttons, in that order (pay by bank is off for now, 11 Dec), behind How settling up works")
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)
    page.screenshot(path='/tmp/settle_org.png', full_page=False)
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
    ok(re.search(r'OVERALL, YOU PAY OUT\s+£[\d.]+', v) is not None and v.count('You owe ') == 2 and ' owes you' not in v, "Friend's summary shows only what they owe (one total, a row each)")
    page.locator('#view [data-sheet="payPerson"]', has_text='Sam').first.click(); page.wait_for_timeout(300)
    sh = sheet(page)
    ok(re.search(r'Pay £[\d.]+ with Monzo', sh) is not None and 'from your banking app' not in sh and 'Pay by bank transfer' in sh and 'Sort code' not in sh, "Friend: pay Sam with Monzo first, then bank transfer (no pay by bank for now)")
    tap(page, '.sheet [data-act="bankOpen"]', wait=250)
    ok('Bank transfer' in sheet(page) and 'Sort code' in sheet(page), "Friend sees Sam's bank details for a transfer, in place")
    tap(page, '.sheet [data-close]', wait=300)
    # B47 (15 Dec): one payment per pair, so Harry's tapas debt to Sam is settled first; otherwise Sam's share of Harry's bill comes off it
    page.evaluate("__t.st.settle = Object.assign({}, __t.st.settle, {p3: 'done'})")
    page.evaluate("__t.ACT.openAdd(); __t.st.ab.amt = 64; __t.st.ab.split = 'Equally'; __t.ACT.addBill()"); page.wait_for_timeout(300)
    page.evaluate("__t.tabTo('bills')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok(' owes you' in v and 'Remind everyone who owes you' in v, "Friend owed money can remind")
    ok('Add your details' in v, "Friend is asked to add how to pay them")
    page.evaluate("__t.st.screen = 'phome'; __t.render()"); page.wait_for_timeout(200)
    ok('Add how people pay you' in page.inner_text('#view'), "Friend's Home: add how people pay you")
    page.evaluate("__t.tabTo('bills')"); page.wait_for_timeout(300)
    tap(page, '#view [data-sheet="payDet"]', wait=300)
    ok('made-up bank details' in sheet(page), "Sheet says to use made-up bank details")
    page.fill('#pdName', 'Test Person'); page.fill('#pdSort', '11 22 33'); page.fill('#pdAcct', '12345678')
    tap(page, '.sheet [data-act="pdSave"]', wait=300)
    ok('11-22-33' in page.inner_text('#view'), "Friend's bank details saved")
    page.wait_for_timeout(4800)
    v = page.inner_text('#view')
    ok(toast(page).startswith('Sam marked £') and re.search(r'says (they’ve )?paid', v, re.I) and 'ACTION NEEDED' in v.upper(), "A friend's debtor marks it as paid")
    page.evaluate("__t.st.screen = 'phome'; __t.render()"); page.wait_for_timeout(200)
    ok(re.search(r'Confirm \w+ paid you', page.inner_text('#view')) is not None, "Friend's Home: confirm they paid you")
    page.evaluate("__t.tabTo('bills')"); page.wait_for_timeout(300)
    page.locator('#view [data-act="settleOk"]').first.click(); page.wait_for_timeout(300)
    ok('paid and confirmed' in page.inner_text('#view').lower() and 'Sam’s payment is settled' in toast(page), "Friend confirms it arrived; names read right")
    page.screenshot(path='/tmp/settle_friend.png')
    ok(not errs, f"No page errors (friend): {errs}")
    b.close()

# payment details are never sent with feedback: a comment pinned on them records a placeholder
with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(7)"); page.wait_for_timeout(300)
    page.evaluate("__t.go('settle')"); page.wait_for_timeout(300)
    page.evaluate("__t.fb.name = 'Test'")
    page.evaluate("__t.ACT.comStart && __t.ACT.comStart()"); page.wait_for_timeout(300)
    page.locator('#view [data-private]').first.click(position={'x': 20, 'y': 30}); page.wait_for_timeout(300)
    spot = page.evaluate("__t.fb.spot")
    print('   spot:', spot)
    ok(spot == 'Payment details (hidden)', "A comment pinned on payment details doesn't copy them")
    ok(not errs, f"No page errors (feedback): {errs}")
    b.close()

print("\nFAILED:" if fails else "\nALL PASSED", fails if fails else "")
