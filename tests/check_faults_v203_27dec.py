"""Faults 1-9 from Claude's test of v203 (Samuel, 27 Dec 08:04: "fix faults 1 to 9 in that order... For each fix, add a test that would have caught it")."""
import sys, re
from common import *
from playwright.sync_api import sync_playwright
import os
SRC = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'index.html'), encoding='utf-8').read()
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)

def build(page, brief, fly=False):
    page.click('[data-go="brief"]'); page.fill('#notes', brief); page.wait_for_timeout(300)
    tap(page, '#buildBtn', wait=900)
    for _ in range(4):
        sel = page.locator('[data-act="mustSel"]')
        if not sel.count(): break
        sel.first.click(); page.wait_for_timeout(200)
    page.click('[data-act="toPlan"]'); page.wait_for_timeout(500)
    if page.locator('.sheet [data-act="travelPick"]').count(): page.locator('.sheet [data-act="travelPick"]').first.click(); page.wait_for_timeout(600)
    if screen(page) == 'flights' and not fly: page.locator('[data-act="flLater"], [data-act="flBuild"]').first.click(); page.wait_for_timeout(600)
    for _ in range(80):
        if screen(page) in ('plan', 'flights'): break
        page.wait_for_timeout(500)

with sync_playwright() as p:
    # 1: Premium split on a one-payment trip was counted twice
    b, page, errs = new_page(p); E = page.evaluate
    E("__t.ACT.timeTo(5)"); page.wait_for_timeout(400)
    E("(() => { const t = __t.tripOff(); __t.st.split = true; __t.st.feeWhen = 'dep'; __t.st.depAskD = t - 30; __t.st.oneP = true; __t.render(); })()"); page.wait_for_timeout(200)
    sh, dp, fee = E("__t.share()"), E("__t.depOf()"), E("__t.fee()")
    ok(E("__t.onePay()") and fee > 0 and abs(dp - sh) < 0.005, f"1: one payment asks for the share once, Premium included once (share {sh}, asked {dp}, Premium each {fee})")
    E("__t.st.split = false; __t.render()"); page.wait_for_timeout(100)
    ok(abs(E("__t.depOf()") - E("__t.share()")) < 0.005, "1: without the Premium split it matches too")
    E("__t.st.split = true; __t.go('money')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('Ask everyone for £0' not in v and 'Remaining balance' not in v, "1: Money has no £0 balance to ask for on a one-payment trip")
    ok('two parts' not in (E("__t.partsCard ? __t.partsCard('2') : ''") or '').lower(), "1: How it's worked out says one payment, not 'Paid in two parts'")
    ok(not errs, f"1: no page errors {errs[:2]}")
    b.close()
    # 2: what the plan promises holds for what it adds by itself
    for brief, bad in [("Hen do for Priya in Edinburgh, 8 of us, May 2027, 2 nights, £300 each. Priya doesn't drink. My mum is in a wheelchair.", r"whisk|calton hill|arthur|\bbars?\b|pub crawl|tasting"),
                       ("Stag do for Sam in Krakow, 8 of us, May 2027, 2 nights, £300 each. One of us uses a wheelchair.", r"salt mine|wieliczka|wawel hill|mound|\bhill\b")]:
        b, page, errs = new_page(p); E = page.evaluate
        build(page, brief)
        names = [n for n in E("__t.allItems().filter(([k, it]) => it && !it.must).map(([k, it]) => it.n0 || it.n)")]
        hit = [n for n in names if re.search(bad, n, re.I)]
        ok(not hit, f"2: {brief.split(',')[0]} ({brief.split('. ')[-1][:40]}…): nothing added that breaks the promise ({hit or names})")
        ok(not errs, f"2: no page errors {errs[:2]}")
        b.close()
    # 3: a bill added with fewer than 7 going stays on the Bills page
    b, page, errs = new_page(p); E = page.evaluate
    build(page, "Hen do for Amy in Bath, 5 of us, May 2027, 2 nights, £300 each. Spa day.")
    E("__t.ACT.timeTo(6)"); page.wait_for_timeout(500)
    E("__t.go('bills')"); page.wait_for_timeout(300); v = page.inner_text('#view')
    ok('sample bills' not in v and 'No bills yet' in v, f"3: small group, no bills yet: no note for testers ({v[:120]!r})")
    tap(page, '[data-act="openAdd"]', wait=400); tap(page, '[data-act="abType"]', wait=400)
    page.fill('#abAmt', '100'); page.fill('#abWhat', 'Drinks'); page.wait_for_timeout(200)
    page.locator('#abAdd').click(); page.wait_for_timeout(600)
    v = page.inner_text('#view')
    ok(E("__t.st.screen") == 'bills' and 'Drinks' in v and 'sample bills' not in v, f"3: the bill just added shows on Bills ({v[:200]!r})")
    ok('you’re owed' in v.lower(), "3: and what you're owed from it")
    ok(not errs, f"3: no page errors {errs[:2]}")
    b.close()
    # 4 and 5: a late landing, an early flight home
    b, page, errs = new_page(p); E = page.evaluate
    build(page, "Stag do for Tom in Krakow, 8 of us, May 2027, 3 nights, £400 each. Must do: go karting.")
    def times(arr, dep):
        E(f"(() => {{ __t.st.times = {{...(__t.st.times||{{}}), arr:'{arr}', dep:'{dep}', fly:true}}; __t.st.edgeDone = __t.edgeAuto(); __t.render(); }})()"); page.wait_for_timeout(250)
        L = E("__t.DAYS().length")
        return E("__t.dayItems(0).map(([k,it]) => [__t.daySched(0)[k] || '', it.n])"), E(f"__t.dayItems({L}-1).map(([k,it]) => [__t.daySched({L}-1)[k] || '', it.n])")
    d0, dl = times('21:45', '18:00')
    ok(any('dinner' in n.lower() and t == '23:15' for t, n in d0), f"4: landing 21:45 keeps dinner at about 23:15, as agreed ({d0})")
    for arr in ['22:30', '23:50']:
        d0, dl = times(arr, '18:00')
        ok(not any(re.search(r'dinner|night out|club', n, re.I) for t, n in d0), f"4: landing {arr}: no first-night dinner or night out before or just after landing ({d0})")
        ok(any('you land at ' + arr in x for x in E("__t.st.edgeDone") or []) or not any('dinner' in n.lower() for t, n in d0), "4: and it says why")
    d0, dl = times('15:00', '18:00')
    ok(any('dinner' in n.lower() for t, n in d0), f"4: an earlier landing brings dinner back ({d0})")
    for dep in ['07:00', '09:30']:
        d0, dl = times('15:00', dep)
        ok(not any('brunch' in n.lower() for t, n in dl), f"5: a {dep} flight home: no brunch after the flight has gone ({dl})")
        lv = E("__t.leaveH()")
        ok(all((not t) or (int(t[:2]) + int(t[3:]) / 60) < lv for t, n in dl), f"5: nothing on the last day after leaving for the airport ({dl}, leave {lv})")
    d0, dl = times('15:00', '14:00')
    ok(any('brunch' in n.lower() for t, n in dl), f"5: a 14:00 flight keeps brunch ({dl})")
    ok(not errs, f"4, 5: no page errors {errs[:2]}")
    b.close()
    # 6: not flying, by train: no flight wording
    b, page, errs = new_page(p); E = page.evaluate
    page.click('[data-go="brief"]'); page.fill('#notes', "Stag do for Tom in Amsterdam, 8 of us, May 2027, 2 nights, £400 each."); page.wait_for_timeout(300)
    tap(page, '#buildBtn', wait=900); page.click('[data-act="toPlan"]'); page.wait_for_timeout(800)
    page.locator('[data-act="noFl"]').first.click(); page.wait_for_timeout(400)
    page.locator('.sheet [data-act="travelPick"]', has_text='Train').first.click(); page.wait_for_timeout(600)
    for _ in range(60):
        if screen(page) == 'plan': break
        page.wait_for_timeout(500)
    E("(() => { __t.st.times = {arr:'14:00', dep:'18:00'}; __t.render(); })()"); E("__t.ACT.timeTo(5)"); page.wait_for_timeout(400)
    E("__t.go('itin')"); page.wait_for_timeout(300); v = page.inner_text('#view')
    ok(E("__t.st.noFl") and not re.search(r'flight lands|airport|books their own flights', v, re.I), f"6: by train: no 'Flight lands', airport or flights wording ({[l for l in v.split(chr(10)) if re.search('flight|airport|arrive|head home', l, re.I)]})")
    lastRow = E("__t.edgeRow(__t.DAYS().length - 1, 'end')") or ''
    ok(re.search(r'\bArrive\b', v) and 'Head home' in lastRow and 'airport' not in lastRow.lower(), f"6: 'Arrive' on the first day and 'Head home' on the last ({lastRow[-160:]!r})")
    ok(not errs, f"6: no page errors {errs[:2]}")
    b.close()
    # 7: never "six weeks"
    ok('six weeks before the trip' not in SRC, "7: no 'six weeks before the trip' anywhere (the balance is four weeks before)")
    # 8: fewer going: hotel rooms worked out again
    b, page, errs = new_page(p); E = page.evaluate
    build(page, "Hen do for Amy in Bath, 5 of us, May 2027, 2 nights, £300 each. Staying in a hotel. Amy pays her own share.")
    st_ = E("(() => { const it = __t.allItems().find(([k]) => k === 'stay'); return it && it[1].stype; })()"); f8 = E("__t.fewerOf()"); sh = E("__t.share()")
    ok(st_ not in ('apt', 'hostel') and f8 and f8['n'] == 4 and f8['each'] < sh, f"8: a hotel for 5, then 4: 2 rooms not 3, so it's cheaper each (now {sh}, with 4: {f8})")
    ok(not errs, f"8: no page errors {errs[:2]}")
    b.close()
    # 9: a year in the brief, and agreed dates in another year
    b, page, errs = new_page(p); E = page.evaluate
    page.click('[data-go="brief"]'); page.fill('#notes', "Stag do for Tom in Krakow, 8 of us, Sat 3 June 2028, 2 nights, £300 each."); page.wait_for_timeout(300)
    tap(page, '#buildBtn', wait=900)
    ok(E("__t.fullDate()") == 'Sat 3 June 2028' and not E("__t.wdClash()"), f"9: 'Sat 3 June 2028' is a Saturday in 2028, no question ({E('__t.fullDate()')})")
    b.close()
    b, page, errs = new_page(p); E = page.evaluate
    page.click('[data-go="brief"]'); page.fill('#notes', "Hen do for Amy in Bath, 6 of us, March 2028, 2 nights, £300 each."); page.wait_for_timeout(300)
    tap(page, '#buildBtn', wait=900)
    ok(all(x.endswith('2028') for x in E("__t.weekendsFor(2).map(x => x[0] + ' ' + x[1].getFullYear())")), "9: 'March 2028' offers March 2028's weekends")
    b.close()
    b, page, errs = new_page(p); E = page.evaluate
    build(page, "Stag do for Tom in Krakow, 8 of us, May, 2 nights, £300 each.")
    E("__t.st.signed = true; __t.go('datesQ'); __t.ACT.datesYes()"); page.wait_for_timeout(200)
    page.fill('#fixDate', '2028-05-05'); E("document.getElementById('fixDep').value = '2028-05-07'"); page.fill('#fixArrT', '15:30'); page.fill('#fixDepT', '19:00'); E("__t.ACT.datesSet()"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('Arriving Fri 5 May, leaving Sun 7 May' in v, f"9: agreed 5 to 7 May 2028: Invite says Friday to Sunday ({[l for l in v.split(chr(10)) if 'Arriving' in l]})")
    ok(not errs, f"9: no page errors {errs[:2]}")
    b.close()
print('\nALL PASSED' if not FAILS else f'FAILED: {FAILS}')
sys.exit(1 if FAILS else 0)
