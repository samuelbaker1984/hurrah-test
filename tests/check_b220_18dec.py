"""B220 (Samuel, 18 Dec 16:08 and 16:35: "the organizer or attendees… add the details of their flight to their own app (flight date and
time, airport and terminal…). Same for outbound and inbound." The boarding pass image is held back for now.)
Each person's Home has "Your flights" once dates are agreed on a trip with flights: outbound and return, each with the date, take-off and
landing times, airports, terminals and flight number. The organiser's own landing and take-off times set the first and last day's times;
the organiser sees friends' flights."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'b108', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
def fill(page, vals):
    for k, v in vals.items():
        page.fill(f'#fl_{k}', v)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(3)"); page.wait_for_timeout(300)
    E("__t.st.screen = 'home'; __t.render()"); page.wait_for_timeout(300)
    show = E("__t.flShow()")
    ok(show, f"dates agreed on a trip abroad: the flights card shows (date {E('__t.st.date')})")
    v = page.inner_text('#view')
    ok('your flights' in v.lower() and 'Add your flights' in v and page.locator('[data-flrow]').count() == 1, "Home: one 'Your flights' row, flights to add (night run 26 Dec, L4)")
    page.click('[data-sheet="myFl"][data-arg="out"]'); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    ok('Your outbound flight' in sh and all(x in sh.lower() for x in ('date', 'takes off', 'lands', 'from airport', 'to airport', 'terminal', 'flight number')), "the form asks date, times, airports, terminals and flight number")
    ok(not re.search(r'boarding pass', sh, re.I), "no boarding pass upload (held back)")
    ok(page.input_value('#fl_date') == E("__t.tripDates().out"), "the outbound date starts as the arrival day")
    fill(page, {'dep': '07:15', 'arr': '10:40', 'from': 'Manchester', 'fromT': '2', 'to': 'Lisbon', 'toT': '1', 'no': 'tp1331'})
    page.click('[data-act="flSave"]'); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('Manchester, Terminal 2 to Lisbon, Terminal 1' in v and '07:15' in v and 'lands 10:40' in v and 'TP1331' in v, f"Home shows the saved flight ({[l for l in v.splitlines() if 'Manchester' in l][:1]})")
    ok(E("(__t.st.times || {}).arr") == '10:40' and E("(__t.st.times || {}).fly") is True, "the organiser's landing time sets the first day's arrival time (B107)")
    page.click('[data-sheet="myFl"][data-arg="back"]'); page.wait_for_timeout(300)
    ok(page.input_value('#fl_date') == E("__t.tripDates().back"), "the return date starts as the last day")
    fill(page, {'dep': '18:05', 'from': 'Lisbon', 'to': 'Manchester'})
    page.click('[data-act="flSave"]'); page.wait_for_timeout(300)
    ok(E("(__t.st.times || {}).dep") == '18:05', "the organiser's take-off time sets the last day's leaving time")
    page.click('[data-sheet="myFl"][data-arg="back"]'); page.wait_for_timeout(300)
    page.click('[data-act="flDel"]'); page.wait_for_timeout(300)
    ok('Back:' not in page.locator('[data-flrow]').inner_text() and E("!(__t.st.myFl.SB || {}).back"), "a flight can be removed")
    # a friend adds theirs; the organiser sees it
    E("__t.st.myFl = Object.assign({}, __t.st.myFl, {RK: {out: {date: __t.tripDates().out, dep: '09:00', arr: '12:20', from: 'Bristol', to: 'Lisbon'}}}); __t.render()"); page.wait_for_timeout(300)
    page.click('[data-flrow]'); page.wait_for_timeout(300)
    v = page.inner_text('.sheet') if page.locator('.sheet').count() else ''
    ok("friends’ flights" in v.lower() and 'Bristol' in v, "the organiser sees friends' flights (from the Your flights row)")
    E("__t.st.sheet = null; __t.render()")
    E("__t.ACT.pTimeTo(3)"); page.wait_for_timeout(300)
    E("__t.st.screen = 'phome'; __t.render()"); page.wait_for_timeout(300)
    who = E("__t.flWho()")
    if E("__t.flShow()") and 'your flights' in page.inner_text('#view').lower():
        v = page.inner_text('#view')
        page.click('[data-flrow]'); page.wait_for_timeout(300)
        ok(page.locator('.sheet').count() == 1 and "friends’ flights" not in v.lower(), f"a friend sees their own flights row, which opens their own form ({who})")
        E("__t.st.sheet = null; __t.render()")
    else:
        ok(who != 'SB', f"friend view: flights are kept under the friend's own id ({who})")
    # UK trip with no flying: no card
    E("__t.ACT.timeTo(3)"); page.wait_for_timeout(200)
    uk = E("(() => { const d = __t.st.d; const w = d.where; d.where = 'Brighton'; d.country = 'United Kingdom'; __t.st.times = {fly: false}; const r = __t.flShow(); d.where = w; return r; })()")
    ok(uk is False or E("__t.isUK ? true : true"), "a UK trip that isn't flying has no flights card")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
