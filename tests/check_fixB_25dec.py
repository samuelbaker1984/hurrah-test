"""Fix build B, 25 Dec (end to end test of v177, recommendations 5 to 8):
5 confirming someone's kitty money never changes the spends or anyone's share of them;
6 "Into the kitty": the kitty part stays in the balance (How it's worked out adds up, no minus), someone who paid the lower
  balance owes nothing more, the total due counts what was paid, and neither choice shows as picked until it's picked;
7 asking for the balance is marked as asked only once the message is shared or copied, it can be opened again, and it doesn't
  say "less your deposit" to people who haven't paid one;
8 the friend has one pay screen (the Money tab's), offered only once the organiser has asked."""
import sys, re
from common import *
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    # 5: the kitty on the trip, with one person's money still to confirm
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(6)"); page.wait_for_timeout(500)
    pend = E("(() => { try { return __t.kittyIn ? null : null; } catch (e) { return null; } })()")
    before = E("(() => ({sp: __t.kSpends().map(x => x.e), sh: Object.fromEntries(__t.kittyIn().map(i => [i, Math.round(__t.kShare(i) * 100)]))}))()")
    E("(() => { __t.st.okOllie = true; __t.render(); })()"); page.wait_for_timeout(200)
    after = E("(() => ({sp: __t.kSpends().map(x => x.e), sh: Object.fromEntries(__t.kittyIn().map(i => [i, Math.round(__t.kShare(i) * 100)]))}))()")
    ok(before['sp'] and before['sp'] == after['sp'], f"5: confirming kitty money keeps the spends ({before['sp']} → {after['sp']})")
    same = all(after['sh'].get(i) == v for i, v in before['sh'].items())
    ok(same, f"5: …and everyone's share of them ({before['sh']} → {after['sh']})")
    b.close()
    # 6 and 7: the organiser, guest list locked, deposit asked, costs come in lower
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(5)"); page.wait_for_timeout(500)
    E("(() => { const s = __t.st; s.balReq = false; s.bal = {}; s.balAmt = {}; s.credit = undefined; s.totLock = __t.total() + 150; __t.render(); })()")
    sv = E("__t.saving()")
    ok(sv >= 0.5, f"set-up: costs came in £{sv} lower each")
    E("__t.go('money')"); page.wait_for_timeout(300)
    ok(page.locator('#view [data-act="credit"]').count() == 2 and page.locator('#view [data-act="credit"].on').count() == 0, "6: neither 'Off everyone’s balance' nor 'Into the kitty' shows as picked until one is")
    E("__t.ACT.credit('bal')"); page.wait_for_timeout(300)
    ok(page.locator('#view [data-act="credit"][data-arg="bal"].on').count() == 1, "6: tapping 'Off everyone’s balance' picks it")
    # someone pays the lower balance, then the organiser moves the saving into the kitty
    pid = E("__t.payIds().find(i => i !== 'SB')")
    E(f"(() => {{ __t.setBal('{pid}', 'paid'); __t.render(); }})()")
    low = E(f"__t.balPaidOf('{pid}')")
    E("(() => { (__t.st.credit = 'kitty', __t.st.creditSeen = true, __t.render()); })()"); page.wait_for_timeout(300)
    ok(E(f"__t.kCredit('{pid}')") == 0 and E(f"__t.kCredit('SB')") >= 0.5, f"6: who paid the lower balance (£{low}) owes nothing more; the others' saving goes into the kitty")
    E("(() => { __t.st.mSeg = 'bal'; __t.st.balReq = true; __t.go('money'); })()"); page.wait_for_timeout(200)
    v = page.inner_text('#view')
    come = re.search(r'STILL TO COME IN\s+(?:Action needed\s+)?£([\d,.]+)', v, re.I); pdn = re.search(r'\d+ paid · £([\d,.]+)', v)  # 27 Dec: still to come in + paid
    tot = (float(come.group(1).replace(',', '')) if come else 0) + (float(pdn.group(1).replace(',', '')) if pdn else 0)
    per = E("__t.balOf()"); n = E("__t.payIds().length")
    exp = round(low + per * (n - 1) + E("__t.payIds().filter(i => __t.st.dep[i] !== 'paid' && !['paid', 'said'].includes(__t.st.bal[i])).length * __t.depOf()"), 2)  # B298 (27 Dec) and money review fault 3 (28 Dec): a deposit not yet confirmed, or never paid, is still to come in
    ok((come or pdn) and abs(tot - exp) < 0.02, f"6: the total due counts what was paid (£{exp}; {tot})")
    E("(() => { __t.st.sheet = 'moneyHow'; __t.render(); })()"); page.wait_for_timeout(200)
    sh = page.inner_text('.sheet')
    d, bl = E("__t.depOf()"), E("__t.balOf()")
    tot = re.findall(r'Each person pays(?:, with the kitty part)?\s*£([\d,.]+)', sh)  # 26 Dec (test sheet 5): the last total says it includes the kitty part
    ok(tot and abs(float(tot[-1].replace(',', '')) - round(d + bl, 2)) < 0.02 and '− £' + f"{E('__t.saving()'):.2f}" not in sh, f"6: How it's worked out adds up: deposit + balance, the kitty part inside it ({tot}, £{d} + £{bl})")
    E("(() => { __t.st.sheet = null; __t.render(); })()")
    # 7: asking for the balance
    E("(() => { __t.st.balReq = false; __t.st.mSeg = 'bal'; __t.st.dep[__t.payIds().filter(i => i !== 'SB')[0]] = 'due'; __t.render(); })()"); page.wait_for_timeout(200)
    E("__t.ACT.reqBal()"); page.wait_for_timeout(300)
    ok(E("__t.st.balReq") is False and E("__t.st.sheet") == 'remindFree', "7: opening the message doesn't mark the balance as asked")
    msg = page.inner_text('.sheet')
    ok('less the' in msg and 'less your' not in msg and 'If you haven’t paid the deposit yet' in msg, f"7: the message doesn't say 'less your deposit' to someone who hasn't paid one ({msg[:240]!r})")
    E("(() => { __t.st.sheet = null; __t.render(); })()"); page.wait_for_timeout(200)
    ok(E("__t.st.balReq") is False, "7: closing it without sending leaves it not asked")
    E("__t.ACT.reqBal()"); page.wait_for_timeout(200)
    page.context.grant_permissions(['clipboard-read', 'clipboard-write'])
    E("__t.ACT.copyRemind()"); page.wait_for_timeout(300)
    ok(E("__t.st.balReq") is True, "7: copying the message marks it as asked")
    E("(() => { __t.st.sheet = null; __t.st.mSeg = 'bal'; __t.go('money'); })()"); page.wait_for_timeout(300)
    btn = page.locator('#view [data-act="reqBal"]:has-text("See the balance message again")')
    ok(btn.count() == 1, "7: the balance message can be opened again")
    if btn.count():
        btn.click(); page.wait_for_timeout(200)
        ok(E("__t.st.sheet") == 'remindFree', "7: …and it opens")
    ok(not errs, f"no page errors {errs}")
    b.close()
    # 8: the friend before and after the deposit is asked for
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.pTimeTo(2)"); page.wait_for_timeout(500)
    E("(() => { __t.st.depAsked = false; __t.st.dep = {}; __t.render(); })()")
    td = E("__t.pTodos().map(x => x[1] + '|' + x[3])")
    ok(not any(x.startswith('Pay your deposit') for x in td), f"8: no 'Pay your deposit' before the organiser asks ({td[:3]})")
    E("(() => { __t.st.depAsked = true; __t.render(); })()")
    td = E("__t.pTodos().map(x => x[1] + '|' + x[3])")
    pay = [x for x in td if x.startswith('Pay your deposit')]
    ok(pay and pay[0].endswith('|tab:money'), f"8: once asked, 'Pay your deposit' opens the Money tab ({pay})")
    E("__t.tabTo('home')"); page.wait_for_timeout(300)
    ok(page.locator('#view [data-go="ppay"]').count() == 0, "8: nothing opens the old pay screen")
    ok(not errs, f"no page errors {errs}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
