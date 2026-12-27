"""End to end test v177, recommendations 34, 36, 40 and 41 (25 Dec):
34 Bills: who owes you what is on the Bills page; "Remind all" leaves out people who say they've paid; a settled bill opens;
36 no question asked twice: the Skyscanner card doesn't ask the airport when it's shown; the flights card uses the times already given and drops the outbound flight once the trip has started;
40 one count of things everywhere (the stay isn't a thing);
41 after locking, the Plan tab has the small map and a way into Plan and costs."""
import sys, re
from common import *
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b, page, errs = new_page(p); E = page.evaluate
    # 41 and 40: the Plan tab after locking
    E("__t.ACT.timeTo(4)"); page.wait_for_timeout(400)
    E("__t.tabTo('itin')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok(page.locator('#view [data-mapprev]').count() == 1, "41: the small map is on the Plan tab after locking")
    ok(page.locator('#view [data-go="plan"]').count() >= 1 and 'Plan and costs' in v, "41: …and a way into Plan and costs")
    n = E("__t.thingsN()")
    m = re.search(r'(\d+) things over', v)
    ok(m and int(m.group(1)) == n, f"40: the Plan and costs row counts {n} things ({m and m.group(0)})")
    E("__t.go('plan')"); page.wait_for_timeout(300)
    v2 = page.inner_text('#view')
    m2 = re.search(r'(\d+) things', v2)
    ok(m2 and int(m2.group(1)) == n, f"40: the plan page says the same ({m2 and m2.group(0)})")
    # 36: the flights card on the trip
    E("__t.st.times = {arr:'14:30', dep:'18:00'}; __t.st.myFl = {}"); 
    h = E("__t.flCard()")
    ok('Landing about 14:30' in h and 'Add your outbound flight' not in h, "36: the flights card uses the arrival time already given")
    E("__t.ACT.timeTo(6)"); page.wait_for_timeout(300)
    E("__t.st.stage = 'trip'; __t.st.nowD = __t.tripOff() + 1")
    h = E("__t.flCard()")
    ok('Outbound' not in h and 'Return' in h, "36: on day 2 of the trip, no outbound flight row")
    b.close()

    # 34: Bills
    b, page, errs2 = new_page(p); E = page.evaluate; errs += errs2
    E("__t.ACT.timeTo(7)"); page.wait_for_timeout(400)
    E("__t.tabTo('bills')"); page.wait_for_timeout(300)
    rows = E("__t.owedRows().length")
    ok(rows == 0 or page.locator('#view [data-owedlist] .owr').count() == rows, f"34: each person who owes you is listed on Bills ({rows})")
    page.locator('#view button', has_text='Supermarket run').first.click(); page.wait_for_timeout(300)
    ok(page.locator('.sheet').count() == 1 and 'Settled' in page.inner_text('.sheet'), "34: tapping a settled bill opens it")
    E("__t.st.sheet = null; __t.go('bill')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    m = re.search(r'still owe you\s+£[\d,.]+\s+(\d+) (?:person|people)', v, re.I)  # screens review (27 Dec): one total, then each person with Remind
    ok(m is not None and page.locator('#view [data-billowers] [data-act="remindPay"], #view [data-billowers] [data-act="remindPerson"], #view [data-billowers] .owb.rm').count() >= 1, f"34: the bill shows who still owes, with a reminder ({m and m.group(0)})")
    E("(() => { const p = __t.PAYS().find(x => x.to === 'SB' && __t.setl(x.id) === 'open'); if (p) { __t.st.settle[p.id] = 'said'; } __t.render(); })()"); page.wait_for_timeout(200)
    v = page.inner_text('#view')
    ok(re.search(r'says (?:they’ve )?paid', v, re.I) and page.locator('#view [data-billowers] .owb.rm').count() == 0 and page.locator('#view [data-billowers] .owb.cf').count() >= 1, "34: someone who says they've paid gets Confirm, not a reminder")
    b.close()
    ok(not errs, f"no page errors {errs[:3]}")
print('\nALL PASSED' if not FAILS else f'FAILED: {FAILS}')
sys.exit(1 if FAILS else 0)
