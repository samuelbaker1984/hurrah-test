"""B203, B207, B208, B209 (testing chat's journeys test, 18 Dec; Samuel: build).
B203: "See it as [stag or hen]" matches their real link: a whole surprise shows only the dates; when the group covers their share,
no prices, budget lines or cheaper versions at any stage. B207: friends and the guest of honour see "Details to come" for a must-do
with no place yet; the friend's invite lists must-dos (the night out included) first. B208: the first balance message says what the
balance is; Bookings shows the stay as "Fri 7 May, 2 nights". B209: no arrival-times to-do on the trip; a normal empty kitty with
fewer than 7 going; sample location sharers from the plan's own group."""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'b108', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
def view(page): return page.inner_text('#view').replace('\n', ' ')
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    # B203 and B207.2 on a Krakow stag (before the guest list is locked)
    build(page, "Stag do for Dan in Krakow, 8 of us, May, 2 nights, £400 each. Go karting, clay shooting and a big night out.")
    E("__t.st.honPays = false; __t.st.honSees = 'plan'; __t.ACT.asHon()"); page.wait_for_timeout(300)
    t = view(page)
    ok('Showing what Dan sees' in t, "See it as Dan: his view, before locking")
    ok(not re.search(r'£\d', t), f"group covers Dan's share: no prices anywhere ({re.findall(r'£[0-9,]+', t)[:4]})")
    ok(not re.search(r'EACH PERSON PAYS|budget|cheaper', t, re.I), "no price card, budget line or cheaper versions")
    for tab in ['itin']:
        E(f"__t.tabTo('{tab}'); __t.st.asHon = true; __t.render()"); page.wait_for_timeout(200)
        ok(not re.search(r'£\d', view(page)), f"no prices on the {tab} tab either")
    E("__t.ACT.seeMine(); __t.st.honPays = true; __t.ACT.asHon()"); page.wait_for_timeout(300)
    ok(re.search(r'£\d', view(page)) is not None, "when Dan pays his own share, his view has prices")
    E("__t.ACT.seeMine(); __t.st.honPays = false; __t.st.honSees = 'dates'; __t.ACT.asHon()"); page.wait_for_timeout(300)
    t = view(page)
    ok('Dan sees only the dates. The whole stag do is a surprise.' in t, "whole surprise: the line says so")
    ok(not re.search(r'Karting|karting|Clay|Puro|Planty|dinner|£\d', t), f"whole surprise: nothing but the dates ({t[:160]})")
    ok(re.search(r'\b(Fri|Sat|Sun) \d', t) is not None or 'May' in t, "whole surprise: the dates are shown")
    E("__t.ACT.seeMine()"); page.wait_for_timeout(200)
    ok(not E("__t.st.asHon"), "Back to your view leaves the preview")
    # B207.2: the friend's invite lists must-dos first, the night out included
    E("__t.st.honSees = 'plan'; __t.st.gStep = 0; __t.go('guest')"); page.wait_for_timeout(300)
    t = view(page)
    m = re.search(r'Doing\s+(.+?)\s+Who', t)
    doing = m.group(1) if m else ''
    first = [x.strip() for x in doing.split(',')]
    musts = E("__t.DAYS().flatMap((_, di) => __t.dayItems(di)).filter(([k, it]) => it && (it.must || k === 'night')).map(([, it]) => it.n.replace(/:.*$/, ''))")
    ok(len(first) >= 3 and all(any(x == mm for mm in musts) for x in first[:3]), f"invite's Doing starts with the must-dos ({doing} | must-dos {musts})")
    ok(any(re.search(r'night', x, re.I) for x in first), f"the night out is listed ({doing})")
    # B207.1: a must-do with no place yet, seen by a friend or the guest of honour
    build(page, "Stag do for Tom in Majorca, 10 of us, June, 3 nights, £400 each. Quad biking and a wine tour please.")
    E("(() => { const s = __t.st; s.swaps.quad = {n: 'Quad biking', mm: 'Quad biking', must: true, nf: true, p: 65, i: 'bolt', s: 'We couldn’t find quad biking yet. Tap to find one or put in your own.'}; __t.render(); })()")  # the made-up open map answers anything, so the not-found one is set here (B328)
    nf = E("__t.DAYS().flatMap((_, di) => __t.dayItems(di)).filter(([k, it]) => it && it.nf).map(([, it]) => [it.n, it.s])")
    ok(nf and all('Tap to find one' in s for _, s in nf), f"the organiser still sees 'Tap to find one or put in your own' ({nf[:1]})")
    nfk = E("__t.DAYS().flatMap((_, di) => __t.dayItems(di)).filter(([k, it]) => it && it.nf).map(([k]) => k)")
    def all_days():
        out = []
        for d in range(E("__t.DAYS().length")):
            E(f"__t.ACT.itDay({d})"); page.wait_for_timeout(120); out.append(view(page))
        return ' '.join(out)
    E("__t.st.asHon = true; __t.st.honPays = true; __t.st.honSees = 'plan'; __t.tabTo('itin'); __t.st.asHon = true; __t.render()"); page.wait_for_timeout(300)
    t = all_days()
    ok('Tap to find one' not in t and 'We couldn’t find' not in t, "As Tom sees it: no 'We couldn't find … Tap to find one'")
    ok(all(E(f"__t.item('{k}').s") == 'Details to come' for k in nfk), f"As Tom sees it: 'Details to come' ({nfk})")
    E("__t.ACT.seeMine(); __t.st.asFriend = true; __t.tabTo('itin'); __t.st.asFriend = true; __t.render()"); page.wait_for_timeout(300)
    t = all_days()
    ok('Tap to find one' not in t and all(E(f"__t.item('{k}').s") == 'Details to come' for k in nfk), "a friend's itinerary: 'Details to come'")
    E("__t.ACT.seeMine()")
    b.close()
    # B208, B209 on the sample journey
    b, page, errs2 = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(4)"); page.wait_for_timeout(400)
    msg = E("__t.remindMsg('balance')")
    bal, sh, dep = E("__t.balOf()"), E("__t.share()"), E("__t.depOf()")
    want = f"The balance for {E('__t.doName ? __t.doName() : null') or ''}"
    ok(msg.startswith('The balance for ') and f"is £{bal:,.2f} each, due " in msg and f": your share of £{sh:,.2f}, less the £{dep:,.0f} deposit." in msg.replace(f'£{dep:,.2f}', f'£{dep:,.0f}'), f"first balance message says what it is ({msg[:170]})")
    fl = E("__t.flPart()")
    ok(('Flights are booked separately.' in msg) == bool(fl), f"flights line only when flights are in the plan (flights {fl})")
    ok('a quick reminder' in E("__t.remindMsg('balrem')"), "a later reminder to everyone still says 'a quick reminder'")
    E("__t.go('bookings')"); page.wait_for_timeout(300)
    t = view(page)
    nights = E("__t.ND() - 1")
    ok(re.search(rf'\w{{3}} \d+ \w+, {nights} nights?', t) is not None, f"Bookings: the stay says '<day>, {nights} nights' ({re.findall(r'Where you stay[^·]*·[^·]{0,30}', t)[:1]})")
    ok(not re.search(r', about(?! \d)', t), "Bookings: no 'about' with nothing after it")
    E("__t.ACT.timeTo(6)"); page.wait_for_timeout(400)
    E("__t.st.timesSeen = false; __t.st.times = null; __t.go('home')"); page.wait_for_timeout(300)
    ok('Add your arrival and departure times' not in view(page) and 'Check your first and last day' not in view(page), "on the trip: no arrival and departure times to-do")
    E("__t.st.swaps = Object.assign({}, __t.st.swaps, {stay: Object.assign({}, __t.item('stay'), {ll: [39.57, 2.65]})})")
    names = E("__t.locPeople().map(x => x.name)")
    group = E("__t.goingIds().map(i => __t.PN(i))")
    ok(names and all(n in group for n in names), f"sample location sharers come from the plan's own group ({names} of {group})")
    b.close()
    # B209.2: fewer than 7 going, the organiser's own kitty
    b, page, errs3 = new_page(p)
    E = page.evaluate
    build(page, "Stag do for Joe in Bristol, 5 of us, June, 2 nights, £300 each. Go karting and a curry.")
    E("__t.ACT.timeTo(6)"); page.wait_for_timeout(400)
    E("__t.go('kitty')"); page.wait_for_timeout(300)
    t = view(page)
    ok('sample kitty' not in t and 'at least 7' not in t, "no developer note on the kitty")
    ok('Nothing spent from the kitty yet' in t or 'Kitty' in t, f"a normal kitty page ({t[:120]})")
    errs += errs2 + errs3
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
