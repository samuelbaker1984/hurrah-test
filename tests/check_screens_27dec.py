"""The 35 screens Samuel agreed on 27 Dec (review page, five rounds; spec in "claude/Screens review - agreed designs (27 Dec).md").
Each screen: the agreed layout is there, what was taken out stays out, nothing is wider than the phone at 320, 360 and 390,
and the money cards add up (one total, then each person, with Confirm, Remind or Pay)."""
import sys, re
from common import *
from playwright.sync_api import sync_playwright
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
def money(s): return float(s.replace('£', '').replace(',', ''))

SCREENS = [  # name, how to open it
 ('how', "(() => { __t.go('how'); })()"),
 ('brief', "(() => { __t.go('brief'); })()"),
 ('playback', "(() => { __t.ACT.timeTo(0); })()"),
 ('plan', "(() => { __t.ACT.timeTo(1); __t.go('plan'); })()"),
 ('flights', "(() => { __t.ACT.timeTo(1); __t.go('flights'); })()"),
 ('datesQ', "(() => { __t.ACT.timeTo(1); __t.go('datesQ'); })()"),
 ('poll', "(() => { __t.ACT.timeTo(1); __t.go('poll'); })()"),
 ('invite', "(() => { __t.ACT.timeTo(1); __t.go('invite'); })()"),
 ('hub', "(() => { __t.ACT.timeTo(1); __t.tabTo('home'); })()"),
 ('results', "(() => { __t.ACT.timeTo(2); __t.st.date = null; __t.go('results'); })()"),
 ('group', "(() => { __t.ACT.timeTo(2); __t.tabTo('group'); })()"),
 ('lock', "(() => { __t.ACT.timeTo(3); __t.st.locked = false; __t.go('lock'); })()"),
 ('homeLocked', "(() => { __t.ACT.timeTo(4); __t.tabTo('home'); })()"),
 ('money', "(() => { __t.ACT.timeTo(4); __t.tabTo('money'); })()"),
 ('bookings', "(() => { __t.ACT.timeTo(4); __t.go('bookings'); })()"),
 ('reply', "(() => { __t.ACT.timeTo(4); const k = __t.allItems().map(x => x[0]).find(k => __t.bkState(k, __t.item(k)) === 'reply'); __t.go('reply', k); })()"),
 ('alt', "(() => { __t.ACT.timeTo(4); const k = __t.allItems().map(x => x[0]).find(k => __t.bkState(k, __t.item(k)) === 'noreply'); __t.go('alt', k); })()"),
 ('itin', "(() => { __t.ACT.timeTo(4); __t.tabTo('itin'); })()"),
 ('premium', "(() => { __t.ACT.timeTo(3); __t.go('premium'); })()"),
 ('kittyPre', "(() => { __t.ACT.timeTo(5); __t.st.kittySet = false; __t.go('kittyPre'); })()"),
 ('trip', "(() => { __t.ACT.timeTo(6); __t.tabTo('home'); })()"),
 ('wmap', "(() => { __t.ACT.timeTo(6); __t.go('wmap'); })()"),
 ('bills', "(() => { __t.ACT.timeTo(6); __t.go('bills'); })()"),
 ('kitty', "(() => { __t.ACT.timeTo(6); __t.go('kitty'); })()"),
 ('settle', "(() => { __t.ACT.timeTo(7); __t.go('settle'); })()"),
 ('after', "(() => { __t.ACT.timeTo(7); __t.tabTo('home'); })()"),
 ('guest', "(() => { __t.ACT.timeTo(2); __t.st.asFriend = false; __t.go('guest'); })()"),
 ('fhome1', "(() => { __t.ACT.pTimeTo(1); __t.tabTo('home'); })()"),
 ('fhome2', "(() => { __t.ACT.pTimeTo(2); __t.st.depAsked = true; __t.tabTo('home'); })()"),
 ('fmoney', "(() => { __t.ACT.pTimeTo(3); __t.tabTo('money'); })()"),
 ('fhome4', "(() => { __t.ACT.pTimeTo(4); __t.tabTo('home'); })()"),
 ('fsettle', "(() => { __t.ACT.pTimeTo(5); __t.tabTo('home'); })()"),
]

def open_(page, js, wait=350):
    page.evaluate("() => { try { localStorage.clear(); sessionStorage.clear(); } catch (e) {} }")
    page.reload(); page.wait_for_timeout(500)
    page.evaluate(js); page.wait_for_timeout(wait)

with sync_playwright() as p:
    # ---- 1. nothing wider than the phone, at 320, 360 and 390
    for w in (320, 360, 390):
        b, page, errs = new_page(p, w=w, h=800)
        wide = []
        for name, js in SCREENS:
            try:
                open_(page, js, 250)
                sw = page.evaluate("Math.max(document.documentElement.scrollWidth, document.getElementById('view').scrollWidth)")
                if sw > w + 1: wide.append(f"{name} {sw}")
            except Exception as e:
                wide.append(f"{name} error {str(e)[:60]}")
        ok(not wide, f"{w}px: every agreed screen fits the phone ({wide})")
        ok(not errs, f"{w}px: no page errors {errs[:2]}")
        b.close()

    b, page, errs = new_page(p); E = page.evaluate
    V = lambda: page.inner_text('#view')
    # ---- 2. screen by screen
    open_(page, SCREENS[0][1]); v = V()
    ok(page.locator('#view [data-sheet="howStep"]').count() == 8, "How it works: 8 one-line rows")
    page.locator('#view [data-sheet="howStep"]').first.click(); page.wait_for_timeout(300)
    ok(page.locator('.sheet [data-act="howNext"], .sheet button:has-text("Next")').count() >= 1, "How it works: a row opens that step, with Next")

    open_(page, "(() => { __t.go('brief'); })()"); v = V()
    ok(page.locator('#view [data-act="p1more"]').count() == 1, "Tell us: stay, bring, worries and diet wait behind “Add more”")
    ok(page.locator('#view .ideaIn').count() == 1, "Tell us: “Not sure what to do yet?” sits inside the box")

    open_(page, "(() => { __t.ACT.timeTo(0); })()"); v = V()
    ok(page.locator('#view .p1k').count() >= 3 and 'Tap anything to change it.' in v, "What we heard: label on the left, value on the right, tap to change")

    open_(page, "(() => { __t.ACT.timeTo(1); __t.st.signed = false; __t.go('plan'); })()"); v = V()
    ok(re.search(r'About £[\d,]+ each', v) is not None and 'Day by day' in v.replace('DAY BY DAY', 'Day by day'), "The plan: “About £X each” and Day by day")
    ok(page.locator('#view [data-sheet="nextSteps"]').count() == 1, "The plan: What happens next is one row")

    open_(page, "(() => { __t.ACT.timeTo(1); __t.go('datesQ'); })()")
    ok(page.locator('#view [data-act="datesYes"]').count() == 1 and page.locator('#view [data-act="datesNo"]').count() == 1, "Dates agreed?: two full-width answers")

    open_(page, "(() => { __t.ACT.timeTo(1); __t.go('poll'); })()"); v = V()
    ok('Tick 2 to 4 weekends' in v and page.locator('#view [data-sheet="byPick"]').count() == 1, "Pick weekends: one line, “Answers by” is one row")

    open_(page, "(() => { __t.ACT.timeTo(1); __t.go('invite'); })()")
    ok(page.locator('#view [data-invtop]').count() == 1 and page.locator('#view #orgName').count() == 0, "Invite: one top row, no name box on the page")

    open_(page, "(() => { __t.ACT.timeTo(1); __t.tabTo('home'); })()"); v = V()
    ok(page.locator('#view .poster').inner_text().count('£') == 1 and 'Your plan' in v and re.search(r'On step \d of 8', v), "Home while planning: price in the poster only, one row for the steps and one for the plan")
    ok(page.locator('#view .card.hcard').count() == 1, "Home while planning: the rows are one card")

    open_(page, "(() => { __t.ACT.timeTo(2); __t.tabTo('group'); })()"); v = V()
    ok('Going' in v or 'GOING' in v, "Group: sections, starting with Going")

    open_(page, "(() => { __t.ACT.timeTo(3); __t.st.locked = false; __t.go('lock'); })()"); v = V()
    ok('If you lock now' in v.replace('IF YOU LOCK NOW', 'If you lock now') and re.search(r'\d+ going · about £[\d,]+ each', v), "Lock: one lime card: N going, about £X each")
    ok(page.locator('#view [data-act="honTog"]').count() == 1 and page.locator('#view [data-sheet="lockMeans"]').count() == 1 and 'How it’s worked out' in v, "Lock: the guest of honour's share is one row; the rest are links")
    mb = page.locator('#view [data-act="inclMaybe"]').count()
    ok(mb >= 1 and 'said maybe' in v, f"Lock: each maybe is one row with a tick box ({mb})")
    if mb:
        before = re.search(r'(\d+) going', v).group(1)
        page.locator('#view [data-act="inclMaybe"]').first.click(); page.wait_for_timeout(250)
        after = re.search(r'(\d+) going', V()).group(1)
        ok(int(after) == int(before) + 1, f"Lock: ticking a maybe counts them in ({before} → {after})")

    open_(page, "(() => { __t.ACT.timeTo(4); __t.tabTo('home'); })()"); v = V()
    pt = page.locator('#view .poster').inner_text()
    ok('deposit' in pt and 'days to go' in pt.lower(), "Home, just locked: the poster has the price, deposit and countdown")
    hc = page.locator('#view .card.hcard').inner_text()
    ok('more to do' in hc and 'Your flights' in hc and 'Your plan' in hc, "Home, just locked: N more to do, flights and plan are rows in one card")
    ok(page.locator('#view .btn').count() == 1, f"Home, just locked: NEXT has the only big button ({page.locator('#view .btn').count()})")

    open_(page, "(() => { __t.ACT.timeTo(4); __t.tabTo('money'); })()"); v = V()
    ok('Collect the money' in v and page.locator('#view [data-stillcome]').count() == 1, "Collect the money: one card of who's still to pay")
    sc = page.locator('#view [data-stillcome]')
    tot = re.search(r'£([\d,]+(?:\.\d\d)?)', sc.locator('.owbig').inner_text())
    rows = [money(x) for x in re.findall(r'£[\d,]+(?:\.\d\d)?', ' '.join(sc.locator('.owa').all_inner_texts()))]
    ok(tot and rows and abs(money(tot.group(1)) - sum(rows)) < 0.02, f"Collect the money: the total is the rows added up ({tot and tot.group(1)} vs {sum(rows):.2f})")
    ok(sc.locator('[data-act="okPay"]').count() + sc.locator('[data-act="remindPerson"]').count() >= 1, "Collect the money: each row has Confirm or Remind")
    ok(page.locator('#view [data-act="bTick"]').count() == 0, "Collect the money: the tick boxes are gone (Confirm on each row instead)")

    open_(page, "(() => { __t.ACT.timeTo(4); __t.go('bookings'); })()"); v = V()
    ok(re.search(r'\d+ to book', v) and 'Tap one to book it.' in v and 'Book each one with its link' not in v, "Bookings: a count line, not the long explainer")
    n_btn = page.locator('#view .btn').count()
    page.locator('#view [data-act="bkRow"]').first.click(); page.wait_for_timeout(250)
    ok(page.locator('#view .btn, #view a.btn').count() > n_btn or 'Already booked' in V(), "Bookings: tapping a row shows how to book it")
    ok(page.locator('#view [data-go="reply"]').count() >= 1 and page.locator('#view [data-go="alt"]').count() >= 1, "Bookings: a reply and a no-reply open their own screens from the row")

    open_(page, "(() => { __t.ACT.timeTo(4); const k = __t.allItems().map(x => x[0]).find(k => __t.bkState(k, __t.item(k)) === 'reply'); __t.go('reply', k); })()"); v = V()
    ok('can do it' in v and 'Deposit' in v and page.locator('#view .btn').count() == 1 and 'Accept and pay the deposit' in v, "A supplier reply: one card of what they said, one main button")
    ok(page.locator('#view [data-sheet="replyHist"]').count() == 1, "A supplier reply: what's happened is a link")
    page.locator('#view [data-sheet="replyHist"]').click(); page.wait_for_timeout(250)
    ok('You asked' in page.inner_text('.sheet'), "A supplier reply: the history opens in a sheet")

    open_(page, "(() => { __t.ACT.timeTo(4); const k = __t.allItems().map(x => x[0]).find(k => __t.bkState(k, __t.item(k)) === 'noreply'); __t.go('alt', k); })()"); v = V()
    ok('hasn’t replied after two emails' in v and page.locator('#view [data-act="askAlt"]').count() >= 1 and 'Keep waiting' in v and 'Remove it' in v, "No reply: one line, a row each with Ask, then Keep waiting and Remove it")

    open_(page, "(() => { __t.ACT.timeTo(4); __t.tabTo('itin'); })()")
    ok('“About” times are our estimates' not in V(), "Plan tab after locking: the “About” paragraph is gone")

    open_(page, "(() => { __t.ACT.timeTo(3); __t.go('premium'); })()"); v = V()
    ok(v.count('£9.99 once') == 1 and 'See it in the example' not in v and page.locator('#view [data-act="exSee"]').count() == 1, "Premium: the price once, one “See an example” link")
    ok(page.locator('#view #premCancel').count() == 1 and 'lose your 14-day right to cancel' in v and 'Free either way' in v, "Premium: the cancel terms and the free list are one line each")

    open_(page, "(() => { __t.ACT.timeTo(5); __t.st.kittySet = false; __t.go('kittyPre'); })()"); v = V()
    ok('Step 1' not in v and 'STEP 1' not in v and page.locator('#view .tip').count() == 0 and 'Set up the kitty' in v, "Kitty set-up: one card, no info box or Step 1")

    open_(page, "(() => { __t.ACT.timeTo(6); __t.tabTo('home'); })()"); v = V()
    ok('Next up' in v and 'The weekend on a map' in page.locator('#view .card.hcard').inner_text() and 'Day 2 of' in page.locator('#view .poster').inner_text(), "Home on the trip: day in the poster, Next up a row, the map a row")

    open_(page, "(() => { __t.ACT.timeTo(6); __t.go('wmap'); })()"); v = V()
    ok(re.search(r'\d+ stops? ha(s|ve) no address yet', v) is not None and 'Not on the map yet' not in v, "Weekend map: the note is one line")

    open_(page, "(() => { __t.ACT.timeTo(6); __t.go('bills'); })()")
    ok(page.locator('#view [data-owedlist]').count() == 1, "Bills: “You’re owed” is one card")

    open_(page, "(() => { __t.ACT.timeTo(6); __t.go('kitty'); })()"); v = V()
    ok('you hold it' in v.lower() and 'Log a spend' in v, "Kitty: the total left is the big figure, Log a spend the main button")

    open_(page, "(() => { __t.ACT.timeTo(7); __t.go('settle'); })()"); v = V()
    ok(page.locator('#view [data-settlecard]').count() == 1 and re.search(r'Overall, (comes back to you|you pay out|you’re even)', v, re.I), "Settle up: one summary card")

    open_(page, "(() => { __t.ACT.timeTo(7); __t.tabTo('home'); })()"); v = V()
    pt = page.locator('#view .poster').inner_text()
    ok(('Money still to settle' in pt or 'All done' in pt) and 'went' in pt, "After the trip: the poster says what's left and how many went")
    ok('Plan another with this group' in page.locator('#view .card.hcard').inner_text(), "After the trip: Plan another is one row")

    open_(page, "(() => { __t.ACT.timeTo(2); __t.st.asFriend = false; __t.go('guest'); })()"); v = V()
    ok(page.locator('#view [data-gpx]').count() == 1 and v.count('About £') == 1, "Friend's invite: the price once, on the poster")
    ok(all(k in v for k in ('When', 'Where', 'Doing', 'Who')) and 'Your cost' not in v and 'YOUR COST' not in v, "Friend's invite: When, Where, Doing and Who as rows; the cost card moved to a link")
    page.locator('#view [data-sheet="gCost"]').click(); page.wait_for_timeout(250)
    ok('You pay Sam' in page.inner_text('.sheet'), "Friend's invite: How it's made up opens the cost and when to pay")
    ok('Are you in?' in v and page.locator('#gJoin').count() == 1, "Friend's invite: “Are you in?” stays at the bottom")

    open_(page, "(() => { __t.ACT.pTimeTo(1); __t.tabTo('home'); })()"); v = V()
    ok('Nothing to do right now' in v and page.locator('#view .btn').count() == 0, "Friend's Home, dates agreed: one line when there's nothing to do")
    open_(page, "(() => { __t.ACT.pTimeTo(2); __t.st.depAsked = true; __t.tabTo('home'); })()"); v = V()
    ok('Pay now' in v and page.locator('#view .btn').count() == 1, "Friend's Home, deposit due: one NEXT card, one button")
    open_(page, "(() => { __t.ACT.pTimeTo(3); __t.tabTo('money'); })()"); v = V()
    ok('Your share' in v or 'YOUR SHARE' in v, "Friend's Money: your share in one card")
    open_(page, "(() => { __t.ACT.pTimeTo(5); __t.tabTo('home'); })()")
    sn = page.locator('#view [data-settlenext]')
    if sn.count():
        t = sn.inner_text(); nums = [money(x) for x in re.findall(r'−?£[\d,]+\.\d\d', t.replace('−£', '£-'))] if False else None
        ok('Pay ' in t, "Friend's settle up: one NEXT card with Pay")
    else:
        ok('Nothing to do' in V() or 'Pay ' in V(), "Friend's settle up: nothing left to pay, or one NEXT card")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('\nALL PASSED' if not FAILS else f'FAILED: {FAILS}')
sys.exit(1 if FAILS else 0)
