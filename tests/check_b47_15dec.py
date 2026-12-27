"""B47 (agreed 8 Dec; v122 end-to-end test A34): Settle up has one payment per pair, for the difference, with every line in
How it's worked out. A payment someone has already made (said or confirmed) stays as it is, so money that has moved isn't
counted again."""
import sys
from common import new_page, sync_playwright

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(7)"); page.wait_for_timeout(400)
    rows = E("__t.PAYS().map(z => ({id: z.id, from: z.from, to: z.to, e: z.e, how: z.how}))")
    raj = [r for r in rows if 'RK' in (r['from'], r['to'])]
    ok(len(raj) == 2 and any(r['id'] == 'p1' for r in raj), f"Raj paid the tapas (confirmed) and is owed his kitty money: that paid payment stays, plus one new one ({[(r['id'], r['from'], r['to'], r['e']) for r in raj]})")
    # everything still open: one payment per pair
    E("__t.st.settle = {p1: 'open', p2: 'open'}; __t.render()")
    rows = E("__t.PAYS().map(z => ({id: z.id, from: z.from, to: z.to, e: z.e, how: z.how}))")
    pairs = [tuple(sorted((r['from'], r['to']))) for r in rows]
    ok(len(pairs) == len(set(pairs)), f"one payment per pair when nothing is paid yet ({sorted(pairs)})")
    raj = [r for r in rows if 'RK' in (r['from'], r['to'])]
    ok(len(raj) == 1 and raj[0]['from'] == 'RK' and abs(raj[0]['e'] - (37.09 - 5.25)) < 0.011, f"Raj pays the difference: £37.09 for the tapas less £5.25 kitty money back ({raj})")
    ok(raj and len(raj[0]['how']) == 2 and abs(sum(h[1] for h in raj[0]['how']) - raj[0]['e']) < 0.011, "How it's worked out lists both lines and adds up")
    jack = [r for r in rows if 'JW' in (r['from'], r['to']) and 'SB' in (r['from'], r['to'])]
    ok(len(jack) == 1, f"one payment between you and Jack ({jack})")
    # the Settle up screen agrees with the rows
    E("__t.go('settle')"); page.wait_for_timeout(400)
    t = E("document.querySelector('#view').innerText")
    owe = round(sum(r['e'] for r in rows if r['from'] == 'SB'), 2); owed = round(sum(r['e'] for r in rows if r['to'] == 'SB'), 2)
    net = round(owed - owe, 2)  # screens review (27 Dec): one overall figure, then each person
    ok(f"£{abs(net):,.2f}" in t and ('comes back to you' if net > 0 else 'you pay out' if net < 0 else 'even') in t.lower(), f"the overall figure on Settle up matches (owed to you £{owed} − you owe £{owe} = £{net})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
