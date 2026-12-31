"""B242 (Samuel, 20 Dec: "how come I have 3 dos (and 2 both called stag)?"): a do started with "Start a new one" while signed in never
set `started`, so the menu didn't list it as open and dropped it on the next switch; dos with no name are listed by kind, place and month.
B243 (Samuel, 20 Dec: "anything with the name in it should probably be considered to be the person as opposed to a must do"):
"just Laura and me" gave the must-do "Just melanie"; "Laura' s hen" (a phone keyboard's space) gave no name."""
import re
import re, sys
sys.path.insert(0, 'tests')
from common import new_page, sync_playwright

fails = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)

with sync_playwright() as p:
    b, page, errs = new_page(p); E = page.evaluate
    P = lambda t: E("t => { const o = __t.parse(t); return {name: o.name, type: o.type, n: o.n, where: o.where, must: o.must}; }", t)
    o = P("Sicily in August, just Laura and me.")
    ok(o['must'] == [] and o['n'] == 2 and o['where'] == 'Sicily', f"just Laura and me: 2 people, no must-do: {o}")
    o = P("Sicily in August. Laura' s hen.")
    ok(o['name'] == 'Laura' and o['type'] == 'hen' and o['must'] == [], f"Laura' s hen: Laura's hen do: {o}")
    o = P("Dan, Tom and I want a weekend in Prague in May with paintball")
    ok(o['n'] == 3 and o['must'] == ['Paintball'], f"Dan, Tom and I: 3 people, paintball only: {o}")
    o = P("Hen do in Bath for Amy, 10 of us. Spa day with Amy's sister, afternoon tea and a night out")
    ok(o['n'] == 10 and 'Spa' in o['must'] and not any('amy' in m.lower() for m in o['must']), f"a stated number wins; no must-do with Amy in it: {o}")
    o = P("Stag do for Lewis in Bristol, just me and him, June, 1 night, £150 each. Go karting and a curry.")
    ok(o['n'] == 2 and sorted(o['must']) == ['Curry', 'Go-karting'], f"B66 unchanged: {o}")
    o = P("Hen do in May. Sophie and Jess want a spa day")
    ok(not any(w in ' '.join(o['must']).lower() for w in ['sophie', 'jess']), f"names never a must-do: {o}")

    # B242: a do built while signed in, then Start a new one: it stays in the list
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    E("""(() => { const st = __t.st; st.signed = true; st.started = false; st.dos = [{d: {type: 'stag', where: 'Hamburg', month: 'February'}, started: true}]; st.d = __t.parse('Stag do in Budapest, in February, 2 nights. A bar crawl.'); st.notes = 'Stag do in Budapest'; })()""")
    E("__t.sheet('acct')"); page.wait_for_timeout(300)
    txt = page.inner_text('body')
    ok(re.search(r'OPEN NOW\s+THE STAG DO\s+BUDAPEST · FEBRUARY', txt), "the open do is first, by kind, place and month, marked Open now (B340: as a poster)")
    ok(re.search(r'Stag do\s+Hamburg · February', txt), "a do with no name is listed by kind, place and month")
    E("__t.ACT.doNew()"); page.wait_for_timeout(200)
    ok(E("(__t.st.dos || []).some(x => x.d && x.d.where === 'Budapest')"), "Start a new one keeps the Budapest do in the list")
    ok(E("__t.st.signed === true"), "still signed in after Start a new one")
    E("__t.ACT.doSwitch(1)"); page.wait_for_timeout(200)
    ok(E("__t.st.d.where") == 'Budapest' and E("__t.st.signed === true"), "switching back opens Budapest, still signed in")
    ok(E("(__t.st.dos || []).length") == 1, "the empty new brief isn't kept as a do")
    E("__t.st.d = {...__t.st.d, name: 'Jo'}; __t.sheet('acct')"); page.wait_for_timeout(300)
    ok('JO’S LAST STAND' in page.inner_text('.sheet'), "a named do keeps its name")
    ok(not errs, f"no page errors: {errs[:2]}")
    b.close()
print('ALL PASS' if not fails else f'{len(fails)} FAILED')
sys.exit(1 if fails else 0)
