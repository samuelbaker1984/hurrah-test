"""Money tab v4 (Samuel, 22 Dec 22:08: "build now"; mock-ups L7tQN8ChnvzooJqtSzBqc8): the friend's due card, the back-from-paying
question with the date paid (B279, B280), the bank transfer reference (B281), bank colours with no logos (B282), running sums that
add up on every sheet (B283), no budget comparison before flights (B284), the organiser paying alone (B285), the friend's payments
labelled (B286), kitty money left over spent together (B287), and the organiser's new Money tab."""
import re, sys
from common import *
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
from playwright.sync_api import sync_playwright

def sums_ok(page, where):
    """every running-sum card adds up: the rows before the total, with their signs, equal the total"""
    cards = page.evaluate("""(() => [...document.querySelectorAll('.sheet .rsc')].map(c => [...c.querySelectorAll('.rsr')].map(r => [r.classList.contains('tot'), r.querySelector('.v').innerText, r.firstElementChild.innerText])))()""")
    n = 0
    for rows in cards:
        tot = [v for t, v, l in rows if t]
        if not tot or len(rows) < 2: continue
        val = lambda v: (-1 if v.strip().startswith('−') else 1) * float(re.sub(r'[^\d.]', '', v.split('£')[-1].replace(',', '')))
        if any('×' in l for t, v, l in rows): continue
        parts = [val(v) for t, v, l in rows if not t]
        got = round(sum(parts), 2); want = round(val(tot[0]), 2)
        ok(abs(got - want) < 0.011, f"{where}: a card adds up ({got} = {want})")
        n += 1
    return n

with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    # friend, deposit due
    E("__t.ACT.pTimeTo(3)"); page.wait_for_timeout(500)
    E("(() => { __t.st.dep[__t.me()] = undefined; __t.st.bal[__t.me()] = undefined; __t.st.balReq = false; __t.tabTo('money'); })()"); page.wait_for_timeout(400)
    k = E("__t.pDueK()")
    v = page.inner_text('#view')
    if k:
        ok('Deposit' in v and 'To pay now' in v, "friend: the deposit card says To pay now")
        btns = page.locator('#view .paybtn')
        ok(btns.count() >= 2, "friend: Pay with Monzo and Pay with Revolut, side by side")
        cols = [btns.nth(i).evaluate("e => getComputedStyle(e).backgroundColor") for i in range(btns.count())]
        ok('rgb(20, 35, 60)' in cols and 'rgb(0, 0, 0)' in cols, "B282: Monzo navy and Revolut black")
        ok(page.locator('#view .paybtn img, #view .paybtn svg').count() == 0, "B282: no logos")
        ok(page.locator('#view .tickrow .tickbox').count() == 1 and page.locator('#view .tickrow.btn, #view .tickrow.paybtn').count() == 0, "6c: I've paid is a tick box, not a button")
        # B279/B280 the tick opens the question; Yes needs a day
        page.click('#view .tickrow'); page.wait_for_timeout(300)
        sh = page.inner_text('.sheet')
        ok('When did you pay?' in sh and page.locator('.sheet [data-act="paidYes"][disabled]').count() == 1, "B280: the date is asked, and Yes waits for it")
        page.click('.sheet [data-act="paidDay"][data-arg="yday"]'); page.wait_for_timeout(200)
        page.click('.sheet [data-act="paidYes"]'); page.wait_for_timeout(300)
        v = page.inner_text('#view')
        ok('You’ve told Sam you’ve paid' in v and 'Undo' in v, "friend: waiting for Sam, with Undo")
        on = E("__t.st.paidOn[__t.me() + ':dep']")
        ok(bool(on) and on in v, f"B280: the day paid is kept and shown ({on})")
        # back from Monzo: the question opens by itself
        E("(() => { __t.st.dep[__t.me()] = undefined; __t.render(); })()"); page.wait_for_timeout(300)
        page.click('#view .paybtn >> nth=0'); page.wait_for_timeout(2300)
        ok(E("__t.st.sheet") == 'paidQ', "B279: back from paying, the app asks straight away")
        page.click('.sheet [data-act="paidNo"]'); page.wait_for_timeout(300)
        ok(E("__t.st.dep[__t.me()]") != 'said', "B279: Not yet leaves it as to pay")
        # B281 bank transfer
        page.click('#view [data-sheet="bankPay"]'); page.wait_for_timeout(300)
        sh = page.inner_text('.sheet')
        ref = E("__t.st.guest ? __t.st.guest.name : 'GUEST'")
        ok('Reference' in sh and page.locator('.sheet [data-act="copyTxt"]').count() >= 4, "B281: bank details with a reference, each with Copy")
        E("(() => { __t.st.sheet = null; __t.render(); })()")
        # the share summary
        v = page.inner_text('#view')
        ok('YOUR SHARE' in v.upper() and re.search(r'How £[\d,.]+ is made up', v) is not None, "friend: Your share with How it's made up")
    else:
        ok(False, "friend: no deposit due at this stage")
    # running sums add up
    for stg, shs in ((1, ['share']), (3, ['lockHow']), (5, ['moneyHow', 'depOrg', 'balWhy', 'stayHow']), (7, ['owedHow'])):
        E(f"__t.ACT.timeTo({stg})"); page.wait_for_timeout(500)
        for s in shs:
            E(f"(() => {{ __t.st.sheet = null; __t.sheet('{s}'); }})()"); page.wait_for_timeout(300)
            ok(sums_ok(page, f"{s} at stage {stg}") >= 1, f"{s}: has running sums")
            if s in ('share', 'moneyHow'):
                ok(page.locator('.sheet .rsr .v').filter(has_text=re.compile(r'^\+ ')).count() >= 1, f"{s}: signs sit next to the amounts")
            E("(() => { __t.st.sheet = null; __t.render(); })()")
    # the whole group = each × paying
    E("__t.ACT.timeTo(5)"); page.wait_for_timeout(400)
    E("(() => { __t.st.sheet = null; __t.sheet('moneyHow'); })()"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    m = re.search(r'£([\d,.]+) × (\d+) paying\s*£([\d,.]+)', t)
    ok(m and abs(float(m.group(1).replace(',', '')) * int(m.group(2)) - float(m.group(3).replace(',', ''))) < 0.011, "the whole group = each × paying")
    E("(() => { __t.st.sheet = null; __t.render(); })()")
    # kitty, one person
    E("__t.ACT.timeTo(6)"); page.wait_for_timeout(400)
    E("(() => { __t.st.sheet = null; __t.sheet('kperson', 'JW'); })()"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok('Paid into the kitty, whole trip' in t and 'Put in' not in t, "kitty: 'Paid into the kitty, whole trip', never just 'Put in'")
    sums_ok(page, 'kitty, Jack')
    E("(() => { __t.st.sheet = null; __t.render(); })()")
    # B287 spend it together: no kitty money in Settle up
    E("__t.ACT.timeTo(7)"); page.wait_for_timeout(400)
    before = E("__t.PAYS().filter(p => p.how.some(([t]) => /^Kitty/.test(t))).length")
    E("(() => { __t.st.kittyEnd = 'spend'; __t.render(); })()")
    after = E("__t.PAYS().filter(p => p.how.some(([t]) => /^Kitty/.test(t))).length")
    ok(before > 0 and after == 0, f"B287: spend it together takes kitty money out of Settle up ({before} → {after})")
    E("(() => { __t.st.kittyEnd = null; __t.render(); })()")
    # B286 the friend's payments say who they go to
    E("__t.ACT.pTimeTo(5)"); page.wait_for_timeout(500); E("__t.go('pcost')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('to you' not in v.lower().replace('paid to sam', '') and re.search(r'(Bills|Kitty money|Bills and kitty): to Sam', v) is not None, "B286: the friend's payments say 'to Sam', never 'to you'")
    # organiser's Money: check your bank, It's in, Not yet
    E("__t.ACT.timeTo(5)"); page.wait_for_timeout(400); E("__t.go('money')"); page.wait_for_timeout(400)
    v = page.inner_text('#view')
    said = E("__t.sayingPaid()")
    if said:
        one = len(said) == 1  # 26 Dec (D11): two or more get a tick box each and one Confirm
        ok('CHECK YOUR BANK' in v.upper() and page.locator('#view [data-act="okPay"]' if one else '#view [data-act="bTick"]').count() == len(said), "organiser: Check your bank lists everyone who says they've paid")
        i = said[0]
        if one: page.click(f'#view [data-act="okPay"][data-arg="{i}"]')
        else: page.click(f'#view [data-act="bTick"][data-arg="{i}"]'); page.wait_for_timeout(200); page.click('#view [data-act="bTickOk"]')
        page.wait_for_timeout(300)
        ok(E(f"__t.st.dep['{i}'] === 'paid' || __t.st.bal['{i}'] === 'paid'"), "It's in confirms it")
    ok(page.locator('#view .seg').count() == 2, "organiser: Deposit and Remaining balance as a switch")
    ok(page.locator('#view .nudge').count() >= 1 and page.locator('#view .nudge.btn').count() == 0, "organiser: Nudge is its own small button")
    ok('Paid' in v and E("__t.st.dep.SB") == 'paid', "organiser: your own share counts as paid (you hold the money)")
    # B285 organiser paying alone
    b.close()
    b, page, errs2 = new_page(p); E = page.evaluate
    src = open('tests/check_b108_b114_16dec.py').read().split('\nwith sync_playwright() as p:')[0]
    exec(compile(src, 'b', 'exec'))
    build(page, "Stag do for Ravi in Edinburgh, 2 of us, January, 1 night, £200 each. Whisky tasting.")
    E("(() => { __t.st.locked = true; __t.render(); __t.go('money'); })()"); page.wait_for_timeout(400)
    v = page.inner_text('#view')
    ok('You pay for both of you' in v and 'deposit' in v.lower() and 'I’ve paid my deposit' not in v, "B285: paying alone, nothing to collect")
    E("(() => { __t.st.sheet = null; __t.sheet('share'); })()"); page.wait_for_timeout(300)
    ok('1 ways' not in page.inner_text('.sheet'), "B285: never '1 ways'")
    E("(() => { __t.st.sheet = null; __t.render(); })()")
    # B284 a budget with flights and no flights added
    build(page, "Hen do for Priya in Porto, 12 of us, June, 3 nights, £550 each including flights from Manchester. A port wine tasting and a boat trip.")
    E("(() => { __t.st.sheet = null; __t.sheet('share'); })()"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok('Without flights, so not yet compared with your £550 budget' in t and 'Within your £550' not in t, "B284: no budget comparison before flights are added")
    errs += errs2
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
