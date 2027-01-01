"""Samuel, 10 Dec 14:27. Things booked through a partner never show supplier emails. The item sheet is in sections (Book it,
See it, Update your plan, Surprise), with one Contact row for suppliers that opens the ways to reach them. Viator shows
real tours in the right place, each linking straight to the tour with our code. The itinerary card says how each thing is
booked, with its time the same size as "About". Bills split by amounts, percentages or shares ask for each person's part
and must add up."""
import json
import re
from urllib.parse import urlparse, parse_qs
from common import new_page, sync_playwright, tap

fails = []
AFF = 'We may earn a commission. Your price is the same.'
TOURS = [
    {'code': '225291P2', 'title': 'Andratx sightseeing quad tour', 'from': 50.18, 'currency': 'GBP', 'rating': 5, 'reviews': 15, 'minutes': 60,
     'url': 'https://www.viator.com/en-GB/tours/Mallorca/Andratx-sightseeing-quad-tour/d955-225291P2?mcid=42383&pid=P00336572&medium=api&api_version=2.0'},
    {'code': '117871P3', 'title': 'FUN Quad Mallorca', 'from': 75.69, 'currency': 'GBP', 'rating': 4.58, 'reviews': 36, 'minutes': 180,
     'url': 'https://www.viator.com/en-GB/tours/Mallorca/FUN-Quad-Mallorca/d955-117871P3?mcid=42383&pid=P00336572&medium=api&api_version=2.0'},
    {'code': 'X1', 'title': 'Not on Viator', 'from': 1, 'url': 'https://evil.example.com/x'},
]
asked = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def fake_viator(route):
    try:
        asked.append(json.loads(route.request.post_data or '{}'))
    except Exception:
        asked.append({})
    route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"},
                  body=json.dumps({'source': 'viator', 'env': 'live', 'dest': {'id': '955', 'name': 'Mallorca', 'url': ''}, 'total': 7, 'products': TOURS, 'tried': []}))


def card_of(page, name):
    for c in page.locator('#view [data-sheet="itItem"]').all():
        t = c.inner_text()
        if any(name in x for x in t.split('\n')):
            return t
    return ''


with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.context.route(re.compile(r".*supabase\.co/functions/v1/viator.*"), fake_viator)
    page.context.route(re.compile(r".*(viator\.com|booking\.com).*"), lambda r: r.fulfill(status=200, content_type="text/html", body="<html><body>partner</body></html>"))

    # A. The plan: quad biking's sheet, in sections, with Viator's tours in Mallorca
    page.evaluate("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    page.evaluate("__t.go('plan'); __t.st.open = Object.fromEntries(__t.DAYS().map((d, i) => [i, true])); __t.render()"); page.wait_for_timeout(300)
    tap(page, '#view [data-sheet="pedit"][data-arg="quad"]', wait=600)
    t = page.inner_text('.sheet')
    low = t.lower()
    ok(all(x in low for x in ['look for more', 'update your plan', 'surprise']), "Plan item (no dates yet: B353): Look for more, Update your plan and Surprise (See it only for a real place)")
    ok(low.index('look for more') < low.index('update your plan') < low.index('surprise'), "...in that order")
    # B28 (15 Dec): the item page lists Viator's tours itself; there's no second sheet
    ok('Andratx sightseeing quad tour' in t and 'FUN Quad Mallorca' in t and page.locator('.sheet [data-act="vtOpen"]').count() == 0, f"Book it lists the 2 Viator tours on the item page, no second sheet ({t[:400]!r})")
    asked = [a for a in asked if a.get('q')]  # B321: the same function also gives the true prices
    ok(bool(asked) and asked[-1].get('q') and asked[-1].get('where') == 'Majorca',  # (B75) the search words are Viator's ('atv tour') now
       f"Asked our server for quad biking in Majorca ({asked[-1:] })")
    ok('Contact' not in t and 'Write to them' not in t, "A Viator activity has no supplier contact")
    ok('Mark as booked' in t and ('Find another thing to do' in t or 'Find another place' in t) and 'Keep it a surprise' in t, "Update your plan: Mark as booked and the plan changes; Surprise")
    links = page.locator('.sheet a[data-bktour]')
    ok('Andratx sightseeing quad tour' in t and 'FUN Quad Mallorca' in t and 'Not on Viator' not in t, "The tours, only Viator's own links")
    ok(('From £50' in t or 'About £50 each' in t) and '5.0 stars (15 reviews)' in t and '1 hour' in t and '3 hours' in t, "Each tour: price, rating and length")
    h0 = links.first.get_attribute('href') or ''
    q = parse_qs(urlparse(h0).query)
    ok(q.get('pid') == ['P00336572'] and q.get('mcid') == ['42383'] and q.get('campaign') == ['hurrah-app'] and 'sponsored' in (links.first.get_attribute('rel') or ''), f"Each tour links straight to it with our code ({h0[:140]})")
    ok('See more on Viator' in t, "See more on Viator")
    with page.context.expect_page() as pg:
        page.locator('.sheet a[data-bktour="FUN Quad Mallorca"]').first.click()  # B269: rows are ranked across partners, so pick it by name
    pg.value.close(); page.wait_for_timeout(200)
    away = page.evaluate("__t.st.bkAway")
    ok(bool(away) and away['k'] == 'quad' and away['t'] == 'FUN Quad Mallorca', f"It notes the tour they picked ({away})")
    page.evaluate("__t.st.bkAway.at = Date.now() - 60000; window.dispatchEvent(new Event('hurrah:resume'))"); page.wait_for_timeout(500)
    t = page.inner_text('.sheet')
    ok('Did you book it?' in t and 'FUN Quad Mallorca' in t, "Did you book it? names the tour")
    tap(page, '.sheet [data-act="bkYes"]', wait=300)
    t = page.inner_text('.sheet')
    ok('FUN Quad Mallorca' in t, "The form names the tour")
    page.fill('#bkTime', '15:00'); page.fill('#bkTot', '985')
    tap(page, '.sheet [data-act="bkSave"]', wait=400)
    bi = page.evaluate("__t.st.bkInfo.quad")
    ok(bool(bi) and bi.get('via') == 'Viator' and bi.get('what') == 'FUN Quad Mallorca', f"Saved with the tour ({bi})")
    t = page.inner_text('.sheet')
    ok('Booked on Viator' in t and 'FUN Quad Mallorca' in t and 'Book on Viator' not in t.replace('Booked on Viator', '') and 'Change the booking details' in t, "Booked: no more Book on Viator, Change the booking details")

    # B. A supplier with no partner: one Contact row, which opens the ways to reach them
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)
    tap(page, '#view [data-sheet="pedit"][data-arg="dinner"]', wait=400)
    t = page.inner_text('.sheet')
    ok('Contact Casa Paloma' in t and 'Book on' not in t, "Dinner: one row, Contact Casa Paloma")
    tap(page, '.sheet [data-act="ctOpen"]', wait=300)
    t = page.inner_text('.sheet'); h = page.inner_html('.sheet')
    ok('Contact Casa Paloma' in t and (('Write to them' in t and 'mailto:' in h and 'Copy the message' in t) or ('Send it' in t and 'Their phone and website' in t)) and 'viator.com' not in h, "Contact: Write to them, Copy the message (Free) or we write for them (Premium); no partner link")
    tap(page, '.sheet [data-act="bkBack"]', wait=300)
    ok('Contact Casa Paloma' in page.inner_text('.sheet') and page.evaluate("__t.st.peView") == 'menu', "Back goes to the item")
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)

    # C. Booking everything: partners were never emailed; each card says how it's booked
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(500)
    st = page.evaluate("Object.fromEntries(Object.entries(__t.st.bk).map(([k, b]) => [k, b.s]))")
    ok('quad' not in st and 'stay' not in st and st.get('dinner') == 'noreply', f"Suppliers emailed only where no partner books it ({st})")
    page.evaluate("__t.tabTo('itin'); __t.ACT.itDay(1)"); page.wait_for_timeout(400)
    q = card_of(page, 'Quad biking') or card_of(page, 'FUN Quad Mallorca')  # B323.2: the pick is kept when the plan is put together again
    d = card_of(page, 'Dinner')
    ok(q and 'replied' not in q.lower() and 'No reply' not in q, f"Quad biking's row: nothing about replies ({q[:100]!r})")  # night run 26 Dec (L2): one line per item; how it's booked is on its page
    ok('No reply' in (d or ''), f"Dinner's row: No reply ({(d or '')[:80]!r})")
    fs = page.evaluate("""(() => { const c = [...document.querySelectorAll('#view [data-sheet="itItem"]')].find(e => /Quad (?:biking|Mallorca)/.test(e.innerText)); const t = c && c.querySelector('.d'); return t ? t.innerText.replace(/\\n/g, ' ') : null; })()""")
    ok(fs and fs.startswith('About 10:00'), f"The row starts with the time, About 10:00 ({fs})")
    page.evaluate("__t.ACT.itDay(0)"); page.wait_for_timeout(300)
    s0 = card_of(page, 'Villa Sa Roca') or card_of(page, page.evaluate("__t.item('stay').n"))
    ok(s0 and 'To book' in s0, f"The stay's row: To book ({(s0 or '')[:100]!r})")
    tp = card_of(page, 'Tapas night')
    ok('Asked' in (tp or ''), f"Tapas: asked ({(tp or '')[:100]!r})")
    # the itinerary sheet: the same sections
    page.evaluate("__t.sheet('itItem', 'quad')"); page.wait_for_timeout(500)
    t = page.inner_text('.sheet'); low = t.lower()
    ok('book it' in low and 'see it' in low and 'update your plan' in low and 'FUN Quad Mallorca' in t and 'Contact' not in t and 'reply' not in low, "Itinerary sheet: sections, Viator's tours, nothing about replies")
    page.evaluate("__t.sheet('itItem', 'dinner')"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok('Contact Casa Paloma' in t and 'No reply yet. Try someone else?' in t and 'Book on' not in t, "Dinner: Contact Casa Paloma says there's no reply yet")
    tap(page, '.sheet [data-act="ctOpen"]', wait=300)
    ok('No reply: try someone else' in page.inner_text('.sheet'), "Contact: try someone else is there")
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)
    page.evaluate("__t.sheet('itItem', 'dinner')"); page.wait_for_timeout(300)
    ok('Contact Casa Paloma' in page.inner_text('.sheet') and page.evaluate("__t.st.itView") is None, "Opening the item again starts at the item, not inside Contact")
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)

    # D. Bookings page: Viator opens its tours
    page.evaluate("__t.go('bookings')"); page.wait_for_timeout(400)
    tap(page, '#view [data-act="bkRow"][data-arg="quad"]', wait=250)  # 27 Dec: tap the row for its ways to book
    vb = page.locator('#view .btn[data-sheet="itItem"][data-arg="quad"]')
    ok(vb.count() == 1, "Bookings: How to book it, for quad biking (B353: the button itself is on its page, checked)")
    vb.first.click(); page.wait_for_timeout(400)
    ok(page.evaluate("__t.st.sheet") == 'itItem' and not page.evaluate("__t.st.itView") and 'FUN Quad Mallorca' in page.inner_text('.sheet'), "...which opens the item page, listing the tours (B28)")
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)

    # E. A bill split by amounts, percentages or shares asks for each person's part
    page.evaluate("""__t.st.ab = {amt:130, dup:false, dupOk:false, typed:true, t:'Go-karting', who:'choose', sel:['SB','TS'].concat(__t.C ? [] : []), split:'Equally', honour:true}; __t.st.ab.sel = __t.st.ab.sel.concat(__t.C ? Object.keys(__t.st.dep || {}).filter(i => i !== 'SB' && i !== 'TS').slice(0, 3) : []); __t.go('addbill')"""); page.wait_for_timeout(400)
    ids = page.evaluate("__t.st.ab.sel.filter(i => i !== 'TS')")
    tap(page, '#view [data-act="abSplit"][data-arg="Amounts"]', wait=300)
    inputs = page.locator('#view [data-abpart]')
    ok(inputs.count() == len(ids), f"Amounts: one box for each person paying ({inputs.count()} of {len(ids)}), the guest of honour left out")
    vals = [float(inputs.nth(i).input_value()) for i in range(inputs.count())]
    ok(abs(sum(vals) - 130) < 0.001, f"It starts split equally, adding up to £130 ({vals})")
    ok('That adds up' in page.inner_text('#view') and not page.locator('#abAdd').is_disabled(), "Adds up: Add bill is on")
    inputs.nth(1).fill('50'); page.wait_for_timeout(200)
    v = page.inner_text('#abSum')
    ok('too much' in v and page.locator('#abAdd').is_disabled(), f"Too much: says so, and Add bill is off ({v!r})")
    others = [i for i in range(inputs.count()) if i != 1]
    left = 130 - 50
    for n, i in enumerate(others):
        inputs.nth(i).fill(str(left if n == 0 else 0))
    page.wait_for_timeout(200)
    v = page.inner_text('#abSum')
    ok('That adds up' in v and not page.locator('#abAdd').is_disabled(), f"Set to add up: Add bill is on ({v!r})")
    tap(page, '#abAdd', wait=400)
    xb = page.evaluate("(__t.st.extraBills || []).slice(-1)[0]")  # fault 8 (28 Dec): every bill is kept
    ok(xb and xb.get('parts') and abs(sum(xb['parts'].values()) - 130) < 0.01 and xb.get('eq') is False, f"Saved with each person's part ({xb and xb.get('parts')})")
    pays = page.evaluate("__t.PAYS().filter(z => z.how.some(h => h[0].startsWith('Go-karting')))")
    owed = {z['from']: sum(h[1] for h in z['how'] if h[0].startswith('Go-karting')) for z in pays}
    ok(abs(owed.get(ids[1], 0) - 50) < 0.01 and all(owed.get(ids[i], 0) == 0 for i in others[1:] if ids[i] != 'SB'), f"Settle up: only the people with a part owe it ({owed})")
    # percentages
    page.evaluate("""__t.st.ab = {amt:200, dup:false, dupOk:false, typed:true, t:'Boat', who:'choose', sel:__t.st.extraBills.slice(-1)[0].ids.slice(), split:'Equally', honour:true}; __t.go('addbill')"""); page.wait_for_timeout(300)
    tap(page, '#view [data-act="abSplit"][data-arg="Percent"]', wait=300)
    inputs = page.locator('#view [data-abpart]')
    vals = [float(inputs.nth(i).input_value()) for i in range(inputs.count())]
    ok(abs(sum(vals) - 100) < 0.001 and 'That adds up' in page.inner_text('#abSum'), f"Percent: starts equal, adding up to 100% ({vals})")
    inputs.nth(0).fill('10'); page.wait_for_timeout(200)
    ok('still to give someone' in page.inner_text('#abSum') and page.locator('#abAdd').is_disabled(), "Under 100%: says what's left, Add bill off")
    # shares
    tap(page, '#view [data-act="abSplit"][data-arg="Shares"]', wait=300)
    inputs = page.locator('#view [data-abpart]')
    inputs.nth(0).fill('2'); page.wait_for_timeout(200)
    ok('One share is' in page.inner_text('#abSum') and not page.locator('#abAdd').is_disabled(), "Shares: one share's value shown")
    tap(page, '#abAdd', wait=400)
    xb = page.evaluate("(__t.st.extraBills || []).slice(-1)[0]")  # fault 8 (28 Dec): every bill is kept
    parts = list(xb['parts'].values())
    ok(abs(sum(parts) - 200) < 0.01 and abs(max(parts) - 2 * min(parts)) < 0.02, f"Shares: 2 shares pay twice as much ({xb['parts']})")

    ok(not errs, f"No page errors ({errs[:2]})")
    b.close()

print("ALL PASS" if not fails else f"{len(fails)} FAILED")
