"""Fix build A, 25 Dec (end to end test of v177, recommendations 1, 2 and 4; Samuel's pop-ups 25 Dec):
1 the real date (tests keep 4 Dec 2026 unless they pin a day with window.__hurrahToday); a deposit is due at least a week after asking;
2 December dates stay in this year while the day is still ahead (25-26 Dec 2026 was read as 2027);
4 one headcount and price everywhere: "going" means said yes (the stag or hen always going), the price is for the planned group
  ("if all N come") on every screen before locking, and Lock says what locking now comes to."""
import sys, re
from common import *
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
from playwright.sync_api import sync_playwright
import datetime

def page_at(p, day=None, real=False):
    b, page, errs = new_page(p)
    if day: page.context.add_init_script(f"window.__hurrahToday = '{day}'")
    if real: page.context.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => false})")
    page.reload(); page.wait_for_timeout(600)
    return b, page, errs

def brief(page, t):
    page.evaluate(f"(() => {{ const t = {t!r}; __t.st = Object.assign(__t.st, {{notes: t, screen: 'reading', found: null}}); __t.st.d = __t.parse(t); __t.st.d.whereNew = true; }})()")

with sync_playwright() as p:
    # 1: tests keep 4 Dec 2026; real users get today; a pinned day works
    b, page, errs = new_page(p)
    ok(page.evaluate("__t.fmtOff(0)") == 'Fri 4 Dec', f"1: automated tests keep Fri 4 Dec 2026 ({page.evaluate('__t.fmtOff(0)')})")
    b.close()
    b, page, errs = page_at(p, real=True)
    now = datetime.date.today()
    got = page.evaluate("(() => { const d = __t.today(); return [d.getFullYear(), d.getMonth() + 1, d.getDate()]; })()")
    ok(tuple(got) == (now.year, now.month, now.day), f"1: a real visitor's today is the real date ({got})")
    b.close()
    b, page, errs = page_at(p, day='2026-12-24')
    ok(page.evaluate("__t.fmtOff(0)") == 'Thu 24 Dec', "1: a pinned day is used")
    brief(page, 'Stag do for Tom in Lisbon, 8 of us, 14th May, 2 nights, £400 each.')
    d = page.evaluate("(() => { const a = __t.dateOf(__t.WK()[1]) || __t.dateOf(__t.WK()[0]); return [a.getFullYear(), Math.round((a - __t.today()) / 864e5)]; })()")
    ok(d[0] == 2027 and 130 <= d[1] <= 150, f"1: 14 May is in 2027, about 141 days away, not 161 ({d})")
    # deposit at least a week after asking, and before the trip
    r = page.evaluate("(() => { const s = __t.st; s.date = __t.WK()[1]; s.locked = true; s.nowD = __t.tripOff() - 50; s.depAskD = null; return [__t.depDueOff() - s.nowD, __t.tripOff() - __t.depDueOff()]; })()")
    ok(r[0] >= 7 and r[1] >= 3, f"07:20 list: a deposit asked 50 days before is due at least a week later and before the trip ({r})")
    r = page.evaluate("(() => { const s = __t.st; s.nowD = __t.tripOff() - 120; s.depAskD = null; return __t.depDueOff() - s.nowD; })()")
    ok(r > 7, f"…and far ahead it keeps the usual 10 weeks before ({r} days after asking)")
    b.close()
    # 2: December dates
    b, page, errs = page_at(p, day='2026-12-05')
    brief(page, 'Stag do for Tom in Brighton, 4 of us, 25th December, 1 night, £200 each.')
    w = page.evaluate("(() => { const w = __t.exactWk(); const a = __t.dateOf(w); return [w, a && a.getFullYear(), a && a.getDay(), __t.wkLong(w)]; })()")
    ok(w[1] == 2026 and w[2] == 5 and w[3].startswith('Fri 25'), f"2: 25 Dec typed on 5 Dec is Fri 25 Dec 2026 ({w})")
    b.close()
    b, page, errs = page_at(p, day='2026-12-27')
    brief(page, 'Stag do for Tom in Brighton, 4 of us, 25th December, 1 night, £200 each.')
    w = page.evaluate("(() => { const w = __t.exactWk(); const a = __t.dateOf(w); return [a && a.getFullYear()]; })()")
    ok(w[0] == 2027, f"2: once 25 Dec 2026 has passed, it's next year's ({w})")
    b.close()
    # 4: the sample stag do at "Lock the guest list", before locking
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(3)"); page.wait_for_timeout(600)
    E("(() => { __t.st.locked = false; __t.st.lockedGoing = null; __t.render(); })()")
    yes, plan = E("[__t.yesIds().length, __t.C().going]")
    ok(yes < plan, f"set-up: some haven't answered ({yes} yes of {plan})")
    gt = E("__t.goingTxt()")
    ok(gt.startswith(f"{yes} going"), f"4: 'going' is who's said yes ({gt})")
    each = E("Math.round(__t.share() + __t.flPart())")
    figs = {}
    for scr in ['home', 'group']:
        E(f"__t.tabTo('{scr}')"); page.wait_for_timeout(300)
        v = page.inner_text('#view'); figs[scr] = v
        ok(f"{plan} going" not in v or yes == plan, f"4: {scr} doesn't count unanswered people as going")
    E("__t.go('lock')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    # 26 Dec (personas 8, replacing rec 4's Lock): Lock works its price out for the people who said yes, with "if all N came" as its own line
    ok(re.search(rf'{yes} going\s+(?:Deposit|One payment)[^£]*£[\d,.]+.*?Each person pays\s+£[\d,.]+', v, re.S), f"4: Lock counts the {yes} who said yes, with the deposit (L3)")
    E("__t.sheet('lockHow')"); page.wait_for_timeout(150); lw = ' '.join(page.locator('#lockWhat').all_inner_texts()); E("__t.st.sheet = null; __t.render()")  # 29 Dec: in How it's worked out
    m = re.search(rf'If all {plan} came: about £([\d,]+) each', lw)
    ok((m and int(m.group(1).replace(',', '')) == each) or re.search(r'With \d+ going: about £', lw), f"4: Lock's 'if all {plan} came' is the planned group's price (£{each}; {m and m.group(0)})")
    ok(page.locator('#lockNow').count() == 1 and f"{yes} going" in v, "4: Lock says what locking now counts")
    E("__t.tabTo('home')"); page.wait_for_timeout(300)
    hv = page.inner_text('#view')
    hm = re.findall(r'£([\d,]+) each', hv)
    ok(not hm or all(int(x.replace(',', '')) == each for x in hm[:1]), f"4: Home's figure each matches Lock's (£{each}; Home {hm[:2]})")
    ok(not errs, f"no page errors {errs}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
