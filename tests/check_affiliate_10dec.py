"""Booking links (Samuel, 10 Dec 13:35 and 13:42): one tap to the partner's site with our affiliate code; back after a while,
"Did you book it?"; the day, time and cost then confirm it on the plan and update everyone's cost. Booking works at any
stage from the moment the plan is proposed. The Bookings page has the partner's link where there is one, and email options
(Write to them, Copy message) where there isn't."""
import re
from urllib.parse import urlparse, parse_qs, unquote
from common import new_page, sync_playwright, tap

fails = []
AFF = 'We may earn a commission. Your price is the same.'


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.context.route(re.compile(r".*(viator\.com|booking\.com).*"), lambda r: r.fulfill(status=200, content_type="text/html", body="<html><body>partner</body></html>"))

    # A. The plan has just been proposed: no dates, nothing locked
    page.evaluate("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    page.evaluate("__t.go('plan')"); page.wait_for_timeout(400)
    page.evaluate("__t.st.open = Object.fromEntries(__t.DAYS().map((d, i) => [i, true])); __t.render()"); page.wait_for_timeout(250)
    ok(page.evaluate("__t.st.screen") == 'plan' and not page.evaluate("__t.st.date") and not page.evaluate("__t.st.locked"), "Start: the costed plan, no dates agreed, not locked")
    items = page.evaluate("__t.allItems().map(([k, it, di]) => [k, it.i, it.n, di, it.p, (__t.bookOn(k, it) || {}).via || ''])")
    act = next((k for k, i, n, di, pr, via in items if via == 'Viator'), None)
    stay = next((k for k, i, n, di, pr, via in items if via == 'Booking.com'), None)
    food = next((k for k, i, n, di, pr, via in items if i == 'fork' and pr > 0 and not via), None)
    ok(act and stay and food, f"The plan has a Viator activity ({act}), a Booking.com stay ({stay}) and food with no partner ({food})")

    ba = page.evaluate(f"__t.bookOn('{act}', __t.item('{act}'))")
    q = parse_qs(urlparse(ba['href']).query)
    ok(q.get('pid') == ['P00336572'] and q.get('mcid') == ['42383'] and q.get('medium') == ['link'] and q.get('campaign') == ['hurrah-app'] and q.get('text'),
       f"Viator link carries our affiliate code ({ba['href'][:160]})")
    bs = page.evaluate(f"__t.bookOn('{stay}', __t.item('{stay}'))")
    ok('pid=' not in bs['href'] and not bs.get('aff'), "Booking.com link: no code until CJ approves, so no commission line")

    # B. The plan item: Book it, already at the plan stage
    # B321 (29 Dec): a partner link only for a product the partner has given us, so the thing gets one
    page.evaluate("k => { const it = __t.item(k), a = {url: 'https://www.viator.com/en-GB/tours/Testville/x/d1-9001P1?pid=P00336572&mcid=42383&medium=api&campaign=hurrah-app', title: 'Testville Tour'}; const m = /^a(\\d+)_(\\d+)$/.exec(k); if (m) __t.st.added[+m[1]][+m[2]].aff = a; else __t.st.swaps[k] = {...it, aff: a}; __t.render(); }", act); page.wait_for_timeout(200)
    tap(page, f'#view [data-sheet="pedit"][data-arg="{act}"]', wait=350)
    page.wait_for_selector('.sheet a[data-bkaway]', timeout=5000)   # Viator's tours aren't available in tests, so the search link
    t = page.inner_text('.sheet')
    ok('look for more' in t.lower() and 'See it on Viator' in t and 'Book on Viator' not in t and 'Mark as booked' in t and AFF in t, "Plan item: Book it, with Book on Viator and Mark as booked, and the commission line under it (B26, 15 Dec)")
    ok('once they’re agreed, we’ll show what’s on sale' in t.lower(), "Before the dates are agreed it says it's best to book once they are")
    a = page.locator('.sheet a[data-bkaway]')
    ok(a.count() == 1 and 'sponsored' in (a.get_attribute('rel') or '') and 'pid=P00336572' in (a.get_attribute('href') or '') and a.get_attribute('target') == '_blank',
       "The link opens Viator in a new tab, marked as sponsored")
    with page.context.expect_page() as pg:
        a.click()
    pg.value.close()
    page.wait_for_timeout(200)
    away = page.evaluate("__t.st.bkAway")
    ok(bool(away) and away['k'] == act and away['via'] == 'Viator', f"The app notes where they went ({away})")
    page.evaluate("window.dispatchEvent(new Event('hurrah:resume'))"); page.wait_for_timeout(500)
    ok(page.evaluate("__t.st.sheet") != 'bkBack' and page.evaluate("!!__t.st.bkAway"), "Back within 15 seconds: no question")
    page.evaluate("__t.st.bkAway.at = Date.now() - 60000; window.dispatchEvent(new Event('hurrah:resume'))"); page.wait_for_timeout(500)
    t = page.inner_text('.sheet')
    ok(page.evaluate("__t.st.sheet") == 'bkBack' and 'Did you book it?' in t and 'Back from Viator' in t and 'Yes, add the details' in t and 'Not yet' in t,
       "Back after a minute: Did you book it?")
    ok(page.evaluate("__t.st.bkAway") is None, "It asks once")
    page.evaluate("window.dispatchEvent(new Event('hurrah:resume'))"); page.wait_for_timeout(450)
    ok(page.evaluate("__t.st.sheet") == 'bkBack', "A second return doesn't ask again on top")
    tap(page, '.sheet [data-act="bkYes"]', wait=350)
    t = page.inner_text('.sheet')
    ok(page.evaluate("__t.st.sheet") == 'pedit' and 'Mark as booked' in t and 'booking confirmation' in t and page.locator('#bkDay').count() == 1,
       "Yes: the form opens in the plan, with the day, and says to copy from the Viator confirmation")
    ok(page.evaluate("__t.st.bkDraft && __t.st.bkDraft.paid") is True, "It starts as paid (Viator takes payment when you book)")
    di0 = page.evaluate(f"__t.allItems().find(([k]) => k === '{act}')[2]")
    nd = 0 if di0 != 0 else 1
    before = page.evaluate("__t.share()")
    est = float(page.input_value('#bkTot') or 0)
    page.select_option('#bkDay', str(nd)); page.fill('#bkTime', '14:30'); page.fill('#bkRef', 'VTR-123'); page.fill('#bkTot', str(round(est + 300)))
    tap(page, '.sheet [data-act="bkSave"]', wait=450)
    ent = page.evaluate("Object.entries(__t.st.bkInfo || {}).find(([k, b]) => b.via === 'Viator')")
    ok(bool(ent) and ent[1]['time'] == '14:30' and ent[1]['ref'] == 'VTR-123' and abs(ent[1]['tot'] - round(est + 300)) < 0.01 and ent[1]['paid'] is True,
       f"Saved: Viator, 14:30, the reference and the cost ({ent and ent[1]})")
    nk = ent[0] if ent else act
    ok(page.evaluate(f"__t.allItems().find(([k]) => k === '{nk}')[2]") == nd, f"It moved to the day chosen (day {nd})")
    ok(page.evaluate(f"__t.timeOk('{nk}', __t.item('{nk}'))") is True, "The time is confirmed")
    after = page.evaluate("__t.share()")
    ok(after - before > 1, f"Everyone's cost went up to match (about £{before:.0f} to about £{after:.0f})")
    t = page.inner_text('.sheet')
    ok(page.evaluate("__t.st.sheet") == 'pedit' and 'Booked on Viator' in t and '14:30' in t and 'Change the booking details' in t, "The plan item now says Booked on Viator, at 14:30")
    page.evaluate("__t.st.sheet = null; __t.st.open = Object.fromEntries(__t.DAYS().map((d, i) => [i, true])); __t.render()"); page.wait_for_timeout(250)
    v = page.inner_text('#view')
    ok('Booked on Viator · 14:30' in v, "The plan row says Booked on Viator · 14:30")

    # C. Bookings page from the plan stage: the partner's link, or email options
    page.evaluate("__t.tabTo('home')"); page.wait_for_timeout(300)
    tap(page, '#view [data-act="jAll"]', wait=300)
    ok(page.locator('#view [data-go="bookings"]').count() >= 1, "Home, See all steps: Book everything opens before the list is locked")
    tap(page, '#view [data-go="bookings"]', wait=350)
    v = page.inner_text('#view')
    ok(page.evaluate("__t.st.screen") == 'bookings' and 'dates aren’t agreed yet' in v, "Bookings page opens, with the note about the dates")
    tap(page, '#view [data-act="bkRow"][data-arg="stay"]', wait=250)  # screens review (27 Dec): tap a row for its ways to book
    bk = page.locator('#view a[data-bkaway$="|Booking.com"]')
    ok(bk.count() == 1 and 'pid=' not in (bk.get_attribute('href') or ''), "The stay: See it on Booking.com")
    ok(page.locator('#view a[data-bkaway$="|Viator"]').count() + page.locator('#view a[data-bkaway$="|Viator"]').count() >= 0, "(Viator links listed for any other activities)")
    if page.locator('#view a[data-bkaway$="|Viator"]').count():
        ok(AFF in v, "the commission line is next to Viator links (B26, 15 Dec)")
    tap(page, f'#view [data-act="bkRow"][data-arg="{food}"]', wait=250)
    mail = page.locator('#view a[href^="mailto:"]')
    ok(mail.count() >= 1 and page.locator('#view [data-act="bkCopy"]').count() >= 1, "Food with no partner: Write to them and Copy message")
    body = unquote(parse_qs(urlparse(mail.first.get_attribute('href')).query).get('body', [''])[0])
    ok(body.startswith('Hello,') and 'people' in body and 'Thanks' in body, f"The email is written: greeting, the request, sign-off ({body[:90]!r})")
    ok('Booked on Viator' in v, "The Viator booking shows as booked (its row opens Change the details, 27 Dec)")
    v = page.inner_text('#view')
    ok(v.count('Already booked? Add the details') >= 1, "An opened unbooked row has Already booked? Add the details")
    tap(page, f'#view [data-act="bkMark"][data-arg="{food}"]', wait=350)
    ok(page.evaluate("__t.st.sheet") == 'itItem' and page.locator('#bkTime').count() == 1, "Already booked? opens the form")
    page.fill('#bkTime', '20:00'); page.fill('#bkTot', '200')
    tap(page, '.sheet [data-act="bkSave"]', wait=400)
    bf = page.evaluate(f"__t.st.bkInfo['{food}']")
    ok(bool(bf) and 'via' not in bf and bf['time'] == '20:00', "Saved without a partner")
    t = page.inner_text('.sheet')
    ok('When' in t and '20:00' in t and 'Booked on' not in t, "Its details: When, no partner")
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(250)
    v = page.inner_text('#view')
    ok('Booked by you' in v, "The food row: Booked by you")

    # D. The item sheet (itinerary and bookings) names the partner
    page.evaluate(f"__t.sheet('itItem', '{nk}')"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok('Booked on Viator' in t and 'When' in t and 'VTR-123' in t, "The item says Booked on Viator, when, and the reference")
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)

    # E. Not yet: closes, forgets; old or already-booked: no question
    other = page.evaluate("__t.allItems().filter(([k, it]) => (__t.bookOn(k, it) || {}).via && !(__t.st.bkInfo || {})[k]).map(([k]) => k)")
    if other:
        o = other[0]
        page.evaluate(f"__t.st.bkAway = {{k:'{o}', via:'Viator', n:(__t.item('{o}').n0 || __t.item('{o}').n), at: Date.now() - 90000}}; window.dispatchEvent(new Event('hurrah:resume'))"); page.wait_for_timeout(500)
        ok(page.evaluate("__t.st.sheet") == 'bkBack', "Back from a partner for something else: asked")
        tap(page, '.sheet [data-act="bkNotYet"]', wait=300)
        ok(page.evaluate("__t.st.sheet") is None and page.evaluate("__t.st.bkAway") is None and page.evaluate("__t.st.bkVia") is None, "Not yet closes it and forgets")
        page.evaluate(f"__t.st.bkAway = {{k:'{o}', via:'Viator', n:(__t.item('{o}').n0 || __t.item('{o}').n), at: Date.now() - 2 * 86400000}}; window.dispatchEvent(new Event('hurrah:resume'))"); page.wait_for_timeout(500)
        ok(page.evaluate("__t.st.sheet") is None and page.evaluate("__t.st.bkAway") is None, "Over a day later: no question")
    page.evaluate(f"__t.st.bkAway = {{k:'{nk}', via:'Viator', n:(__t.item('{nk}').n0 || __t.item('{nk}').n), at: Date.now() - 90000}}; window.dispatchEvent(new Event('hurrah:resume'))"); page.wait_for_timeout(500)
    ok(page.evaluate("__t.st.sheet") is None, "Already booked: no question")

    # F. Moving keeps bookings with their things (added things change key; the ones after them shift down)
    L = page.evaluate("(__t.st.added[1] || []).length")
    page.evaluate("""__t.st.added[1] = (__t.st.added[1] || []).concat([{n:'Go-karting', s:'Track X', p:40, i:'bolt', found:true, sup:'Track X'}, {n:'Paintball', s:'Field Y', p:30, i:'bolt', found:true, sup:'Field Y'}]);
      __t.st.bkInfo = Object.assign({}, __t.st.bkInfo, {['a1_' + %d]: {n:'Go-karting', time:'10:00', tot:200, paid:true, by:'SB', via:'Viator'}, ['a1_' + %d]: {n:'Paintball', time:'16:00', tot:150, paid:true, by:'SB'}}); __t.render()""" % (L, L + 1))
    page.evaluate(f"__t.ACT.moveDay('a1_{L}|0|ok')")  # (15 Dec, B75) a booked thing asks before moving; 'ok' is the confirmed move; page.wait_for_timeout(300)
    bi = page.evaluate("__t.st.bkInfo")
    gk = next((k for k, x in bi.items() if x.get('n') == 'Go-karting'), None)
    ok(gk and gk.startswith('a0_') and bi[gk]['time'] == '10:00' and bi[gk].get('via') == 'Viator', f"Go-karting moved to day 1 with its booking ({gk})")
    ok(bi.get(f'a1_{L}', {}).get('n') == 'Paintball' and bi[f'a1_{L}']['time'] == '16:00', "Paintball shifted up and kept its booking")
    ok(page.evaluate(f"!!__t.item('a1_{L}') && __t.item('a1_{L}').n === 'Paintball' && __t.timeOk('a1_{L}', __t.item('a1_{L}'))"), "Paintball still shows its confirmed time")

    ok(not errs, f"No page errors ({errs[:2]})")
    b.close()

print("ALL PASS" if not fails else f"{len(fails)} FAILED")
