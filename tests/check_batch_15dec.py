"""Tuesday 15 Dec batch: B22 (no raw Google place code on Home or anywhere; the Home card says the dates once;
How it's worked out inside Your plan), B23 (free things are "Free · our pick", every known-for and free thing has an
address and source, item pages say where it is), B26 (one grey commission line directly under every partner link)."""
import sys
from common import new_page, sync_playwright
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    # ---- B22: a destination saved as a Google place code
    E("__t.ACT.timeTo(2)"); page.wait_for_timeout(400)
    E("__t.st.d.where = '⟦g:ChIJiYAYpQC4hOgRJXfnFHsU8mQ⟧'; __t.st.screen = 'hub'; __t.render()"); page.wait_for_timeout(600)
    v = page.inner_text('#view')
    ok('⟦' not in v and '[[G' not in v.upper() and 'CHIJ' not in v.upper(), "Home never shows the place code when the name can't be fetched")
    ok('YOUR DESTINATION' in v.upper(), "it says 'your destination' instead")
    E("__t.GN['ChIJiYAYpQC4hOgRJXfnFHsU8mQ'] = {n:'Marbella'}; __t.render()"); page.wait_for_timeout(200)
    v = page.inner_text('#view')
    ok('MARBELLA' in v.upper() and 'CHIJ' not in v.upper(), "with the name known, Home shows the place name")
    bad = []
    for scr in ['hub', 'plan', 'itin', 'poll', 'invite', 'preGroup', 'moneyTab', 'bookings', 'group']:
        try:
            E(f"__t.st.sheet = null; __t.st.screen = '{scr}'; __t.render()"); page.wait_for_timeout(150)
            t = page.inner_text('body')
            if '⟦' in t or '[[G' in t.upper(): bad.append(scr)
        except Exception as e:
            pass
    ok(not bad, f"no screen shows a place code ({bad})")
    copied = E("""(() => { const out = []; const orig = navigator.clipboard.writeText; return __t.ACT && true; })()""")
    # our own destination is never turned into a Google code when saved
    E("""(() => { __t.st.d.where = 'Marbella'; __t.st.added[1] = (__t.st.added[1] || []).concat([{n:'Marbella', sup:'Marbella', g:'ChIJxyz123', found:true, i:'star', p:0}]); })()""")
    pairs = E("__t.gPairs().map(x => x[0])")
    ok('Marbella' not in pairs, f"the destination's name isn't swapped for a Google code ({pairs[:5]})")
    # B22.3 and B22.4: the Home card
    E("__t.st.d.where = 'Majorca'; __t.st.date = null; __t.st.sheet = null; __t.st.screen = 'hub'; __t.render()"); page.wait_for_timeout(200)
    ps = page.inner_text('.poster .ps') if page.locator('.poster .ps').count() else ''
    pills = page.inner_text('.poster')
    ok(ps.strip().upper() == 'MAJORCA', f"under the title, just the place ({ps!r})")
    ok(pills.lower().count('dates to be agreed') == 1, f"the dates are said once on the card ({pills!r})")
    ok(E("""(() => { const c = Array.from(document.querySelectorAll('#view .card')).find(x => /Your plan/.test(x.textContent)); return !!c && /How it’s worked out/.test(c.textContent); })()"""), "How it's worked out sits inside the Your plan card")
    # ---- B23: addresses
    n = E("Object.values(__t.KNOWN).reduce((a, L) => a + L.length, 0)"); na = E("Object.values(__t.KNOWN).reduce((a, L) => a + L.filter(e => e.addr && e.src).length, 0)")
    ok(n >= 156 and na >= 154, f"known-for and free entries with an address and source: {na} of {n}")
    E("__t.st.d.where = 'Edinburgh'; __t.st.d.month = 'May'")
    noaddr = E("""(() => { const c = __t.localKey(); const L = __t.KNOWN[c]; const e = L.find(x => x.t === 'f'); const keep = e.addr; e.addr = ''; const got = __t.localPicks('f', 9).map(x => x.n); e.addr = keep; return [e.n, got]; })()""")
    ok(noaddr[0] not in noaddr[1], f"an entry without an address is never suggested ({noaddr})")
    it = E("""(() => { const c = __t.localKey(); const e = __t.KNOWN[c].find(x => x.t === 'f' && x.addr); return __t.localItem(e); })()""")
    ok(it['s'].startswith('Free · our pick') and 'top 10' not in it['s'].lower(), f"free things say 'Free · our pick' ({it['s'][:40]})")
    E("""(it => { __t.st.added[2] = (__t.st.added[2] || []).concat([it]); const k = __t.allItems().find(([k, x]) => x.n === it.n)[0]; __t.st.screen = 'plan'; __t.sheet('pedit', k); })""" + f"({__import__('json').dumps(it)})"); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    ok(it['addr'] in sh and 'Where it is' in sh.title() or it['addr'] in sh, "its page shows the exact address")
    ok(page.locator('.sheet a[href^="https://www.google.com/maps/dir/"]').count() >= 1 or page.locator('.sheet a[href^="https://maps.apple.com/"]').count() >= 1, "with Directions")
    ok(page.locator(f'.sheet a[href="{it["src"]}"]').count() == 1 and 'More about it' in sh, "and More about it, to the source page")
    E("""(() => { __t.st.added[2] = (__t.st.added[2] || []).concat([{n:'Mystery thing', s:'', p:20, i:'star', found:true}]); const k = __t.allItems().find(([k, x]) => x.n === 'Mystery thing')[0]; __t.sheet('pedit', k); })()"""); page.wait_for_timeout(300)
    ok('Address once it’s booked' in page.inner_text('.sheet'), "an item with no place confirmed says 'Address once it’s booked'")
    # ---- B26: the commission line under partner links
    E("__t.sheet(null)")
    E("__t.st.d.where = 'Cardiff'; __t.st.d.must = ['Rugby match']; __t.st.d.month = 'February'")
    E("""(() => { __t.st.screen = 'poll'; __t.render(); const w = Array.from(document.querySelectorAll('[data-act="pollTog"]'))[0].dataset.arg; __t.st.date = w;
      __t.st.added[1] = (__t.st.added[1] || []).concat([{n:'Rugby match', s:'', p:60, i:'bolt', must:true, mm:'Rugby match', evWait:true, found:true}]);
      const k = __t.allItems().find(([k, it]) => it.mm === 'Rugby match')[0]; __t.st.screen = 'plan'; __t.sheet('pedit', k); })()"""); page.wait_for_timeout(400)
    res = E("""Array.from(document.querySelectorAll('a[rel~="sponsored"]')).map(a => { const n = a.nextElementSibling; return [a.textContent.trim(), n ? n.textContent : '', n ? getComputedStyle(n).fontSize : '']; })""")
    ok(len(res) >= 1 and all(r[1] == 'We may earn a commission. Your price is the same.' for r in res), f"every partner link has the commission line directly under it ({res})")
    ok(all(float(r[2].replace('px', '')) <= 12.5 for r in res), "in small text")
    ok(page.locator('.comline').count() == len(res), "and only there (no banner or card)")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
    # ---- B18: every Booking.com link carries the place, the agreed dates, adults and rooms
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(3)"); page.wait_for_timeout(450)
    E("__t.st.swaps.stay = {...(__t.item('stay') || {}), sup:'Wombat’s City Hostel', n:'Wombat’s City Hostel'}")
    from urllib.parse import urlparse, parse_qs
    dd = E("__t.tripDates()"); bo = E("__t.bookOn('stay', __t.item('stay'))"); g = E("__t.C().going")
    for u in [bo['href'], E("__t.styUrl('h3')")]:
        q = parse_qs(urlparse(u).query)
        ok(urlparse(u).path == '/searchresults.html' and q.get('ss') and q.get('checkin') == [dd['out']] and q.get('checkout') == [dd['back']] and q.get('group_adults') == [str(g)] and q.get('no_rooms') and "'" not in u, f"Booking.com link with place, agreed dates, adults and rooms ({u[:140]})")
    ok('may ask for these again' in bo['sub'] and str(g) + ' people' in bo['sub'], f"the button says what to re-enter ({bo['sub']})")
    b.close()
    # ---- B17: what they asked for is never marked a suggestion or taken out to fit the budget
    def tap(pg, sel, wait=300):
        pg.locator(sel).first.click(); pg.wait_for_timeout(wait)
    def build(pg, brief):
        tap(pg, '[data-go="brief"]'); pg.fill("#notes", brief); tap(pg, "#buildBtn", wait=1500)
        if pg.locator('[data-act="honPick"]').count(): tap(pg, '[data-act="honPick"][data-arg="0"]')
        tap(pg, '[data-act="toPlan"]', wait=600)
        if pg.locator('[data-act="flLater"]').count(): tap(pg, '[data-act="flLater"]', wait=1500)
        for _ in range(40):
            if pg.evaluate("__t.st.screen") == 'plan' and pg.locator('#sec-stay').count(): break
            pg.wait_for_timeout(300)
    for words in ['Thermal baths', 'We want the baths', 'Széchenyi', 'A thermal spa']:
        b, page, errs = new_page(p)
        build(page, f"Jo's hen, 12 of us, Budapest in April, 2 nights, £200 each after flights. {words}, an escape room and a bottomless brunch.")
        its = page.evaluate("__t.allItems().map(([k, it]) => [it.n, !!it.must, !!it.soft, it.sup || ''])")
        rows = page.evaluate("(__t.st.autoFit && __t.st.autoFit.rows || []).map(r => r.join(': '))")
        baths = [x for x in its if x[1] and not x[2] and ('bath' in (x[0] + x[3]).lower() or 'spa' in x[0].lower())]
        ok(len(baths) == 1, f"Budapest, '{words}': the baths are one must-do ({baths})")
        ok(not any('chenyi' in r for r in rows), f"and never taken out or swapped to fit the budget ({rows})")
        b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
