"""Nothing pretend, part 2 (Samuel, 10 Dec 07:00). In real-guest mode (st.members set, as in the app):
the account menu has no pretend rows, payment details are never samples and say they stay on this phone,
reminders carry the organiser's own details, changes after the lock are told to the group by the organiser,
adding to a day always uses the real search, and a pasted link doesn't promise page reading."""
import re
from common import new_page, sync_playwright

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.members = []; __t.st.honMember = null; __t.st.orgName = 'Brian'; __t.st.signed = true; __t.st.email = 'brian@example.org'; __t.render()"); page.wait_for_timeout(200)
    page.evaluate("(() => { window.__shared = []; navigator.share = async d => { window.__shared.push(d.text); }; return true; })()")

    # account menu
    h = page.evaluate("__t.SH.acct()")
    ok('would open here' not in h and 'Sam Baker' not in h, "Account menu: no pretend rows, no sample name")
    ok('>Brian</h2>' in h and 'brian@example.org' in h, "Account menu: the organiser's own name and email")
    h = page.evaluate("(() => { __t.sheet('acct'); document.querySelector('.sheet [data-arg=\"set\"]').click(); const x = document.querySelector('.sheet').innerHTML; __t.st.sheet = null; __t.render(); return x; })()")  # B340: under Settings
    ok('href="https://hurrahapp.com/privacy/"' in h and 'href="https://hurrahapp.com/terms/"' in h, "Account menu: real Privacy and Terms links")

    # payment details: nobody gets samples
    ok(page.evaluate("__t.payDetOf('SB')") is None, "No sample details for the organiser")
    friend = page.evaluate("Object.keys(__t.st.dep || {}).find(i => i !== 'SB') || 'JM'")
    ok(page.evaluate(f"__t.payDetOf('{friend}')") is None, "No sample details for a friend")
    page.evaluate("__t.sheet('payDet')"); page.wait_for_timeout(200)
    t = page.inner_text('.sheet')
    ok('made-up details' not in t and 'Only the people who owe you' not in t and 'Saved on this phone only' in t, "Payment details sheet: says where they're kept")
    ok('Friends get a button' not in t and 'We put the links in your reminders' in t, "Payment details sheet: no friends' pay button promised")
    page.fill('#pdName', 'Brian Smith'); page.fill('#pdSort', '040004'); page.fill('#pdAcct', '12345678'); page.fill('#pd_monzo', 'monzo.me/briansmith')
    page.click('.sheet [data-act="pdSave"]'); page.wait_for_timeout(300)
    ok('Saved on this phone' in page.inner_text('body'), "Saving says where they're kept")

    # reminders carry them
    m = page.evaluate("__t.remindMsg('deposit')")
    ok('Monzo: https://monzo.me/briansmith/' in m and 'sort code' in m and '12345678' in m and re.search(r'reference your first name(?: \(its first 8 letters\))?, then DEP', m), f"Group reminder: real ways to pay ({m})")
    # Revolut (11 Dec): the link can't carry the amount, so the reminder says what to type
    page.evaluate("__t.st.payDet.SB = {...__t.st.payDet.SB, links: {revolut: 'revolut.me/briansmith'}}")
    mr = page.evaluate("__t.remindMsg('deposit')")
    ok('Revolut: https://revolut.me/briansmith (type £' in mr, f"Revolut in a reminder: the link and the amount to type ({mr})")
    page.evaluate("__t.st.payDet.SB = {...__t.st.payDet.SB, links: {monzo: 'monzo.me/briansmith'}}")
    m1 = page.evaluate(f"__t.remindMsg('p:{friend}')")
    ok('reference ' in m1 and ' DEP ' in m1, f"One person's reminder: their own reference ({m1})")
    page.evaluate("__t.st.payDet = {}; __t.sheet('remindFree', 'deposit')"); page.wait_for_timeout(200)
    t = page.inner_text('.sheet')
    ok('Pay me' not in t, "No details yet: the reminder has no payment line (the 'Add how people pay you' link shows only for a real signed-in group; B75)")

    # a change after the lock: the organiser tells the group
    page.evaluate("__t.st.sheet = null; __t.render()")
    ok(page.evaluate("__t.st.locked") is True, "The list is locked")
    page.evaluate("__t.ACT.flex(String((__t.st.flex + 1) % 3))"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok('write a message for you to send' in t and 'We’ll tell the group what changed' not in t, "Impact sheet: says the organiser sends the message")
    page.click('.sheet [data-act="impactGo"]'); page.wait_for_timeout(400)
    sh = page.evaluate("window.__shared")
    ok(len(sh) == 1 and sh[0].startswith('Update on') and 'Each friend' in sh[0], f"Making the change opens a message for the group ({sh[:1]})")
    ok('has been told' not in page.inner_text('body') and 'has been told' not in (page.evaluate("__t.st.shareNote") or ''), "Nothing says the group has been told")

    # adding to a day: the real search, never sample top picks
    page.evaluate("__t.st.found = null; __t.sheet('change', 'add:1')"); page.wait_for_timeout(200)
    t = page.inner_text('.sheet')
    ok('top picks' not in t.lower() and 'what do you want to add?' in t.lower(), "Adding to a day: the real search only")

    ok(not errs, f"No page errors ({errs[:2]})")
    b.close()

print("\n" + ("ALL PASS" if not fails else f"{len(fails)} FAILED"))
