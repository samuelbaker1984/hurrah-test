"""Samuel, 9 Dec 22:41: the plan showed times nobody had agreed. A time stays an estimate ("About 10:00", amber) until
# 16 Dec (B126, Samuel R17): the afternoon activity starts from 13:00, so the beach club is at 13:00 (was 14:00).
it's agreed: a supplier says yes to the time we asked for, the organiser marks it as booked with the time and cost,
or sets the time of something with nothing to book. Then it's green and exact, and the agreed cost updates everyone's.
Each booking shows its stage for the organiser: booked by you, booked with the supplier, or how far the asking has got."""
import re

from common import new_page, sync_playwright, tap

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def card_of(page, name):
    """The text of the plan card whose name line is exactly `name`."""
    for c in page.locator('#view [data-sheet="itItem"]').all():
        t = c.inner_text()
        if any(name == x.strip() for x in t.split("\n")):
            return t
    return ''


with sync_playwright() as p:
    b, page, errs = new_page(p)
    # straight after locking: nothing asked, nothing booked
    page.evaluate("__t.ACT.timeTo(3)"); page.wait_for_timeout(400)
    page.evaluate("__t.go('lock')"); page.wait_for_timeout(300)
    tap(page, '#view [data-act="lock"]', wait=400)
    if page.locator('#view [data-act="premNo"]').count():
        tap(page, '#view [data-act="premNo"]', wait=400)
    page.evaluate("__t.tabTo('itin')"); page.wait_for_timeout(300)
    page.evaluate("__t.ACT.itDay(1)"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('“About” times are our estimates' not in v and re.search(r'\bAbout\b', v), "After locking, “About” on the time says it (screens review, 27 Dec: the paragraph goes)")
    q = card_of(page, 'Quad biking')
    ok(q.startswith('About') and 'To book' in q, f"Before anything is booked: About 10:00, To book (one line, L2) ({q[:60]!r})")
    ok(page.evaluate("__t.R.itin().h.includes('color:#92400E\"><span style=\"display:block;font-size:13px')"), "Estimated times are amber, with About above them")

    # we ask suppliers for the time, so their yes agrees it
    page.evaluate("__t.st.pass = true; __t.render(); __t.sheet('askAll')"); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    ok(re.search(r'Sun 13 June(?: \d{4})?, at about 13:00\. Are you free then', sh) is not None and 'Are you free then' in sh, "The message to suppliers asks for the time")  # 26 Dec (D12): the full date, with the year
    ok('3 nights' not in sh and 'Santa Ponsa Quad Tours' not in sh, "Things a partner books (the stay on Booking.com, quad biking on Viator) aren't emailed")
    page.evaluate("__t.st.sheet = null; __t.ACT.timeTo(4)"); page.wait_for_timeout(500)
    page.evaluate("__t.tabTo('itin')"); page.wait_for_timeout(300)
    page.evaluate("__t.ACT.itDay(1)"); page.wait_for_timeout(300)
    q = card_of(page, 'Quad biking')
    ok('To book' in q and 'repl' not in q.lower(), f"Quad biking is booked on Viator, so it was never emailed ({q[:120]!r})")
    d = card_of(page, 'Dinner')
    ok('No reply' in d, "No reply: says so")
    page.evaluate("__t.ACT.itDay(2)"); page.wait_for_timeout(300)
    q = card_of(page, 'Beach club')
    ok('Replied' in q and q.startswith('About'),  # one line per item (L2): the stage is the status; the detail is on its page
    f"A reply in: still About, and the stage says so ({q[:120]!r})")
    # the item's next step is first in its sheet
    page.evaluate("__t.st.arg = 'aft'; __t.sheet('itItem')"); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    ok('Contact Club Arenal' in sh and 'They’ve replied' in sh, "The sheet's Contact row says they've replied")
    ok('About 13:00: our estimate until it’s booked' in sh, "The sheet says the time is an estimate")
    tap(page, '.sheet [data-act="ctOpen"]', wait=300)
    ok('Read Club Arenal’s reply' in page.inner_text('.sheet'), "Contact starts with the next step: read the reply")
    tap(page, '.sheet [data-go="reply"]', wait=400)
    ok(page.evaluate("__t.st.screen") == 'reply' and 'Sun 13 June, 13:00' in page.inner_text('#view'), "Their reply confirms the time we asked for")
    page.evaluate("__t.ACT.accept('aft')"); page.wait_for_timeout(400)
    page.evaluate("__t.tabTo('itin')"); page.wait_for_timeout(300)
    page.evaluate("__t.ACT.itDay(2)"); page.wait_for_timeout(300)
    q = card_of(page, 'Beach club')
    ok(q.startswith('13:00') and 'To pay' in q, f"Said yes: 13:00 confirmed, deposit to pay ({q[:120]!r})")
    ok(page.evaluate("__t.R.itin().h.includes('color:#08603F\">13:00')"), "Confirmed times are green")
    page.evaluate("__t.ACT.depPaid('aft')"); page.wait_for_timeout(300)
    page.evaluate("__t.tabTo('itin')"); page.wait_for_timeout(300)
    page.evaluate("__t.ACT.itDay(2)"); page.wait_for_timeout(300)
    q = card_of(page, 'Beach club')
    ok('Booked' in q and q.startswith('13:00'), "Deposit paid: Booked")
    page.evaluate("__t.st.arg = 'aft'; __t.sheet('itItem')"); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    ok("Contact Club Arenal" not in sh and "Book on" not in sh and "Add the booking details" in sh, f"Booked: nothing left to book, and the details can be added ({sh[:300]!r})")
    page.evaluate("__t.st.sheet = null; __t.ACT.itDay(1)"); page.wait_for_timeout(300)
    # quad biking, booked on Viator: the organiser adds the time and cost
    page.evaluate("__t.st.arg = 'quad'; __t.sheet('itItem')"); page.wait_for_timeout(300)
    tap(page, '.sheet [data-act="bkOpen"]', wait=300)
    page.fill('#bkTime', '10:00')
    tap(page, '.sheet [data-act="bkSave"]', wait=400)
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)
    q = card_of(page, 'Quad biking')
    ok(q.startswith('10:00') and 'Booked' in q, f"Quad biking booked: 10:00, confirmed ({q[:80]!r})")

    # booked some other way: the time and cost agreed, and everyone's cost follows
    before = page.evaluate("Math.round(__t.share())")
    page.evaluate("__t.st.arg = 'dinner'; __t.sheet('itItem')"); page.wait_for_timeout(300)
    tap(page, '.sheet [data-act="bkOpen"]', wait=300)
    page.fill('#bkTime', '20:45')
    going = page.evaluate("__t.C().going")
    page.fill('#bkTot', str(35 * going))
    tap(page, '.sheet [data-act="bkSave"]', wait=400)
    after = page.evaluate("Math.round(__t.share())")
    ok(after > before, f"Booked at £35 each instead of the £20 estimate: everyone's cost goes up ({before} -> {after})")
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)
    d = card_of(page, 'Dinner')
    ok(d.startswith('20:45') and 'Booked' in d, f"Dinner: 20:45 confirmed, booked by you, £35 each ({d[:160]!r})")

    # nothing to book: set the time
    page.evaluate("__t.st.arg = 'night'; __t.sheet('itItem')"); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    ok('Set the time' in sh and 'Mark as booked' not in sh, "Nothing to book: Set the time, not Mark as booked")
    tap(page, '.sheet [data-act="tOpen"]', wait=300)
    page.fill('#tTime', '23:00')
    tap(page, '.sheet [data-act="tSave"]', wait=300)
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)
    n = card_of(page, 'Night out')
    ok(n.startswith('23:00'), f"The night out: 23:00, confirmed ({n[:60]!r})")
    ok('“About” times are our estimates' not in page.inner_text('#view'), "Saturday all agreed: the explanation goes")
    page.screenshot(path='/tmp/plan_sat_done.png', full_page=True)

    # friends see the times, and whether they're confirmed, without the booking stages
    tap(page, '#view [data-sheet="seeAs"]', wait=300)
    tap(page, '.sheet [data-act="seeFriend"]', wait=300)
    v = ''
    for dd in range(4):  # the example's Sunday "Free morning" is no longer shown (Samuel, 22 Dec: never a vague free slot), so look for the day with an "About" time
        page.evaluate(f"__t.ACT.itDay({dd})"); page.wait_for_timeout(300)
        v = page.inner_text('#view')
        if re.search(r'\bAbout\b', v): break
    ok(re.search(r'\bAbout\b', v) and '“About” times aren’t confirmed yet.' not in v and 'Waiting for a reply' not in v and 'Asked ' not in v, "As a friend: About times, no booking stages (27 Dec: “About” on the time says it)")
    tap(page, '#view [data-act="seeMine"]', wait=300)

    # renamed items (an activity whose venue says what it is) keep their bookings and surprises
    nm = page.evaluate("""(() => { const it = __t.item('quad'); return [it.n, it.n0 || null]; })()""")
    ok(nm[0] == 'Quad biking', f"(the example item keeps its name: {nm})")
    page.evaluate("""(() => { const s = __t.st; s.added[1] = (s.added[1] || []).concat([{n:'Bowling: Sould Park Bowling', s:'Palma', p:15, i:'star', found:true}]); __t.render(); })()""")
    k = page.evaluate("`a1_${__t.st.added[1].length - 1}`")
    it = page.evaluate(f"(() => {{ const it = __t.item('{k}'); return [it.n, it.n0]; }})()")
    ok(it == ['Sould Park Bowling', 'Bowling: Sould Park Bowling'], f"(a venue that says what it is shows on its own: {it})")
    page.evaluate(f"__t.st.arg = '{k}'; __t.sheet('itItem')"); page.wait_for_timeout(300)
    tap(page, '.sheet [data-act="bkOpen"]', wait=300)
    page.fill('#bkTime', '15:15')
    tap(page, '.sheet [data-act="bkSave"]', wait=400)
    ok(page.evaluate(f"!!__t.st.bkInfo['{k}'] && __t.bkState('{k}', __t.item('{k}')) === 'paid'"), "A renamed item's booking is kept (it used to be lost)")
    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

print(f"\n{len(fails)} failed" if fails else "\nALL PASS")
