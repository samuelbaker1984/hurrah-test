"""Claude's night run of the 26 Dec tests on v203 (Samuel, 26 Dec 21:37: build bugs 1–20, L1–L8). Bugs 1–6 and the others that
reproduce here, each as it should be now."""
import sys, re, os, json
from common import *
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'b108', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
from playwright.sync_api import sync_playwright
SRC = open(os.path.join(os.path.dirname(HERE), 'index.html'), encoding='utf-8').read()
with sync_playwright() as p:
    b, page, errs = new_page(p, 360, 800); E = page.evaluate
    # 1: never "six weeks"
    ok('six weeks before the trip' not in SRC.replace('under 6 weeks away', ''), "1: no 'six weeks before the trip' anywhere")
    # 2 and 3: a one-payment trip, from the friend's side; the balance date before it's asked for
    E("__t.st.viewAs='friend'; __t.ACT.pTimeTo(2)"); page.wait_for_timeout(300)
    E("(() => { const t = __t.tripOff(); __t.st.nowD = t - 30; __t.st.depAskD = t - 30; __t.st.depAsked = true; __t.st.oneP = true; __t.render(); })()"); page.wait_for_timeout(200)
    v = page.inner_text('#view')
    ok(E("__t.onePay()") and 'Pay your share' in v and 'Pay your deposit' not in v, "2: Home says 'Pay your share' on a trip under 6 weeks away")
    E("__t.tabTo('money')"); page.wait_for_timeout(200); v = page.inner_text('#view')
    ok('In one payment' in v and 'Remaining balance' not in v and 'Holds the bookings' not in v, "2: Money: one payment, no deposit or remaining balance")
    page.locator('[data-sheet="bankPay"]').first.click(); page.wait_for_timeout(200); sv = page.inner_text('.sheet')
    ok('your share, in one payment' in sv and ' SHARE ' in sv and ' DEP ' not in sv, "2: the bank sheet: your share, reference with SHARE")
    b.close()
    b, page, errs2 = new_page(p, 360, 800); E = page.evaluate; errs += errs2
    E("__t.st.viewAs='friend'; __t.ACT.pTimeTo(2)"); page.wait_for_timeout(300)
    E("(() => { __t.st.depAsked = true; __t.st.dep[__t.me()] = 'paid'; __t.render(); })()"); page.wait_for_timeout(200)
    v = page.inner_text('#view'); due = E("__t.fmtOff(__t.dueOff())")
    ok(f'Due {due}' in v and 'The balance' in v, f"3: the friend's Home shows the balance's due date ({due})")
    E("__t.tabTo('money')"); page.wait_for_timeout(200)
    ok(f'due {due}' in page.inner_text('#view').lower().replace(due.lower(), due), "3: …and Money (Balance · due …, screens review 27 Dec)")
    b.close()
    # 4: a late arrival moves must-dos off Friday night; brunch ends by the leave-by time
    b, page, errs2 = new_page(p, 390, 844); E = page.evaluate; errs += errs2
    build(page, "Stag do for Joe in Krakow, 8 of us, May, 3 nights, £400 each. Go-karting, a vodka tasting and a boat party.")
    E("(() => { __t.moveTo('quad', 0); __t.moveTo('aft', 0); __t.st.times = {arr:'21:00', dep:'12:00', fly:false}; __t.st.edgeDone = __t.edgeAuto(); __t.render(); })()")
    d0 = E("__t.dayItems(0).filter(([k, it]) => it.must).map(([k, it]) => it.n)")
    ok(not d0, f"4: no must-do left on Friday after a 21:00 arrival ({d0})")
    L = E("__t.DAYS().length"); S = E(f"__t.daySched({L - 1})"); bk = E(f"(__t.dayItems({L - 1}).find(([k]) => k === 'brunch') || [])[0]")
    ok(bk and E(f"__t.hOf('{S.get(bk, '')}')") + 1.25 <= E("__t.leaveH()") + 0.01, f"4: brunch ends by the leave-by time ({S.get(bk)}, leave {E('__t.leaveH()')})")
    b.close()
    # 5: into the kitty
    b, page, errs2 = new_page(p, 390, 844); E = page.evaluate; errs += errs2
    E("__t.ACT.timeTo(5)"); page.wait_for_timeout(300); E("(() => { __t.st.balReq = false; __t.payIds().forEach(i => { delete __t.st.bal[i]; }); __t.go('money'); })()"); page.wait_for_timeout(200)  # B330.1: the choice is open until the balance is asked for
    page.locator('[data-act="credit"][data-arg="kitty"]').first.click(); page.wait_for_timeout(300)
    tot = re.search(r'£([\d.,]+) goes in the kitty', toast(page) if 'toast' in dir() else page.evaluate("(document.querySelector('.toast')||{}).innerText||''"))
    v = page.inner_text('#view')
    ok(tot and f'Into the kitty: £{tot.group(1)}' in v, f"5: the card and the toast give the same kitty total ({tot and tot.group(1)})")
    rid = E("__t.payIds().find(i => __t.PN(i) === 'Raj')")
    E(f"__t.st.arg = '{rid}'; __t.st.sheet = 'person'; __t.render()"); page.wait_for_timeout(200)
    ok(E(f"'Balance (' + __t.G2(__t.balPaidOf('{rid}')) + ')'") in page.inner_text('.sheet'), "5: a person's sheet shows the balance they paid")
    b.close()
    # 6: holiday notes and closed days
    b, page, errs2 = new_page(p, 390, 844); E = page.evaluate; errs += errs2
    build(page, "Stag do for Joe in London, 8 of us, December, 3 nights, £400 each. Go-karting and a boat party.")
    E("(() => { __t.st.custWk = [{l:'X24', y:2026, m:11, d:24}]; __t.st.date = 'X24'; __t.shutFix(); __t.render(); })()"); page.wait_for_timeout(200)
    v = page.inner_text('#view')
    ok('Christmas Day: most places are closed' in v and 'Christmas Eve' in v, "6: the plan before saving names Christmas Eve and Christmas Day")
    ok(not E("__t.dayItems(1).some(([k, it]) => !it.must && /Tate|river bus|club/i.test(it.n))"), "6: nothing of ours left on Christmas Day")
    E("(() => { __t.st.custWk = [{l:'X30', y:2026, m:11, d:30}]; __t.st.date = 'X30'; __t.render(); })()")
    ok(E("__t.holNote(1)").startswith('New Year’s Eve'), "6: New Year's Eve keeps its note when 1 January is in the stay")
    b.close()
    # 7, 16, 20: words
    b, page, errs2 = new_page(p, 360, 800); E = page.evaluate; errs += errs2
    d = E("JSON.stringify(__t.parse('Joint sten do for Dave and Sophie in Leeds, 10 of us, May. Dave and Sophie pay their share. Go-karting.'))")
    ok('Sophie pay' not in d and '"honPaysSaid":true' in d, "7: 'Dave and Sophie pay their share' sets who pays, never a must-do")
    for w in ['Málaga', 'Kraków', 'Reykjavík']:
        r = E(f"JSON.stringify([__t.parse('Stag do in {w}, 8 of us, June.').where, __t.parse('Stag do in {w}, 8 of us, June.').typo || null])")
        ok(json.loads(r) == [w, None], f"16: {w} keeps its accent and isn't asked about ({r})")
    ok(E("__t.parse('Hen do for Charlotte-Rose in Bath, 8 of us.').name") == 'Charlotte-Rose', "20: Charlotte-Rose keeps her whole name")
    b.close()
    ok(not errs, f"no page errors {errs[:2]}")
print('\nALL PASSED' if not FAILS else f'FAILED: {FAILS}')
sys.exit(1 if FAILS else 0)
