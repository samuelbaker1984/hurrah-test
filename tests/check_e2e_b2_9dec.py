"""v62 end-to-end test, batch 2 (Samuel, 9 Dec): the friend's side and payments.
6 the cost first on the friend's invite, above the fold; 7 no budget question; what they pay Sam and when; flights said
plainly, never in the deposit; 25 "Answer each weekend to carry on" with unanswered weekends highlighted; 27 the thank-you
screen keeps "See your trip" only; 28 "Nothing to do yet" and one headcount; 29 the deposit's amount and pay button first,
the breakdown under them; 30 ways to pay in order, with Sam's sample Monzo link (never opened); 17 "Says they've paid –
check your bank" until confirmed; 20 "Deposit paid · N" until the balance is asked for."""
import re

import common
from common import new_page, sync_playwright, tap

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


CHK = 'Says they’ve paid – check your bank'

with sync_playwright() as p:
    # the friend's invite
    b, page, errs = new_page(p); page.add_init_script("window.__pbbOn = true"); page.evaluate("window.__pbbOn = true")  # pay by bank tests: on for these (off in the app until a provider is signed, 11 Dec)
    page.goto(common.BASE + '?invite'); page.wait_for_timeout(600)
    # 10 Dec: flights are live prices now, so the sample has none until the organiser adds one (as if they had: £120)
    page.evaluate("__t.st.flights = 120; __t.st.flLater = false; __t.st.noFl = false; __t.render()"); page.wait_for_timeout(200)
    v = page.inner_text('#view')
    m = re.search(r'About £(\d+) each, all in', v)
    ok(m is not None, f"Invite: the cost all in, first ({v[:200]!r})")
    page.click('#view [data-sheet="gCost"]'); page.wait_for_timeout(300); v = v + '\n' + page.inner_text('.sheet')  # 27 Dec: the price once on the poster, How it's made up opens the rest
    page.evaluate("__t.st.sheet = null; __t.render()")
    ok(re.search(r'Plus about £\d+ for flights, which you book\.', v) is not None, "Flights: everyone books their own, and the flight cost is an estimate (9 Dec, 22:19: one line, quicker to read)")
    ok(re.search(r'You pay Sam: about £\d+ as a deposit once the guest list is locked, then about £\d+ four weeks before the trip\.', v) is not None, "What you pay Sam, and when (the weekend only, not flights)")
    ok('\nTravel\n' not in v and '\nCost\n' not in v, "No separate Travel or Cost rows")
    pos = page.evaluate("""(() => { const c = [...document.querySelectorAll('#view .card')].find(e => /When/i.test(e.innerText) && /Where/i.test(e.innerText)); const s = document.querySelector('#gname').closest('div[style*="sticky"]');
      return [c.getBoundingClientRect().bottom, s.getBoundingClientRect().top]; })()""")
    ok(pos[0] < pos[1], f"The dates (When and Where) sit above the Are you in? panel without scrolling (night run 26 Dec, L8) ({pos})")
    page.fill('#gname', 'Alex'); page.wait_for_timeout(100)
    tap(page, '[data-act="gJoin"]', wait=300)
    v = page.inner_text('#view')
    ok('comfortable' not in v and 'Budget check' not in v, "No budget question")
    n = page.locator('[data-act="gAns"]').count() // 3
    amber = page.evaluate("[...document.querySelectorAll('#view .card')].filter(c => c.querySelector('[data-act=\"gAns\"]')).map(c => c.getAttribute('style') || '').filter(s => s.includes('--amber')).length")
    ok(amber == n and n > 0, f"Unanswered weekends highlighted ({amber} of {n})")
    ok('Answer each weekend to carry on' in v and page.is_disabled('[data-act="gNext"]'), "Next is greyed out, with the reason next to it")
    for i in range(n):
        page.locator('[data-act="gAns"]').nth(i * 3).click(); page.wait_for_timeout(120)
    amber = page.evaluate("[...document.querySelectorAll('#view .card')].filter(c => c.getAttribute('style') && c.getAttribute('style').includes('--amber')).length")
    ok(amber == 0 and 'to carry on' not in page.inner_text('#view') and page.is_enabled('[data-act="gNext"]'), "Once all are answered: no highlight, no hint, Next works")
    tap(page, '[data-act="gNext"]', wait=300)
    ok(page.evaluate("document.getElementById('view').scrollTop") == 0, "Step 3 opens at the top")
    page.fill('#gcontact', 'alex@example.com'); page.wait_for_timeout(150)
    tap(page, '#gSend', wait=400)
    btns = page.evaluate("[...document.querySelectorAll('#view button.btn')].map(b => b.innerText.trim())")
    ok(btns == ['See your trip'], f"Thank-you screen: See your trip only ({btns})")
    tap(page, '[data-act="pOpen"]', wait=400)
    v = page.inner_text('#view')
    ok('Nothing to do yet' in v and 'What you need to do' not in v, "Friend's Home before dates: Nothing to do yet")
    nums = re.findall(r'(\d+) of the (\d+) invited have answered', v)  # 26 Dec (personas 10): the friend counts the invited, like the organiser
    ok(nums and all(t == str(page.evaluate('__t.INV()')) for _, t in nums) and len(set(nums)) == 1, f"One headcount everywhere ({nums})")
    tap(page, '[data-sheet="pgoing"]', wait=300)
    ok('Sam (organising)' in page.inner_text('.sheet'), "Who's answered includes Sam, to match the count")
    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

    # the friend's deposit
    b, page, errs = new_page(p); page.add_init_script("window.__pbbOn = true"); page.evaluate("window.__pbbOn = true")  # pay by bank tests: on for these (off in the app until a provider is signed, 11 Dec)
    page.evaluate("__t.ACT.pTimeTo(2)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.pass = false; __t.go('ppay')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    i_pay, i_how = v.find('Pay £'), v.lower().find('how your deposit is worked out')
    ok(0 < i_pay < i_how, f"Pay your deposit: the pay button before the breakdown ({i_pay}, {i_how})")
    ok(re.search(r'Pay £\d+ with Monzo', v) is not None and 'Pay by bank transfer' in v, "Without Premium: Sam's Monzo first, then bank transfer")
    ok(page.locator('#view a[href*="monzo.me"]').count() == 0, "Sample details never open a real Monzo page")
    tap(page, '#view button.btn.sm', wait=300)
    ok('Sample details' in page.inner_text('.toast'), "...it says it's a sample instead")
    if page.evaluate("__t.st.flights || 0") or 'Flights aren’t in it' in v:
        ok('Flights aren’t in it: everyone books their own.' in v, "The deposit says flights aren't in it")
    page.evaluate("__t.st.pass = true; __t.render()"); page.wait_for_timeout(250)
    v = page.inner_text('#view')
    ok(re.search(r'Pay £\d+ from your banking app', v) is not None and re.search(r'Other ways to pay: PayPal, Monzo or Revolut · Bank transfer', v) is not None, "With Premium: banking app, then Monzo, then bank transfer")
    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

    # the organiser's side
    b, page, errs = new_page(p); page.add_init_script("window.__pbbOn = true"); page.evaluate("window.__pbbOn = true")  # pay by bank tests: on for these (off in the app until a provider is signed, 11 Dec)
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(400)
    who = page.evaluate("(() => { const ids = __t.st.dep ? Object.keys(__t.st.dep).filter(i => i !== 'SB' && __t.st.dep[i] !== 'paid') : []; return ids[0] || null; })()")
    if not who:
        who = page.evaluate("(() => { const i = Object.keys(__t.st.dep).find(i => i !== 'SB'); __t.st.dep[i] = 'due'; return i; })()")
    name = page.evaluate(f"__t.PN('{who}')")
    page.evaluate(f"__t.st.dep['{who}'] = 'said'; __t.st.balReq = false; __t.go('todo')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok(f'Confirm {name}’s deposit' in v, "To do: confirm their deposit")
    still = re.search(r'Deposits still to come\n(.*)', v)
    ok(not still or name not in still.group(1), f"...and they're not also in Deposits still to come ({still.group(1) if still else ''})")
    page.evaluate("__t.tabTo('group')"); page.wait_for_timeout(300)
    page.evaluate("__t.st.drill = {}; __t.render()"); page.wait_for_timeout(200)
    v = page.inner_text('#view')
    ok(CHK in v, "Group tab: Says they’ve paid – check your bank")
    ok(re.search(r'Deposit paid · \d+', v, re.I) is not None and 'all paid up' not in v.lower(), "Before the balance is asked for: Deposit paid · N")
    page.evaluate("__t.st.balReq = true; __t.render()"); page.wait_for_timeout(200)
    ok(re.search(r'All paid up · \d+', page.inner_text('#view'), re.I) is not None, "Once it's asked for: All paid up · N")
    page.evaluate(f"__t.sheet('person', '{who}')"); page.wait_for_timeout(250)
    ok(CHK in page.inner_text('.sheet'), "Person sheet: Says they’ve paid – check your bank")
    t = page.inner_text('body')
    ok(not re.search(r"\bundefined\b|\bNaN\b|\[object", t), "No broken text")
    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

print(f"\n{len(fails)} failed" if fails else "\nALL PASS")
