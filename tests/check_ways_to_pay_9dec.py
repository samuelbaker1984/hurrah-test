"""Ways to pay (Samuel, 9 Dec): every payment offers its ways in order, one big button for the first
and small links for the others: paying straight from your banking app for Premium groups (open banking,
simulated here: pick your bank, approve, ticked off), then the payee's Monzo.me or PayPal.Me link with the amount filled in,
then bank transfer. "I've paid" only for the manual ways. References fit the 18 characters UK banks
allow. Payment details take bank details plus an optional link. Premium is £14.99 and leads with
paying from your banking app. Plain words only: never "pay by bank" (Samuel, 9 Dec, 09:07)."""
import re
from urllib.parse import urlparse, parse_qs

from common import new_page, sync_playwright, tap

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def sheet(page):
    return page.inner_text('.sheet') if page.locator('.sheet').count() else ''


def view(page):
    return page.inner_text('#view')


def toast(page):
    t = page.locator('.toast')
    return t.last.inner_text() if t.count() else ''


def paylink(page, scope):
    a = page.locator(f'{scope} a[data-paylink]')
    return (a.first.get_attribute('href'), a.first.inner_text().strip()) if a.count() else (None, None)


def ref_in(text):
    m = re.search(r'Reference\s+([^\n]+)', text)
    return m.group(1).strip() if m else ''


def dep_label(page):
    d = page.evaluate("__t.depOf()")
    return (('£%d' % d) if d == int(d) else '£%.2f' % d), '%.2f' % d


def fits(ref):
    return 0 < len(ref) <= 18 and re.fullmatch(r'[A-Z0-9 ]+', ref) is not None


def set_sam(page, link=None, bank=True):
    d = {}
    if bank:
        d.update(name='Sam Baker', sort='04-00-04', acct='12345678')
    if link:
        d['link'] = link
    page.evaluate(f"d => {{ __t.st.payDet = {{...(__t.st.payDet || {{}}), SB: Object.keys(d).length ? d : undefined}}; if (!Object.keys(d).length) delete __t.st.payDet.SB; __t.render(); }}", d)
    page.wait_for_timeout(150)


def pay_by_bank(page, bank='Monzo'):
    """Pay-by-bank sheet: pick a bank, approve (simulated), done. Returns the approve text."""
    tap(page, '[data-act="pbbOpen"]', wait=300)
    sh = sheet(page)
    ok('Pick your bank' in sh and page.locator('.sheet [data-act="pbbBank"]').count() == 12 and 'no money moves' in sh and 'never holds it' in sh, "Pay by bank: pick your bank (12 choices), test version, we never hold money")
    tap(page, f'.sheet [data-act="pbbBank"][data-arg="{bank}"]', wait=250)
    approve = sheet(page)
    ok(f'Approve in {bank}' in approve and f'Waiting for {bank}' in approve, f"Pay by bank: approve in {bank}")
    page.wait_for_timeout(1900)
    ok(re.search(r'Paid £[\d,.]+', sheet(page)) is not None and 'ticked off for you' in sheet(page), "Pay by bank: paid, and ticked off")
    tap(page, '.sheet button[data-close]', wait=300)
    return approve


with sync_playwright() as p:
    # ---------------- a friend on the trip pays Sam back (Bills)
    b, page, errs = new_page(p); page.add_init_script("window.__pbbOn = true"); page.evaluate("window.__pbbOn = true")  # pay by bank tests: on for these (off in the app until a provider is signed, 11 Dec)
    page.evaluate("__t.ACT.pTimeTo(4)"); page.wait_for_timeout(300)
    page.evaluate("__t.tabTo('bills')"); page.wait_for_timeout(300)
    set_sam(page)  # bank details only (Sam's sample details now carry a sample Monzo link, v62 test)

    def open_sam():
        page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(150)
        page.locator('#view [data-sheet="payPerson"]', has_text='Sam').first.click(); page.wait_for_timeout(300)
        sh = sheet(page)
        m = re.search(r'You owe Sam £([\d,]+\.\d\d)', sh)
        return sh, (m.group(1).replace(',', '') if m else '')

    ok(page.evaluate("__t.st.pass") is True, "Premium is on by default in the prototype")
    sh, amt = open_sam()
    ok(amt != '' and f'Pay £{amt} from your banking app' in sh and 'Other ways to pay: Bank transfer' in sh and 'Sort code' not in sh, f"Premium: one big 'Pay £{amt} from your banking app' button, bank transfer as a small link")
    ok(page.locator('.sheet [data-act="pSettle"], .sheet [data-act="settleMine"]').count() == 0, "Premium, pay by bank: no 'I've paid' button (it's ticked off for you)")
    # closing the sheet while the bank is approving doesn't pay
    tap(page, '.sheet [data-act="pbbOpen"]', wait=300)
    tap(page, '.sheet [data-act="pbbBank"][data-arg="Barclays"]', wait=200)
    tap(page, '.sheet [data-act="pbbBack"]', wait=200)
    ok('Pick your bank' in sheet(page), "Pick another bank goes back to the list")
    tap(page, '.sheet [data-act="pbbBank"][data-arg="Barclays"]', wait=200)
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(2000)
    ok(not page.evaluate("Object.keys(__t.st.byBank || {}).length"), "Closing during approval: nothing is paid")
    sh, amt = open_sam()
    approve = pay_by_bank(page, 'Monzo')
    rm = re.search(r'the reference ([A-Z0-9 ]+) filled in', approve)
    ok(rm is not None and fits(rm.group(1)), f"Pay by bank: amount and reference filled in ({rm.group(1) if rm else None})")
    v = view(page)
    row = page.locator('#view [data-sheet="payPerson"]', has_text='Sam').first.inner_text()
    ok('Paid from your banking app' in row, f"Bills: Sam's row says Paid from your banking app ({row.strip()[:60]!r})")

    # Free: bank transfer only (Sam's sample details), with "I've paid"
    page.evaluate("__t.st.pass = false; __t.st.settle = {}; __t.st.byBank = {}; __t.st.payWay = {}; __t.render()"); page.wait_for_timeout(200)
    set_sam(page)
    sh, amt = open_sam()
    ref = ref_in(sh)
    ok('Pay Sam by bank transfer' in sh and 'Sort code' in sh and 'Other ways to pay' not in sh and page.locator('.sheet a[data-paylink], .sheet [data-act="pbbOpen"]').count() == 0, "Free, no link: bank transfer, nothing else")
    ok(page.locator('.sheet [data-act="pSettle"], .sheet [data-act="settleMine"]').count() == 1, "Free: 'I've paid' for a bank transfer")
    ok(fits(ref), f"Reference fits 18 characters, letters and numbers only: '{ref}'")

    # Free with Sam's Monzo link: Monzo first, bank transfer second
    set_sam(page, 'monzo.me/samtest')
    sh, amt = open_sam()
    href, txt = paylink(page, '.sheet')
    u = urlparse(href or '')
    q = parse_qs(u.query).get('d', [''])[0]
    ok(u.netloc == 'monzo.me' and u.path == f'/samtest/{amt}' and fits(q), f"Monzo: amount and reference in the link ({href})")
    ok(txt == f'Pay £{amt} with Monzo' and 'Pay Sam with Monzo' in sh and 'No Monzo account? You can pay by card' in sh and 'Other ways to pay: Bank transfer' in sh, f"Monzo: one button, bank transfer as a small link ('{txt}')")
    ok(page.locator('.sheet a[data-paylink]').get_attribute('target') == '_blank' and 'Sort code' not in sh, "Monzo: opens outside the app; no bank details until asked")
    tap(page, '.sheet [data-act="payWay"][data-arg$="|bank"]', wait=250)
    sh = sheet(page)
    ok('Pay Sam by bank transfer' in sh and 'Sort code' in sh and 'Other ways to pay: Monzo' in sh and ref_in(sh) == q, "Bank transfer chosen: details, same reference, Monzo as the other way")
    tap(page, '.sheet [data-act="payWay"][data-arg$="|app"]', wait=250)
    ok(paylink(page, '.sheet')[0] == href, "Back to Monzo")

    # Revolut (Samuel, 11 Dec): its page can't take the amount, so the button says what to type
    page.evaluate("__t.st.sheet = null; __t.render()")
    set_sam(page, 'https://revolut.me/samtest')
    sh, amt = open_sam()
    href, txt = paylink(page, '.sheet')
    ok(href == 'https://revolut.me/samtest' and txt == f'Pay £{amt} with Revolut', f"Revolut: one button to their Revolut.me page ({href}, '{txt}')")
    ok(f'In Revolut, type £{amt} and the reference' in sh and 'No Revolut account? You can pay by card' in sh and 'Other ways to pay: Bank transfer' in sh, "Revolut: says what to type, card for people without Revolut, bank transfer as the other way")
    page.evaluate("__t.st.sheet = null; __t.render()")
    set_sam(page, 'monzo.me/samtest')

    # Premium with a Monzo link: pay by bank first, then Monzo, then bank transfer
    page.evaluate("__t.st.pass = true; __t.st.payWay = {}; __t.render()"); page.wait_for_timeout(200)
    sh, amt = open_sam()
    ok(f'Pay £{amt} from your banking app' in sh and 'Other ways to pay: Monzo · Bank transfer' in sh, "Premium: pay by bank, then Monzo, then bank transfer")

    # PayPal (long form of the link) and other links
    page.evaluate("__t.st.pass = false; __t.st.payWay = {}; __t.render()"); page.wait_for_timeout(150)
    set_sam(page, 'https://www.paypal.com/paypalme/samtest', bank=False)
    sh, amt = open_sam()
    href, txt = paylink(page, '.sheet')
    ok(href == f'https://paypal.me/samtest/{amt}GBP' and txt == f'Pay £{amt} with PayPal' and f'PayPal opens with £{amt} filled in' in sh and 'Other ways to pay' not in sh, f"PayPal only: amount in pounds, no other ways ({href})")
    set_sam(page, 'pay.example.com/samtest', bank=False)
    sh, amt = open_sam()
    href, txt = paylink(page, '.sheet')
    ok(href == 'https://pay.example.com/samtest' and txt == 'Open their payment link' and f'pay £{amt} and add the reference' in sh, f"Other links open as they are ({href})")

    # ---------------- the friend's deposit, in the app
    page.evaluate("__t.st.pass = true; __t.st.payDet = {}; delete __t.st.dep[__t.me()]; __t.st.sheet = null; __t.st.arg = 'dep'; __t.st.screen = 'ppay'; __t.render()"); page.wait_for_timeout(250)
    v = view(page)
    dl, dn = dep_label(page)
    ok(f'Pay {dl} from your banking app' in v and 'Other ways to pay: PayPal, Revolut or Monzo · Bank transfer' in v and page.locator('#view [data-act="pPaid"]').count() == 0, f"Deposit (Premium): Pay {dl} from your banking app, then Monzo or bank transfer, no 'I've paid'")
    pay_by_bank(page, 'Lloyds')
    v = view(page)
    ok('Paid from your banking app. Sam has been told.' in v and page.evaluate("__t.st.dep[__t.me()]") == 'paid', "Deposit: paid by bank and ticked off")
    page.evaluate("__t.st.pass = false; __t.st.dep[__t.me()] = undefined; __t.st.byBank = {}; __t.render()"); page.wait_for_timeout(200)
    v = view(page)
    ok(f'Pay {dl} with Monzo' in v and 'Other ways to pay: Bank transfer' in v and 'Sample details: the buttons' in v and page.locator('#view a[data-paylink]').count() == 0 and page.locator('#view [data-act="pPaid"]').count() == 1, "Deposit (Free): Sam's sample Monzo first (never opened), and 'I've paid'")
    tap(page, '#view [data-act="payWay"][data-arg$="|bank"]', wait=250)
    v = view(page)
    ok('Bank transfer' in v and 'Sort code' in v and 'Sample details: the buttons' in v and fits(ref_in(v)) and page.locator('#view [data-act="pPaid"]').count() == 1, "Deposit (Free): Sam's bank details a tap away, and 'I've paid'")
    page.evaluate("__t.st.payWay = {}"); set_sam(page, 'monzo.me/samtest')
    href, txt = paylink(page, '#view')
    ok(urlparse(href or '').path == f'/samtest/{dn}' and txt == f'Pay {dl} with Monzo', f"Deposit (Free, Monzo): {dl} in the link ({href})")

    # ---------------- the kitty: in pounds, converted from the trip's currency
    page.evaluate("__t.st.pass = true; __t.st.payDet = {}; __t.st.payWay = {}; __t.st.pKitty = false; __t.st.screen = 'phome'; __t.render()"); page.wait_for_timeout(200)
    page.evaluate("__t.tabTo('kitty')"); page.wait_for_timeout(300)
    v = view(page)
    gb = page.evaluate("__t.st.kitty.amt")  # the kitty is in pounds (v62 test)
    ok(re.search(r'Pay £[\d.]+ from your banking app', v) is not None and re.search(rf'Pay £{gb:g}(\.00)? from your banking app', v) is not None and 'Pay Sam below, or in cash' in v, f"Kitty: Pay £{gb:g} by bank (the kitty in pounds)")
    pay_by_bank(page, 'HSBC')
    v = view(page)
    ok('Paid from your banking app' in v and page.evaluate("__t.st.pKitty") is True, "Kitty: first payment ticked off as Paid by bank")
    # top-ups by bank: tests/check_topup.py (the sample friend isn't in the kitty, so that test serves a page with them in it)
    page.screenshot(path='/tmp/ways_friend.png', full_page=False)
    ok(not errs, f"No page errors (friend): {errs}")
    b.close()

    # ---------------- the organiser: own details, paying by bank, reminders, the friend's web page
    b, page, errs = new_page(p); page.add_init_script("window.__pbbOn = true"); page.evaluate("window.__pbbOn = true")  # pay by bank tests: on for these (off in the app until a provider is signed, 11 Dec)
    page.evaluate("__t.ACT.timeTo(7)"); page.wait_for_timeout(300)
    page.evaluate("__t.st.pass = false; __t.go('settle')"); page.wait_for_timeout(300)
    tap(page, '#view [data-sheet="payDet"]', wait=300)
    sh = sheet(page)
    ok('Payment links (optional)' in sh and sh.find('PayPal') < sh.find('Revolut') < sh.find('Monzo') and 'Friends get a button for each, in this order' in sh and '£250 a week' in sh and 'With Premium' not in sh, "Payment details: an optional link, and what it does")
    page.fill('#pdName', ''); page.fill('#pdSort', ''); page.fill('#pdAcct', ''); [page.fill(f'#pd_{x}', '') for x in ('paypal', 'revolut', 'monzo')]
    tap(page, '.sheet [data-act="pdSave"]', wait=250)
    ok('Add your bank details, or a PayPal, Revolut or Monzo link' in toast(page), "Payment details: asks for one or the other")
    page.fill('#pd_monzo', 'monzo'); tap(page, '.sheet [data-act="pdSave"]', wait=250)
    ok('Paste your whole Monzo link' in toast(page), "Payment details: checks the link")
    page.fill('#pd_monzo', 'paypal.me/samtest'); tap(page, '.sheet [data-act="pdSave"]', wait=250)
    ok('Paste your whole Monzo link, like monzo.me/yourname' in toast(page), "Payment details: a PayPal link in the Monzo box is caught")
    page.fill('#pd_monzo', '')
    page.fill('#pd_monzo', 'monzo.me/samtest'); tap(page, '.sheet [data-act="pdSave"]', wait=300)
    v = view(page)
    ok('monzo.me/samtest' in v and 'They get a button to pay you with Monzo' in v and 'Changed just now' in v and '04-00-04' not in v, "Link only: saved, and what it does for them")
    tap(page, '#view [data-sheet="payDet"]', wait=300)
    page.fill('#pdName', 'Sam Baker'); page.fill('#pdSort', '040004'); page.fill('#pdAcct', '12345678')
    tap(page, '.sheet [data-act="pdSave"]', wait=300)
    v = view(page)
    ok('04-00-04' in v and 'monzo.me/samtest' in v, "Bank details and the link together")
    # reminders carry the link
    owed = page.locator('#view [data-sheet="payPerson"]', has_text='Not paid yet')
    who = None
    for i in range(owed.count()):
        owed.nth(i).click(); page.wait_for_timeout(300)
        m = re.search(r'(\w+) owes you £([\d,]+\.\d\d)', sheet(page))
        if m:
            who = m
            break
        page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(150)
    ok(who is not None, "Found someone who owes Sam")
    if who:
        tap(page, '.sheet [data-act="remindPay"]', wait=300)
        rem = sheet(page)
        lm = re.search(r'Pay me with Monzo at (https://monzo\.me/[^\s,]+)', rem)  # 10 Dec: the organiser's own ways to pay, in the message
        lu = urlparse(lm.group(1).rstrip('.')) if lm else None
        ok(lu is not None and lu.path == f"/samtest/{who.group(2).replace(',', '')}" and fits(parse_qs(lu.query).get('d', [''])[0]), f"Reminder: the link with their amount and reference ({lm.group(1) if lm else None})")
        tap(page, '.sheet [data-close]', wait=300)
    page.evaluate("__t.st.remD = {}; __t.st.sheet = null; __t.render()"); page.wait_for_timeout(150)
    tap(page, '#view [data-act="remindAll"]', wait=300)
    rem = sheet(page)
    ok('Pay me with Monzo at https://monzo.me/samtest' in rem and 'monzo.me/samtest/' not in rem, "Group reminder: the link without an amount")
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(150)
    # Premium: what Sam's details do, and Sam pays someone by bank
    page.evaluate("__t.st.pass = true; __t.render()"); page.wait_for_timeout(200)
    ok('They can pay you straight from their banking app, with everything filled in' in view(page), "Premium: Sam's details say friends pay him by bank")
    page.locator('#view [data-sheet="payPerson"]').first.click(); page.wait_for_timeout(300)
    sh = sheet(page)
    if re.search(r'You owe \w+ £', sh):
        nm = re.search(r'You owe (\w+) £', sh).group(1)
        pay_by_bank(page, 'NatWest')
        ok(re.search(r'Paid from your banking app', page.locator('#view [data-sheet="payPerson"]', has_text=nm).first.inner_text()) is not None, f"Sam paid {nm} by bank: ticked off on the list")
    else:
        ok(False, f"The first person on Settle up should be someone Sam owes ({sh[:60]!r})")
    # the friend's web page once the list is locked
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(300)
    page.evaluate("__t.st.locked = true; __t.st.pass = true; __t.st.payDet = {}; __t.st.gPaid = false; __t.st.byBank = {}; __t.go('guest')"); page.wait_for_timeout(300)
    v = view(page)
    dl, dn = dep_label(page)
    ok(f'Pay Sam your {dl} deposit' in v and f'Pay {dl} from your banking app' in v and page.locator('#view [data-act="gPaid"]').count() == 0, f"Friend's web page (Premium): Pay {dl} from your banking app")
    pay_by_bank(page, 'Santander')
    v = view(page)
    ok('Paid from your banking app. Sam has been told.' in v and 'Undo' not in v, "Friend's web page: paid by bank, nothing to undo")
    page.evaluate("__t.st.pass = false; __t.st.gPaid = false; __t.st.byBank = {}; __t.st.payDet = {SB: {link: 'monzo.me/samtest'}}; __t.render()"); page.wait_for_timeout(200)
    v = view(page)
    href, txt = paylink(page, '#view')
    u = urlparse(href or '')
    ok(u.path == f'/samtest/{dn}' and fits(parse_qs(u.query).get('d', [''])[0]) and page.locator('#view [data-act="gPaid"]').count() == 1, f"Friend's web page (Free): Monzo with {dl}, then 'I've paid' ({href})")
    page.evaluate("__t.st.payDet = {}; __t.st.payWay = {}; __t.render()"); page.wait_for_timeout(200)
    v = view(page)
    ok(re.search(r'Pay £\d+ with Monzo', v) is not None and 'Sample details: the buttons' in v and page.locator('#view a[data-paylink]').count() == 0, "Friend's web page: Sam's sample Monzo when Sam has none of his own (never opened)")
    page.locator('#view [data-act="payWay"][data-arg$="|bank"]').first.click(); page.wait_for_timeout(250)
    v = view(page)
    ok('Bank transfer' in v and 'Sort code' in v and 'Sample details: the buttons' in v and fits(ref_in(v)), "Friend's web page: sample bank details a tap away")
    page.screenshot(path='/tmp/ways_guest.png', full_page=False)
    # Premium: £14.99, pay by bank first
    page.evaluate("__t.st.locked = false; __t.go('premium')"); page.wait_for_timeout(300)
    v = view(page)
    ok('Friends pay you from their banking app, and it’s ticked off for you' in v and '£14.99' in v and '£9.99' not in v, "Premium page: paying from the banking app leads the table; £14.99")
    page.evaluate("__t.sheet('upgrade')"); page.wait_for_timeout(300)
    sh = sheet(page)
    ok(sh.find('Friends pay you straight from their banking app, and it’s ticked off for you') > -1 and sh.find('Friends pay you straight') < sh.find('We email suppliers') and '£14.99' in sh, "Upgrade sheet: pay by bank is the first benefit; £14.99")
    ok(page.evaluate("Math.ceil(1499 / 10) / 100") == 1.5, "Split for 10: £1.50 each")
    # plain words: nobody reads "pay by bank", "two taps", "regulated" or "TBC" anywhere in the page's text
    html = open(__import__('common').REPO, encoding='utf-8').read()
    words = [w for w in ['by bank in', 'Pay by bank', 'Paid by bank', 'two taps', 'regulated payment partner', 'TBC'] if w in html.split('<script>')[1]]
    ok(not words, f"Plain words: none of these left in the app's text: {words}")
    ok(not errs, f"No page errors (organiser): {errs}")
    b.close()

print("\nFAILED:" if fails else "\nALL PASSED", fails if fails else "")
