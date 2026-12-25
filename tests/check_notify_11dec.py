"""App notifications (Samuel, 11 Dec): the prompt after the first share says what it does, "Yes" asks the phone
(window.hurrahPush in the app; faked here), the account menu has a Notifications line on a real do, and the
day-before deposit reminder gets the right date and only the people who haven't paid. Run from the repo root."""
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

FAKE = """window.__rem = []; window.__asked = 0; window.hurrahPush = { enable: async () => { window.__asked++; return window.__allow !== false; }, depReminder: info => window.__rem.push(info) };"""

with sync_playwright() as p:
    b, page, errs = new_page(p)
    # the prototype (no window.hurrahPush): the prompt after sharing, honest wording
    page.evaluate("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    page.evaluate("__t.sheet('notif')"); page.wait_for_timeout(200)
    sh = page.inner_text('.sheet')
    ok('Want a notification when friends answer?' in sh and 'deposits are due' in sh and 'email you instead' not in sh, "The prompt says what it does, with no promise of emails")
    tap(page, '.sheet [data-act="notif"][data-arg="no"]', wait=250)
    ok('turn them on from the account menu' in page.inner_text('.toast'), "Not now: says where to turn them on")

    # the app: Yes asks the phone
    page.add_init_script(FAKE); page.evaluate(FAKE)
    page.evaluate("__t.st.notif = null; __t.sheet('notif')"); page.wait_for_timeout(200)
    tap(page, '.sheet [data-act="notif"][data-arg="yes"]', wait=400)
    ok(page.evaluate("window.__asked") == 1 and page.evaluate("__t.st.notif") == 'yes', "Yes asks the phone's permission once, and is kept")
    page.evaluate("window.__allow = false; __t.st.notif = null; __t.sheet('notif')"); page.wait_for_timeout(200)
    tap(page, '.sheet [data-act="notif"][data-arg="yes"]', wait=400)
    ok(page.evaluate("__t.st.notif") == 'no' and "phone’s settings" in page.inner_text('.toast'), "If the phone says no: off, and it says where to turn them on")
    page.evaluate("window.__allow = true")

    # a real do, locked: the account menu line and the deposit reminder
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(300)
    page.evaluate("""(() => { const w = __t.st.date; __t.st.members = [
      {id:'m1', name:'Chris Evans', rsvp:'yes', answers:{weeks:{[w]:'yes'}}},
      {id:'m2', name:'Dave', rsvp:'yes', answers:{weeks:{[w]:'yes'}}}]; __t.st.lockedGoing = null; __t.st.notif = 'yes'; __t.st.dep = {}; __t.st.balReq = false; __t.render(); })()""")
    page.wait_for_timeout(200)
    info = page.evaluate("__t.depRemInfo()")
    names = sorted(info['names']) if info else []
    due = page.evaluate("(() => { const [y,m,d] = __t.depRemInfo().due.split('-').map(Number); const t = new Date(y, m-1, d); return ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'][t.getDay()] + ' ' + t.getDate() + ' ' + ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][t.getMonth()]; })()")
    ok(f"due {due}" in page.evaluate("__t.remindMsg('deposit')"), f"The reminder's date is the deposit's due date in the app's own messages ({due})")
    page.evaluate("(() => { const ids = __t.goingIds().filter(i => i !== 'SB' && i !== 'TS' && __t.memAt(i)); __t.st.dep[ids[0]] = 'paid'; __t.render(); })()"); page.wait_for_timeout(200)
    ok(len(page.evaluate("__t.depRemInfo()")['names']) == 1 and len(page.evaluate("window.__rem")) >= 1, "Marking one paid: the reminder lists one, and the app is told")
    page.evaluate("__t.st.notif = 'no'; __t.render()"); page.wait_for_timeout(150)
    ok(page.evaluate("__t.depRemInfo()") is None and page.evaluate("window.__rem[window.__rem.length - 1]") is None, "Notifications off: no reminder (cancelled)")
    page.evaluate("__t.st.notif = 'yes'; __t.sheet('acct')"); page.wait_for_timeout(250)
    ok('When friends answer, and deposit reminders' in page.inner_text('.sheet') and 'On' in page.inner_text('.sheet'), "Account menu: the Notifications line, On")
    ok(not errs, f"No page errors: {errs}")
    b.close()

    # the prototype's own sample do never schedules anything (no window.hurrahPush, not a real do)
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(4); __t.st.notif = 'yes'; __t.render()"); page.wait_for_timeout(200)
    ok(page.evaluate("typeof window.hurrahPush") == 'undefined' and 'When friends answer' not in page.evaluate("(__t.sheet('acct'), document.querySelector('.sheet').innerText)"), "Prototype: no app notification hooks or menu line")
    b.close()

print("\nFAILED:" if fails else "\nAll passed", fails if fails else "")
