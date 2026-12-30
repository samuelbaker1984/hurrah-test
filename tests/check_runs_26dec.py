"""26 Dec (Samuel, 11:41): fixes from Claude's two runs on v201 (the test sheet run and the ten personas),
and decisions D1 and D3 to D12 (D2 as Samuel wrote it). Run from the repo root with the local server on 8765."""
import sys, re, json, urllib.parse
from common import new_page, sync_playwright, tap, screen, confirm_pay, pay_totals

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

def build(page, brief):
    page.click('[data-go="brief"]'); page.fill('#notes', brief); page.wait_for_timeout(300)
    tap(page, '#buildBtn', wait=900)
    for _ in range(4):
        sel = page.locator('[data-act="mustSel"]')
        if not sel.count(): break
        sel.first.click(); page.wait_for_timeout(200)
    page.click('[data-act="toPlan"]'); page.wait_for_timeout(500)
    if screen(page) == 'flights': page.locator('[data-act="flLater"], [data-act="flBuild"]').first.click(); page.wait_for_timeout(600)
    for _ in range(80):
        if screen(page) == 'plan': break
        page.wait_for_timeout(500)

SCHED = "JSON.stringify(__t.DAYS().map((d, i) => [d[0], __t.dayItems(i).map(([k, x]) => [__t.itTime(k, x), x.n, !!x.must])]))"

with sync_playwright() as p:
    browser, page, errs = new_page(p, 390, 844)
    E = page.evaluate
    P = lambda t: E("t => { const o = __t.parse(t); return {name:o.name, type:o.type, n:o.n, where:o.where, must:o.must, hi:o.hi, month:o.month, day:o.day, nights:o.nights, worry:o.worry} }", t)
    MO = lambda m: E("m => __t.mustOpt(m).name", m)

    # test sheet 12, 18 and 29: what the brief says stays what it says
    o = P("Stag do for Tom in London, 8 of us, May, 2 nights, £300 each. The Tower of London and a casino night.")
    ok('Casino night' in o['must'] and 'Tower of London' in o['must'], f"test sheet 12: a landmark and a casino night are both kept ({o['must']})")
    o = P("Stag do for Tom in London, 8 of us, May, 2 nights, £300 each. Beer tasting and go karting.")
    ok('Beer tasting' in [MO(m) for m in o['must']], f"test sheet 12: beer tasting stays a beer tasting ({[MO(m) for m in o['must']]})")
    o = P("Hen do for Kate in Bath, 8 of us, May, 2 nights. A cocktail class and a spa day.")
    ok('Cocktail class' in o['must'] and 'Cocktails' not in o['must'], f"test sheet 12: a cocktail class stays a class ({o['must']})")
    o = P("Hen do for Kate in Bath, 8 of us, May, 2 nights. Thermae Bath Spa.")
    ok(o['must'] == ['Thermae Bath Spa'], f"test sheet 12: \"Thermae Bath Spa.\" is one must-do, by its own name ({o['must']})")
    o = P("Stag do for Tom in Liverpool, 8 of us, May, 2 nights. An Anfield stadium tour.")
    ok([MO(m) for m in o['must']] == ['Anfield stadium tour'], f"test sheet 18: a one-word stadium name is kept ({[MO(m) for m in o['must']]})")
    o = P("Stag in Manchester for Lee, 10 of us, Trafford, Whisky tastin and Paintbal and axe throwin")
    ok(set(o['must']) >= {'Whisky tasting', 'Paintball', 'Axe throwing'} and not o['worry'], f"test sheet 29: typos read, and Trafford isn't a money worry ({o['must']}, {o['worry']})")
    o = P("16 blokes, stag for Dave in Newcastle, 150pp")
    ok(o['n'] == 16 and o['hi'] == 150, f"test sheet 29: \"16 blokes\" and \"150pp\" ({o['n']}, {o['hi']})")
    o = P("12 of the lads to brum for Jay's stag 20/11 - 22/11, 200pp")
    ok(o['n'] == 12 and o['where'] == 'Birmingham' and o['hi'] == 200 and o['month'] == 'November' and o['day'] == 20 and o['nights'] == 2, f"test sheet 29: \"12 of the lads\", brum, 20/11 - 22/11 and 200pp ({o})")
    o = P("Bath for Amy, 8 girls, June, spa")
    ok(o['type'] == 'hen', f"test sheet 29: \"8 girls\" is a hen do ({o['type']})")
    o = P("Stag do for my brother Rich in Dublin, just the 2 of us, March, 2 nights")
    ok(o['name'] == 'Rich', f"personas 23: \"for my brother Rich\" gives the name ({o['name']})")

    # personas 12: the link has no spaces
    E("() => { __t.st.d.name = 'Ellie and Marcus'; __t.st.d.type = 'sten'; }")
    E("__t.st.screen = 'invite'; __t.st.honMode = 'none'; __t.st.honSees = 'plan'; __t.render()"); page.wait_for_timeout(300)
    ok('hurrahapp.com/j/ellie-marcus-sten' in page.inner_text('#view'), "personas 12: the joint link is ellie-marcus-sten, with no spaces")
    page.goto(page.url); page.wait_for_timeout(800)

    # D12: Write to them says what, when (with the year) and who to reply to
    E("__t.ACT.timeTo(4)"); page.wait_for_timeout(300)
    msg = E("() => { const it = __t.item('dinner'); return __t.mailMsg('dinner', it); }")
    ok(re.search(r"We’d like to book a table for \d+ people for dinner: \w{3} \d+ \w+ 20\d\d, at about", msg or '') and 'Thanks,\nSam' in msg, f"D12: the message says what's being booked, the full date and who's asking ({msg!r})")

    # D11: tick the ones in your bank, then one Confirm
    ids = E("__t.payIds().filter(i => i !== 'SB').slice(0, 3)")
    E("ids => { ids.forEach(i => { __t.st.dep[i] = 'said'; (__t.st.paidOn = __t.st.paidOn || {})[i + ':dep'] = 'Thu 24 Dec'; }); __t.st.screen = 'money'; __t.st.sheet = null; __t.render(); }", ids)
    page.wait_for_timeout(300)
    # screens review (27 Dec) replaces D11's tick boxes: each claim is a row with its own Confirm
    ok(f'{len(E("__t.sayingPaid()"))} to confirm' in page.inner_text('#view') and len(E("__t.sayingPaid()")) >= 3, "every claim is counted")
    confirm_pay(page, ids[0]); confirm_pay(page, ids[2])
    ok(E("ids => ids.map(i => __t.st.dep[i])", ids) == ['paid', 'said', 'paid'], "Confirm marks only that person as paid")
    ok(page.locator('text=mark all as paid').count() == 0 and page.locator('text=Mark all').count() == 0, "D11: there's no mark all as paid")

    # D7: friends never see the organiser's budget
    E("__t.ACT.pTimeTo(3)"); page.wait_for_timeout(300)
    E("() => { __t.st.d.hi = 100; __t.st.screen = 'plan'; __t.st.sheet = null; __t.render(); }"); page.wait_for_timeout(300)
    t = page.inner_text('#view')
    ok(not re.search(r'budget|over Sam', t, re.I), "D7: the friend's plan says nothing about the organiser's budget")
    page.goto(page.url); page.wait_for_timeout(800)

    # D5 and D4: telling friends, and the guest of honour's note
    E("() => { __t.st.honMode = 'all'; __t.st.honSees = 'dates'; __t.st.honNote = 'Bring your passport.'; }")
    E("__t.st.screen = 'invite'; __t.render()"); page.wait_for_timeout(300)
    page.click('#view [data-sheet="honNoteS"]'); page.wait_for_timeout(200); ok(page.locator('#honNote').count() == 1, "D4: Invite has an optional note for the guest of honour")
    E("__t.ACT.timeTo(6)"); page.wait_for_timeout(300)
    E("() => { __t.st.honMode = 'all'; __t.st.honSees = 'dates'; __t.st.asHon = true; __t.st.viewAs = 'back'; __t.st.screen = 'plan'; __t.render(); }"); page.wait_for_timeout(300)
    t = page.inner_text('#view')
    ok('each day’s plan as it comes' in t, f"D3: on the trip, a whole surprise opens day by day ({t[:200]!r})")
    E("() => { __t.st.asHon = false; __t.st.viewAs = 'back'; }")
    page.goto(page.url); page.wait_for_timeout(800)

    # test sheet 28: never "9 of 8" in the kitty
    E("__t.ACT.timeTo(6)"); page.wait_for_timeout(400)
    E("__t.st.screen = 'kitty'; __t.render()") if E("!!__t.R.kitty") else None
    page.wait_for_timeout(300)
    bad = [m for m in re.findall(r'(\d+) of (\d+)', page.inner_text('#view')) if int(m[0]) > int(m[1])]
    ok(not bad, f"test sheet 28: no kitty spend shared by more than are in it ({bad})")
    page.goto(page.url); page.wait_for_timeout(800)

    # D9 and test sheet 31: Krakow, a stag who doesn't drink and a wheelchair user
    build(page, "Stag do for Sam in Krakow, 8 of us, May 2027, 2 nights, £300 each. Sam doesn't drink. One of us uses a wheelchair.")
    sch = json.loads(E(SCHED)); names = [x[1] for d in sch for x in d[1]]
    ok(E("__t.st.d.vibe") != 'night', f"D9: no Big Night vibe for a stag who doesn't drink ({E('__t.st.d.vibe')})")
    ok(any('Comedy or live show' in n for n in names), f"D9: the evening gets something that isn't about drinking ({names})")
    ok(not any(re.search(r'Mound|steps|steep', n, re.I) for n in names), f"D9: no steep sights when someone needs step-free ({names})")
    t = page.inner_text('#view')
    ok('Sam doesn’t drink: no bars or boozy activities' in t and 'Step-free: we leave out steep paths, steps and small boats' in t, "D9: both are said on the plan")
    page.goto(page.url); page.wait_for_timeout(800)

    build(page, "Stag do for Tom in Budapest, 10 of us, May 2027, 3 nights, £400 each. Ruin bars and a thermal bath.")
    sch = json.loads(E(SCHED))
    rb = [(x[0], d[0]) for d in sch for x in d[1] if 'Ruin bar' in x[1]]
    ok(rb and all(t and int(t.split(':')[0]) >= 19 for t, _ in rb), f"test sheet 31: ruin bars are an evening thing ({rb})")

    ok(not errs, f"no page errors ({errs[:3]})")
    browser.close()

print(f"\n{len(fails)} failed" if fails else "\nAll passed")
sys.exit(1 if fails else 0)
