"""v62 end-to-end test, batch 3 (Samuel, 9 Dec): 10 the guest of honour's share defaults to the group paying, one line to
change, never blocks "Build the plan"; 11 flights cheapest first, one line of explanation, the button in view without
scrolling; 16 Who, When and Budget under the brief open pickers; 18 the supplier reply's buttons fixed at the bottom;
19 the plan and costs use the supplier's price once they reply; 22 Add a bill on Home during the trip; 23 Settle up from
the last day; 24 "Your stag and hen dos" with "Start a new one"; 32 money still to settle, no "About" on final costs."""
import re

from common import new_page, sync_playwright, tap

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def in_view(page, sel):
    return page.evaluate(f"""(() => {{ const e = document.querySelector('{sel}'); if (!e) return false; const r = e.getBoundingClientRect(), v = document.getElementById('view').getBoundingClientRect(); return r.top >= v.top && r.bottom <= v.bottom + 1; }})()""")


with sync_playwright() as p:
    b, page, errs = new_page(p)
    # 16: pickers under the brief
    tap(page, '[data-go="brief"]')
    notes0 = page.evaluate("__t.st.notes")
    tap(page, '#view [data-act="ovEdit"][data-arg="who|0"]', wait=300)
    ok('Is it a stag do or a hen do?' in page.inner_text('.sheet') and '…' not in page.evaluate("__t.st.notes"), "Who opens a picker, nothing typed into the notes")
    tap(page, '.sheet [data-act="setTypeE"][data-arg="stag"]', wait=150)
    page.fill('#chipv', 'Tom'); page.wait_for_timeout(100)
    tap(page, '.sheet [data-act="nameSave"]', wait=300)
    ok(page.locator('.sheet').count() == 0 and 'Tom' in page.inner_text('#view'), f"...and saves to the brief ({page.inner_text('#view')[:160]!r})")
    ok(page.is_enabled('#buildBtn'), "Next works once a picker has a value")
    for k, want in [('when|0', None), ('budget|0', None)]:
        tap(page, f'#view [data-act="ovEdit"][data-arg="{k}"]', wait=300)
        ok(page.locator('.sheet').count() == 1, f"{k.split('|')[0].title()} opens a picker")
        page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(150)
    ok(page.evaluate("__t.st.notes") == notes0, "The notes are untouched")

    # 10: the guest of honour's share
    page.fill('#notes', "Tom's stag, 10 of us, Prague in June, 3 nights, about £400 each. Karting.")
    page.wait_for_timeout(300)
    tap(page, '#buildBtn', wait=900)
    if page.locator('[data-act="whereOk"]').count():
        tap(page, '[data-act="whereOk"]')
    v = page.inner_text('#view')
    ok('Who pays' not in v and 'The group covers Tom’s share' in v and page.locator('#view [data-act="honPay"]').count() == 1, "Tom's share: the group covers it, one line to change")
    ok('share' not in (re.search(r'Before we build:[^\n]*', v).group(0) if 'Before we build' in v else ''), "It never blocks Build the plan")
    tap(page, '#view [data-act="honPay"]', wait=250)
    ok('Tom pays his own share' in page.inner_text('#view') and page.evaluate("__t.st.honPays") is True, "Change: Tom pays his own")
    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

    # 11: flights
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.flStep = true; __t.st.fselPicked = false; __t.go('flights')"); page.wait_for_timeout(400)
    v = page.inner_text('#view')
    prices = [int(x) for x in re.findall(r'£(\d+)\nreturn', v)]
    ok(prices and prices == sorted(prices), f"Cheapest first ({prices})")
    sel = page.evaluate("(() => { const b = document.querySelector('#view [data-act=\"fsel\"]'); return b && b.getAttribute('style').includes('--violet'); })()")
    ok(sel, "The cheapest is the one picked, at the top")
    ok('This gives an estimated cost' not in v and v.count('Everyone books their own flights') == 1, "One line of explanation")
    ok(in_view(page, '#view [data-act="useFlight"]'), "Use this flight is in view without scrolling")
    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

    # 18 + 19: supplier replies
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(5)"); page.wait_for_timeout(400)
    k = page.evaluate("(() => { const e = Object.entries(__t.st.bk || {}).find(([k, b]) => b && b.e && ['reply','accepted','paid'].includes(b.s)); return e ? e[0] : null; })()")
    ok(k is not None, f"A supplier has replied at this stage ({k})")
    if k:
        page.evaluate(f"(() => {{ const b = __t.st.bk['{k}']; b.s = 'reply'; __t.render(); }})()"); page.wait_for_timeout(150)
        it = page.evaluate(f"(() => {{ const it = __t.item('{k}'); return {{p: it.p, est: it.pEst, q: !!it.quoted, ok: !!it.ok}}; }})()")
        ok(it['q'] and not it['ok'] and it['est'] is not None, f"After a reply the plan uses their price, marked quoted ({it})")
        f0 = page.evaluate("__t.totalFirm()"); t0 = page.evaluate("__t.total()")
        ok(abs((t0 - f0) - (it['p'] - it['est'])) < 0.01, "Costs include the quote; the money-back check waits for it to be accepted")
        page.evaluate(f"__t.go('reply', '{k}')") if False else page.evaluate(f"__t.st.arg = '{k}'; __t.go('reply')"); page.wait_for_timeout(300)
        page.evaluate(f"__t.st.arg = '{k}'; __t.render()"); page.wait_for_timeout(200)
        ok(in_view(page, '#view [data-sheet="sum"]') and in_view(page, '#view [data-go="alt"]'), "Reply: Accept, Ask a question and Try another always in view")
        ok('under our estimate' in page.inner_text('#view') or 'over our estimate' in page.inner_text('#view'), "Reply: still compares with our own estimate")
        page.evaluate("__t.tabTo('itin')"); page.wait_for_timeout(300)
        page.evaluate(f"(() => {{ const di = __t.allItems().find(x => x[0] === '{k}'); if (di) {{ __t.st.itDay = di[2]; __t.render(); }} }})()"); page.wait_for_timeout(200)
        page.evaluate(f"__t.sheet('itItem', '{k}')"); page.wait_for_timeout(250)
        ok(re.search(r'£[\d,]+\.\d\d', page.inner_text('.sheet')) is not None, "The item's page shows the supplier's price in pounds and pence (the Plan tab is one line per item, L2)")
        page.evaluate("__t.st.sheet = null; __t.render()")
    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

    # 22 + 23: on the trip
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(6)"); page.wait_for_timeout(400)
    ok(page.locator('#view [data-act="openAdd"]').count() == 1, "Organiser's Home on the trip: Add a bill")
    page.evaluate("__t.tabTo('bills')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok(page.locator('#view [data-go="settle"]').count() == 0 and re.search(r'Settle up opens on (the last day|\w{3} \d+ \w+)', v), "Day 2 of the trip: Settle up opens on the last day")
    page.evaluate("__t.st.tripD = __t.ND() - 1; __t.render()"); page.wait_for_timeout(200)
    ok(page.locator('#view [data-go="settle"]').count() == 1, "On the last day: Settle up")
    page.evaluate("__t.ACT.pTimeTo(4)"); page.wait_for_timeout(400)
    ok(page.locator('#view [data-act="openAdd"]').count() == 1 and 'Add a bill you paid' in page.inner_text('#view'), "Friend's Home on the trip: Add a bill you paid")
    # 32: after the trip
    page.evaluate("__t.ACT.pTimeTo(5)"); page.wait_for_timeout(400)
    v = page.inner_text('#view')
    owes = page.evaluate("__t.PAYS().some(p => (p.from === __t.me() || p.to === __t.me()))")
    if owes:
        ok('Money still to settle' in v and 'All done' not in v, "After the trip, with money owed: Money still to settle")
    ok(re.search(r'Your costs\n£[\d,]+\.\d\d final · \d+ went', v) is not None and 'About £' not in v.split('Your costs')[1][:40], "Final costs without About, and how many went (27 Dec)")
    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

    # 24: several stag and hen dos
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(400)
    name0 = page.evaluate("__t.st.d.name")
    page.evaluate("__t.sheet('acct')"); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    ok('Your stag and hen dos' in sh.replace('YOUR STAG AND HEN DOS', 'Your stag and hen dos') and 'Start a new one' in sh, "Account menu: Your stag and hen dos, with Start a new one")
    tap(page, '.sheet [data-act="doNew"]', wait=400)
    ok(page.evaluate("__t.st.screen") == 'brief' and page.evaluate("(__t.st.dos || []).length") == 1, "Start a new one: a fresh brief, the first one kept")
    page.fill('#notes', "Jess's hen, 8 of us, Bath in May, 2 nights."); page.wait_for_timeout(300)
    page.evaluate("__t.st.started = true; __t.st.d = __t.effD(); __t.sheet('acct')"); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    ok(f'{name0}’s' in sh, f"The first one is listed ({sh[:200]!r})")
    tap(page, '.sheet [data-act="doSwitch"][data-arg="0"]', wait=400)
    ok(page.evaluate("__t.st.d.name") == name0 and page.evaluate("(__t.st.dos || []).length") == 1, "Switching opens it, and keeps the new one in the list")
    page.evaluate("__t.sheet('restart', 'del')"); page.wait_for_timeout(250)
    tap(page, '.sheet [data-act="restart"]', wait=400)
    ok(page.evaluate("__t.st.d.name") == 'Jess' and page.evaluate("(__t.st.dos || []).length") == 0, "Deleting one opens the other")
    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

print(f"\n{len(fails)} failed" if fails else "\nALL PASS")
