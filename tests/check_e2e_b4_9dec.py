"""v62 end-to-end test, batch 4 (Samuel, 9 Dec): 31 pounds only for the group's money (kitty, bills, settling up), euros
only where a supplier abroad is paid; a kitty spend paid in euros is typed in euros and turned into pounds with the rate
shown; 8 after the trip the kitty's leftover money is netted with what each friend owes the kitty holder, as one amount,
and it stays netted once paid; 23 round once, so every total is the sum of its lines."""
import re

from common import new_page, sync_playwright, tap

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


with sync_playwright() as p:
    # on the trip: pounds everywhere the group's money shows
    b, page, errs = new_page(p); page.add_init_script("window.__pbbOn = true"); page.evaluate("window.__pbbOn = true")  # pay by bank tests: on for these (off in the app until a provider is signed, 11 Dec)
    page.evaluate("__t.ACT.timeTo(6)"); page.wait_for_timeout(400)
    for tb in ['home', 'kitty', 'bills']:
        page.evaluate(f"__t.tabTo('{tb}')"); page.wait_for_timeout(300)
        v = page.inner_text('#view')
        ok('€' not in v and 'euro' not in v.lower(), f"Organiser {tb} on the trip: pounds only")
    page.evaluate("__t.ACT.pTimeTo(4)"); page.wait_for_timeout(400)
    for tb in ['home', 'kitty', 'bills']:
        page.evaluate(f"__t.tabTo('{tb}')"); page.wait_for_timeout(300)
        v = page.inner_text('#view')
        ok('€' not in v, f"Friend {tb} on the trip: pounds only")
    # a kitty spend paid in euros
    page.evaluate("__t.ACT.timeTo(6)"); page.wait_for_timeout(400)
    page.evaluate("__t.tabTo('kitty')"); page.wait_for_timeout(300)
    n0 = page.evaluate("(__t.st.kSp || []).length")
    page.evaluate("__t.st.ks = {type: 'Drinks', what: '', amt: '', who: 'all', sel: []}; __t.sheet('kspend')"); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    ok('Everything in the kitty is in pounds.' in sh and 'Paid in euros?' in sh, "Kitty spend: in pounds, with Paid in euros?")
    tap(page, '.sheet [data-act="kCur"]', wait=250)
    page.fill('#kAmt', '10'); page.wait_for_timeout(200)
    sh = page.inner_text('.sheet')
    ok('€1 = £0.86' in sh and '£8.60' in sh, f"In euros: the rate and the pounds shown ({sh[sh.find('Paid in euros'):][:120]!r})")
    tap(page, '#kSave', wait=300)
    sp = page.evaluate("(__t.st.kSp || []).slice(-1)[0]")
    ok(page.evaluate("(__t.st.kSp || []).length") == n0 + 1 and sp and abs(sp['e'] - 8.6) < 0.001, f"Saved as £8.60 ({sp})")
    # suppliers abroad keep their own currency
    page.evaluate("__t.ACT.timeTo(5)"); page.wait_for_timeout(400)
    k = page.evaluate("(() => { const e = Object.entries(__t.st.bk || {}).find(([k, b]) => b && b.e); return e ? e[0] : null; })()")
    page.evaluate(f"__t.st.bk['{k}'].s = 'reply'; __t.st.arg = '{k}'; __t.go('reply')"); page.wait_for_timeout(200)
    page.evaluate(f"__t.st.arg = '{k}'; __t.render()"); page.wait_for_timeout(200)
    ok('€' in page.inner_text('#view') and '(about £' in page.inner_text('#view'), "A supplier abroad still quotes in euros, with pounds beside")
    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

    # after the trip: one amount, netted; totals match their lines
    b, page, errs = new_page(p); page.add_init_script("window.__pbbOn = true"); page.evaluate("window.__pbbOn = true")  # pay by bank tests: on for these (off in the app until a provider is signed, 11 Dec)
    page.evaluate("__t.ACT.pTimeTo(5)"); page.wait_for_timeout(400)
    rows = page.evaluate("__t.PAYS().filter(p => p.from === __t.me() || p.to === __t.me()).map(p => ({id: p.id, from: p.from, to: p.to, g: p.g, how: p.how}))")
    kp = page.evaluate("__t.st.kitty.keeper")
    mine = [r for r in rows if kp in (r['from'], r['to']) and any(h[0].startswith('Kitty:') for h in r['how'])]
    ok(len(mine) == 1, f"The kitty's leftover money and what's owed to the kitty holder: one payment ({rows})")
    ok(all(abs(r['g'] - round(sum(h[1] for h in r['how']), 2)) < 0.001 and all(abs(h[1] - round(h[1], 2)) < 1e-9 for h in r['how']) for r in rows), "Each total is the sum of its lines, rounded once")
    v = page.inner_text('#view')
    if mine and mine[0]['from'] == page.evaluate("__t.me()"):
        ok(re.search(r'Pay Sam £[\d.]+', v) is not None and 'Kitty money coming back to you' in v, "Friend's Home: one amount to pay Sam, with the kitty taken off (one NEXT card, 27 Dec)")
    ok('Kitty money' in v, "The kitty money is part of settling up")
    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

    b, page, errs = new_page(p); page.add_init_script("window.__pbbOn = true"); page.evaluate("window.__pbbOn = true")  # pay by bank tests: on for these (off in the app until a provider is signed, 11 Dec)
    page.evaluate("__t.ACT.timeTo(7)"); page.wait_for_timeout(400)
    allrows = page.evaluate("__t.PAYS().map(p => ({id: p.id, g: p.g, how: p.how, from: p.from, to: p.to}))")
    ok(all(abs(r['g'] - round(sum(h[1] for h in r['how']), 2)) < 0.001 for r in allrows), "Organiser: every payment is the sum of its lines")
    owed = page.evaluate("__t.PAYS().filter(p => p.to === 'SB').reduce((a, p) => a + p.g, 0)")
    page.evaluate("__t.go('todo')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok(v.count('Give back what’s left in the kitty') == 1 and not re.search(r'Pay (Raj|Dan|Matt) £14', v), "To do: one line to give back the kitty's leftover money, not one per person")
    # paying a netted payment keeps the kitty in it
    page.evaluate("__t.st.pass = true; __t.go('settle')"); page.wait_for_timeout(300)
    page.locator('#view [data-sheet="payPerson"]').first.click(); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    m = re.search(r'You owe (\w+) £([\d.]+)', sh)
    if m and 'Kitty:' in sh:
        tap(page, '.sheet [data-act="pbbOpen"]', wait=300)
        tap(page, '.sheet [data-act="pbbBank"][data-arg="NatWest"]', wait=250)
        page.wait_for_timeout(2200)
        tap(page, '.sheet button[data-close]', wait=300)
        again = [r for r in page.evaluate("__t.PAYS().map(p => ({to: p.to, from: p.from, g: p.g}))") if r['from'] == 'SB' and r['to'] == page.evaluate(f"(() => {{ const P = __t.PAYS(); const x = P.find(p => __t.PN(p.to) === '{m.group(1)}'); return x ? x.to : null; }})()")]
        ok(len(again) == 1, f"Paid {m.group(1)} £{m.group(2)} with the kitty in it: no second kitty payment appears ({again})")
    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

print(f"\n{len(fails)} failed" if fails else "\nALL PASS")
