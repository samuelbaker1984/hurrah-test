"""End to end test v177 (24 Dec), recommendations 3 and 9:
3 a signed-in organiser's new do counts as started after Save, so Home isn't stuck on "Save your plan to get started";
9 the friend's "Bills and kitty" sheet shows names, never the ⟪…⟫ placeholders."""
import sys
from common import *
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    # 3: signed in, a fresh do that hasn't counted as started
    E("(() => { const t = 'Stag do for Tom in Brighton, 3 of us, March, 1 night, £200 each.'; __t.st = Object.assign(__t.st, {notes: t, signed: true, started: false, screen: 'reading', found: null, spreadOnce: undefined}); __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.ACT.buildPlan(); })()")
    for _ in range(120):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(1000)
    E("__t.ACT.save()"); page.wait_for_timeout(300)
    ok(E("__t.st.started") is True, "3: Save while signed in counts the do as started")
    E("__t.tabTo('home')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok(E("__t.st.screen") != 'preHome' and 'Save your plan to get started' not in v, f"3: Home moves on ({E('__t.st.screen')})")
    E("__t.tabTo('group')"); page.wait_for_timeout(300)
    ok(E("__t.st.screen") != 'preGroup', f"3: Group moves on ({E('__t.st.screen')})")
    # 9: the friend's bills and kitty sheet after the trip (a fresh page, the sample stag do)
    b.close()
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.pTimeTo(5)"); page.wait_for_timeout(500); E("__t.tabTo('money')"); page.wait_for_timeout(300)
    btn = page.locator('#view [data-sheet="pPayHow"]')
    ok(btn.count() >= 1, f"9: the friend's row opens how it's worked out ({btn.count()})")
    if btn.count():
        btn.first.click(); page.wait_for_timeout(300)
        sh = page.inner_text('.sheet')
        ok('⟪' not in sh and '⟫' not in sh, f"9: no placeholders on the sheet ({sh[:200]!r})")
    # every row of every payment, through the same sheet
    ids = E("__t.PAYS().map(x => x.id)")
    bad = []
    for i in ids:
        E(f"(() => {{ __t.st.sheet = 'pPayHow'; __t.st.arg = {i!r}; __t.render(); }})()"); page.wait_for_timeout(80)
        if page.locator('.sheet').count() and '⟪' in page.inner_text('.sheet'): bad.append(i)
    raw = E("__t.PAYS().filter(x => x.how.some(h => String(h[0]).includes('⟪'))).length")
    ok(raw >= 1, f"9: set-up: some rows carry name markers ({raw})")
    ok(not bad, f"9: no placeholders on any payment's sheet ({bad})")
    ok(not errs, f"no page errors {errs}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
