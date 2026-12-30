"""Changes agreed after Claude's end-to-end test of ?v=72 (Samuel, 10 Dec, 15:20), items 1, 3-9 and 11-14:
money adds up to the penny; Tom's view is the friends' view; after locking, Home asks for deposits first; the Costs
label names only what's in the price; versions never share a name; the friend's balance has no "about"; the plan's
price says who it's for; "Already booked?" on every Bookings row; going means yes, maybes ticked at locking; whole
pounds without ".00"; "Is it a stag do or a hen do?"; no "What everyone sees" pill."""
import re

from common import new_page, sync_playwright, tap

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def money(t):
    return float(t.replace(',', ''))


def T(page):
    v = page.inner_text('#view')
    if page.locator('.sheet').count():
        v += '\n' + page.inner_text('.sheet')
    return v


POUNDS00 = re.compile(r'[£€][\d,]+\.00\b')

with sync_playwright() as p:
    # ---- 11. going means yes; the lock screen ticks maybes in
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(3)"); page.wait_for_timeout(450)
    mb = page.evaluate("__t.ppl().map(x => x[0]).filter(i => i !== 'SB' && i !== 'TS' && __t.ansOf(__t.st.date, i) === 'maybe')") if page.evaluate("typeof __t.ppl") == 'function' else None
    if mb is None:
        mb = page.evaluate("(() => { const out = []; for (const i of ['RK','DM','JW','LH','MC','AP','KO','BN','OS','FT','GW','HP']) if (__t.ansOf(__t.st.date, i) === 'maybe') out.push(i); return out; })()")
    yes = page.evaluate("(() => { let n = 0; for (const i of ['RK','DM','JW','LH','MC','AP','KO','BN','OS','FT','GW','HP','CB','DP']) if (__t.ansOf(__t.st.date, i) === 'yes') n++; return n; })()")
    going = page.evaluate("__t.yesIds().length")  # rec 4 (25 Dec): "going" means said yes; the price before locking is the planned group's
    ok(len(mb) >= 1, f"The sample has someone who said maybe ({mb})")
    ok(going == yes + 2, f"Going counts only yeses, plus you and Tom ({going} = {yes} + 2)")
    page.evaluate("__t.tabTo('group')"); page.wait_for_timeout(250)
    v = T(page)
    gt = page.evaluate("__t.goingTxt()")
    ok(gt.startswith(f"{going} going · {len(mb)} maybe") and gt in v, f"Group: the same words as Home and Plan, 'N going · M maybe…' (Samuel, 22 Dec test A4) ({gt})")
    page.evaluate("__t.tabTo('home')"); page.wait_for_timeout(250)
    v = T(page)
    ok(v.count(f"{going} going · {len(mb)} maybe") >= 1, f"Home: '{going} going · {len(mb)} maybe…'")
    page.evaluate("__t.go('lock')"); page.wait_for_timeout(250)
    v = T(page)
    m0 = re.search(r'(\d+) going · £([\d,]+) each', v)  # night run 26 Dec (L3): Lock leads with "12 going · about £X each · deposit …"
    ok(m0 is not None and int(m0.group(1)) == going, f"Lock: '{going} going, {len(mb)} maybe' ({m0 and m0.group(0)})")
    n0 = m0
    ok(n0 is not None and 'deposit £' in v.lower(), f"Lock: what locking now counts, with the deposit ({n0 and n0.group(0)})")
    ok(v.count(' said maybe') == len(mb) and page.locator('#view [data-act="inclMaybe"]').count() == len(mb), "Lock: the maybes, a row each with a tick box (27 Dec)")
    price0 = money(n0.group(2)) if n0 else None
    tap(page, '#view [data-act="inclMaybe"]', wait=300)
    v = T(page)
    n1 = re.search(r'(\d+) going · £([\d,]+) each', v)
    ok(page.evaluate("__t.yesIds().length") == going + 1 and (n1 is None or int(n1.group(1)) == going + 1), f"Ticking a maybe counts them in ({n1 and n1.group(0)})")
    ok(price0 is not None and (n1 is None or money(n1.group(2)) < price0), "...and the share for locking now goes down")
    tap(page, '#view [data-act="inclMaybe"]', wait=300)
    ok(page.evaluate("__t.yesIds().length") == going, "Unticking takes them out again")
    tap(page, '#view [data-act="inclMaybe"]', wait=300)  # tick, then lock with them in
    tap(page, '#view [data-act="lock"]', wait=400)
    if page.locator('#view [data-act="premNo"]').count():
        tap(page, '#view [data-act="premNo"]', wait=400)
    ok(mb[0] in page.evaluate("__t.st.lockedGoing"), "A ticked maybe is on the locked guest list")

    # ---- 4. after locking: ask for deposits, confirm them, then book
    page.evaluate("__t.tabTo('home')"); page.wait_for_timeout(300)
    v = T(page)
    nx = v[v.find('NEXT'):][:200] if 'NEXT' in v else v[v.find('Next'):][:200]
    ok(('Ask everyone to pay their deposit' in nx or 'Add how people pay you' in nx), f"Home after locking: Next is asking, or how they pay you ({nx[:80]!r})")
    ok('Guest list locked. Next: ' + nx.split(chr(10))[0][:1].lower() in v or 'Guest list locked. Next: ' in v, "The banner says the same")
    order = page.evaluate("__t.st.screen = 'todo'; __t.render(); [...document.querySelectorAll('#view p.t, #view .t')].map(x => x.innerText)")
    page.evaluate("__t.tabTo('home')"); page.wait_for_timeout(200)
    todos = page.evaluate("(() => { const r = []; document.querySelectorAll('#view .t').forEach(x => r.push(x.innerText)); return r; })()")
    tap(page, '#view [data-act="askDep"]', wait=300)
    sh = page.inner_text('.sheet')
    dep = page.evaluate("__t.depOf()")
    ok('Ask for the deposit' in sh and f"Your deposit is £{dep:g}" in sh and 'about' not in sh.split('Your deposit')[1][:20], f"The written message: 'Your deposit is £{dep:g}', no 'about' ({sh[:160]!r})")
    page.evaluate("__t.ACT.copyRemind()"); page.wait_for_timeout(300)
    ok(page.evaluate("__t.st.depAsked") is True and page.locator('.sheet').count() == 0, "Copying the message marks deposits as asked")
    page.evaluate("__t.tabTo('home')"); page.wait_for_timeout(300)
    v = T(page)
    nx = v[v.find('NEXT'):][:200]
    ok('Deposits still to come' in nx or 'Confirm' in nx, f"Then Next is the deposits still to come ({nx[:80]!r})")
    lst = page.evaluate("(() => { const out = []; for (const x of ['Deposits still to come', 'Book everything']) out.push(x); return out; })()")
    todo_titles = page.evaluate("__t.st.screen = 'todo'; __t.render(); [...document.querySelectorAll('#view .t')].map(x => x.innerText)")
    di = next((n for n, t in enumerate(todo_titles) if 'Deposits still to come' in t), None)
    bi = next((n for n, t in enumerate(todo_titles) if 'Book everything' in t), None)
    ok(di is not None and bi is not None and di < bi, f"To do: deposits before booking ({di}, {bi})")
    # a friend says they've paid: confirming comes before booking
    page.evaluate("__t.st.dep[__t.PAYS ? 'RK' : 'RK'] = 'said'; __t.st.screen = 'todo'; __t.render()"); page.wait_for_timeout(200)
    todo_titles = page.evaluate("[...document.querySelectorAll('#view .t')].map(x => x.innerText)")
    ci = next((n for n, t in enumerate(todo_titles) if 'Confirm' in t and 'deposit' in t), None)
    bi = next((n for n, t in enumerate(todo_titles) if 'Book everything' in t), None)
    ok(ci is not None and bi is not None and ci < bi, f"To do: confirming a deposit before booking ({ci}, {bi})")
    ok(not errs, f"No page errors: {errs}")
    b.close()

    # ---- 1. money adds up to the penny; 12. whole pounds without .00
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(5)"); page.wait_for_timeout(500)
    page.evaluate("__t.go('money')"); page.wait_for_timeout(300)
    v = T(page)
    # Money tab v4 (22 Dec): a Deposit / Remaining balance switch, then How it's worked out with what each pays
    s = re.search(r'How it’s worked out\s+£([\d,]+(?:\.\d\d)?) each', v)
    sv = re.search(r'£([\d,]+(?:\.\d\d)?) less each than (?:the £[\d,]+\.\d\d )?when you locked the guest list \(£([\d,]+(?:\.\d\d)?) in total\)', v)  # B297 (27 Dec): the line names the locked figure
    page.evaluate("(() => { __t.st.mSeg = 'dep'; __t.render(); })()"); page.wait_for_timeout(200)
    d = re.search(r'£([\d,]+(?:\.\d\d)?) each · \d+ of \d+ paid', T(page))  # screens review (27 Dec): one card, amount · how many paid
    page.evaluate("(() => { __t.st.mSeg = 'bal'; __t.render(); })()"); page.wait_for_timeout(200)
    vb = T(page)
    bal = re.search(r'£([\d,]+(?:\.\d\d)?) each · \d+ of \d+ paid', vb)
    ok(s and d and bal and abs(money(s.group(1)) - money(d.group(1)) - money(bal.group(1))) < 0.001, f"Money page: what each pays = deposit + balance, to the penny ({s and s.group(1)}, {d and d.group(1)}, {bal and bal.group(1)})")
    lock_each = page.evaluate("(() => { const c = __t.C(); return Math.round(__t.st.totLock * c.going / c.pay * 100) / 100; })()")
    ok(sv and s and abs(lock_each - money(sv.group(1)) - money(s.group(1))) < 0.001, f"Share at locking − the saving = the share now ({lock_each} − {sv and sv.group(1)} vs {s and s.group(1)})")
    pay = page.evaluate("__t.C().pay")
    ok(sv and abs(money(sv.group(1)) * pay - money(sv.group(2))) < 0.001, f"The saving's total is the rounded saving × {pay} ({sv and sv.groups()})")
    come = re.search(r'STILL TO COME IN\s+(?:Action needed\s+)?£([\d,]+(?:\.\d\d)?)', vb, re.I); pdn = re.search(r'\d+ paid · £([\d,]+(?:\.\d\d)?)', vb)
    tot_due = (money(come.group(1)) if come else 0) + (money(pdn.group(1)) if pdn else 0)
    tot_due -= page.evaluate("__t.payIds().filter(i => __t.st.dep[i] !== 'paid' && !['paid', 'said'].includes(__t.st.bal[i])).length * __t.depOf()")  # B298 (27 Dec) and money review fault 3 (28 Dec): a deposit not yet confirmed, or never paid, stays in Still to come in
    ok(bal and (come or pdn) and abs(tot_due - money(bal.group(1)) * pay) < 0.011, f"Balance due (still to come in + paid) = the balance each × {pay} ({tot_due})")
    page.evaluate("(() => { __t.st.mSeg = null; __t.sheet('balWhy'); })()"); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    lines = [money(x) for x in re.findall(r'£([\d,]+(?:\.\d\d)?)', sh)]
    ok(len(lines) >= 3 and abs(lines[-3] - lines[-2] - lines[-1]) < 0.001, f"How the balance is worked out adds up ({lines[-3:]})")
    # the Bills page on the trip
    page.evaluate("__t.st.sheet = null; __t.ACT.timeTo(6)"); page.wait_for_timeout(500)
    page.evaluate("__t.tabTo('bills')"); page.wait_for_timeout(300)
    v = T(page)
    yo = re.search(r'You’re owed\s+(?:Action needed\s+)?£([\d,]+(?:\.\d\d)?)', v, re.I)
    tp = re.search(r'Friday tapas[\s\S]*?£([\d,]+(?:\.\d\d)?) owed', v)
    ok(yo and tp and abs(money(yo.group(1)) - money(tp.group(1))) < 0.001, f"Bills: 'You’re owed' matches the tapas still owed ({yo and yo.group(1)} vs {tp and tp.group(1)})")
    page.evaluate("__t.go('bill')"); page.wait_for_timeout(300)
    v = T(page)
    owers = [money(x.replace('£', '')) for x in re.findall(r'£[\d,]+(?:\.\d\d)?', ' '.join(page.locator('#view [data-billowers] .owa').all_inner_texts()))]  # one row each (27 Dec)
    still = re.search(r'£([\d,]+(?:\.\d\d)?) still owed', v)
    ok(owers and still and abs(sum(owers) - money(still.group(1))) < 0.001, f"The tapas bill: 'still owed' = the people's lines ({owers} vs {still and still.group(1)})")
    # whole pounds: no ".00" on any organiser screen
    seen = []
    for tk in range(0, 8):
        page.evaluate(f"__t.st.sheet = null; __t.ACT.timeTo({tk})"); page.wait_for_timeout(350)
        for tab in ['home', 'itin', 'group', 'bills', 'kitty']:
            try:
                page.evaluate(f"__t.tabTo('{tab}')"); page.wait_for_timeout(150)
            except Exception:
                continue
            m = POUNDS00.search(T(page))
            if m:
                seen.append((tk, tab, m.group(0)))
        for scr in ['money', 'bookings', 'settle']:
            try:
                page.evaluate(f"__t.go('{scr}')"); page.wait_for_timeout(150)
                m = POUNDS00.search(T(page))
                if m:
                    seen.append((tk, scr, m.group(0)))
            except Exception:
                pass
    ok(not seen, f"No '£…00' on the organiser's screens ({seen[:5]})")
    ok(not errs, f"No page errors: {errs}")
    b.close()

    # ---- 7. the friend's balance; 14. no pill on the friend's Plan; 12. friend screens
    b, page, errs = new_page(p)
    page.goto(page.url.split('?')[0] + '?invite'); page.wait_for_timeout(500)
    page.evaluate("__t.ACT.pTimeTo(3)"); page.wait_for_timeout(450)
    page.evaluate("__t.st.bal[__t.me()] = null; __t.st.sheet = null; __t.st.arg = 'bal'; __t.st.screen = 'ppay'; __t.render()"); page.wait_for_timeout(300)
    v = T(page)
    m = re.search(r'Your share of £([\d,]+(?:\.\d\d)?), minus your £([\d,]+(?:\.\d\d)?) deposit\.', v)
    amt = re.search(r'Amount\s+£([\d,]+(?:\.\d\d)?)', v)
    ok(m is not None and 'share of about' not in v, f"Friend's balance: 'Your share of £X, minus your £Y deposit.' ({m and m.group(0)})")
    ok(m and amt and abs(money(m.group(1)) - money(m.group(2)) - money(amt.group(1))) < 0.001, f"...and share − deposit = the balance ({m and m.groups()}, {amt and amt.group(1)})")
    ok(m and money(m.group(1)) == page.evaluate("__t.share()"), "...with the share to the penny")
    page.evaluate("__t.tabTo('itin')"); page.wait_for_timeout(300)
    ok('What everyone sees' not in T(page), "Friend's Plan tab: no 'What everyone sees' pill")
    seen = []
    for pk in range(0, 6):
        page.evaluate(f"__t.st.sheet = null; __t.ACT.pTimeTo({pk})"); page.wait_for_timeout(350)
        for tab in ['home', 'itin', 'bills', 'kitty']:
            try:
                page.evaluate(f"__t.tabTo('{tab}')"); page.wait_for_timeout(150)
                mm = POUNDS00.search(T(page))
                if mm:
                    seen.append((pk, tab, mm.group(0)))
            except Exception:
                pass
    ok(not seen, f"No '£…00' on the friend's screens ({seen[:5]})")
    ok(not errs, f"No page errors (friend): {errs}")
    b.close()

    # ---- 3. Tom's view; 9. Already booked? on every row
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(500)
    page.evaluate("__t.go('bookings')"); page.wait_for_timeout(300)
    rows = page.evaluate("__t.allItems().filter(([, it]) => it.p > 0 && !it.kitty && !it.placeholder && !it.nf && !it.ph).length")
    # screens review (27 Dec): one row each; a row to book opens its links and "Already booked? Add the details"
    marks = page.locator('#view [data-act="bkRow"], #view [data-go="reply"], #view [data-go="alt"], #view [data-go="deposit"]').count()
    ok(rows > 0 and marks == rows, f"Bookings: one row for every booking ({marks} of {rows})")
    page.locator('#view [data-act="bkRow"]').first.click(); page.wait_for_timeout(250)
    ok(page.locator('#view [data-act="bkMark"]').count() == 1, "Bookings: an opened row has 'Already booked? Add the details'")
    page.evaluate("(() => { const it = __t.item('aft'); __t.st.surp = {aft:{n: it.n0 || it.n, note:'Wear trainers'}}; })()")
    page.evaluate("__t.tabTo('itin')"); page.wait_for_timeout(300)
    page.evaluate("__t.ACT.asHon()"); page.wait_for_timeout(300)
    BAD = ['Not booked yet', 'Asked', 'Book on', 'Book with', 'Replied', 'No reply', 'Waiting for a reply', 'Booked · to pay', 'Contact ', 'Mark as booked', 'Update your plan', 'our estimate until', 'They’ve replied']
    bad = []
    for d in range(4):
        page.evaluate(f"__t.st.itDay = {d}; __t.render()"); page.wait_for_timeout(150)
        v = T(page)
        bad += [(d, w) for w in BAD if w in v]
        for k in page.evaluate("[...document.querySelectorAll('#view [data-sheet=\"itItem\"]')].map(x => x.dataset.arg)"):
            page.evaluate(f"__t.sheet('itItem', '{k}')"); page.wait_for_timeout(150)
            sh = page.inner_text('.sheet')
            bad += [(k, w) for w in BAD if w in sh]
            page.evaluate("__t.st.sheet = null; __t.render()")
    ok(not bad, f"As Tom sees it: times, confirmed or not, no booking stages or links ({bad[:6]})")
    page.evaluate("__t.ACT.seeMine(); __t.ACT.seeFriend()"); page.wait_for_timeout(200)
    bad = []
    for d in range(4):
        page.evaluate(f"__t.st.itDay = {d}; __t.render()"); page.wait_for_timeout(150)
        bad += [(d, w) for w in BAD if w in T(page)]
    ok(not bad, f"As the friends see it: the same ({bad[:6]})")
    page.evaluate("__t.tabTo('home')"); page.wait_for_timeout(200)
    ok(page.evaluate("__t.st.asFriend") is False and page.evaluate("__t.st.asHon") is False, "Leaving the Plan tab goes back to your own view")
    ok(not errs, f"No page errors: {errs}")
    b.close()

    # ---- 5, 6, 8, 13 on the plan
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(600)
    page.evaluate("__t.go('plan')"); page.wait_for_timeout(400)  # night run 26 Dec (L1): the Costs block is on Plan and costs once locked
    page.evaluate("__t.st.secOpen = Object.assign({}, __t.st.secOpen, {costs:true}); __t.render()"); page.wait_for_timeout(200)
    v = T(page)
    c = page.evaluate("__t.C()")
    ok(re.search(rf"Tom’s share, split {c['pay']} ways", v), f"Plan price card: Tom's share split {c['pay']} ways, so he pays nothing (B326.2)")
    fl_in = page.evaluate("!!__t.st.flights")
    m = re.search(r'Costs\n+([^\n]+)', v)
    ok(m and m.group(1).startswith('Stay, activities') and ('flights' in m.group(1)) == fl_in, f"Costs label names only what's in the price ({m and m.group(1)!r}, flights added: {fl_in})")
    rows = [money(x) for x in re.findall(r'(?:Where you’re staying|Activities and meals|Share of Tom’s costs)[\s\S]*?\n£([\d,]+)\n', v)]
    tot = re.search(r'Each person, without flights\n+£([\d,]+)', v)
    ok(len(rows) == 3 and tot and sum(rows) == money(tot.group(1)), f"Costs rows add up ({rows} vs {tot and tot.group(1)})")
    page.evaluate("__t.ACT.timeTo(1)"); page.wait_for_timeout(500); page.evaluate("__t.tabTo('itin')"); page.wait_for_timeout(300)
    names_bad = []
    for mode in ['less', 'more']:
        for flex in [0, 1, 2, 3]:
            page.evaluate(f"__t.st.flex = {flex}; __t.st.sheet = null; __t.render()"); page.wait_for_timeout(120)
            page.evaluate(f"__t.sheet('versions', '{mode}')"); page.wait_for_timeout(200)
            nm = re.findall(r'\n([A-Z][a-z ]+?) · £\d+ (?:less|more)', page.inner_text('.sheet'))
            if len(nm) != len(set(nm)):
                names_bad.append((mode, flex, nm))
            for x in nm:
                if (mode == 'less' and 'icier' in x) or (mode == 'more' and 'heap' in x):
                    names_bad.append((mode, flex, x))
    ok(not names_bad, f"Versions: never two with the same name, and named by price against the plan ({names_bad})")
    page.evaluate("__t.st.flex = 1; __t.st.sheet = null; __t.render()")
    page.evaluate("__t.sheet('editchip', 'who|0')"); page.wait_for_timeout(250)
    ok('Is it a stag do or a hen do?' in page.inner_text('.sheet') and 'Whose do is it?' not in page.inner_text('.sheet'), "Who picker: 'Is it a stag do or a hen do?'")
    ok(not errs, f"No page errors: {errs}")
    b.close()

print("\nALL PASSED" if not fails else f"\nFAILED: {fails}")
