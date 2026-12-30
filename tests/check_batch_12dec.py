"""12 Dec batch (Samuel, B1-B6, released 15:00): B1 the Make it cheaper sheet in two parts, guide prices at the bottom and
"Or keep my plan" set apart; B2 a "Reading your brief" page until the AI answers (10 s at most), no "Covers X" that repeats the
name; B3 the searching page counts real searches and shows the last step done; B4 busy days spread out, with a sheet to pick
days; B5 map names without notes; B6 stay guide prices by place, rooms, a range, peak dates, booked prices kept without
personal details, and Booking.com links with rooms and "Availability not checked yet"."""
import sys
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    # B5
    ok(E("__t.cleanNm('Berlin Shooting Club (Treffpunkt - Pickup Point | Buchung erforderlich - Booking required)')") == 'Berlin Shooting Club', "B5: notes dropped from a map name")
    ok(E("__t.cleanNm('EXIT - Live Escape Game')") == 'EXIT - Live Escape Game', "B5: an ordinary name is kept")
    # a plan to work on
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(500)
    # B6 room maths and table
    r = E("""(() => { const st = __t.st; st.d.where = 'Prague'; st.d.month = 'June'; st.d.n = 13; st.d.day = null; st.date = null;
      return {city: __t.pxCity(), rate: __t.stayRate('h3'), pp: __t.stayPP('h3'), nights: __t.ND() - 1, N: __t.N()}; })()""")
    print("   ", r)
    ok(r['city'] == 'prague', "B6: Prague is in the price table")
    exp = round(r['rate'] * 2 * 7 * r['nights'] / r['N'])
    ok(r['N'] == 13 and abs(r['pp'] - exp) <= 1, f"B6: 13 people = 7 rooms, total shared out ({r['pp']} vs {exp})")
    ok(40 <= r['rate'] <= 70, f"B6: Prague 3-star in June about £40–£70 each a night ({r['rate']:.0f})")
    lon = E("(() => { __t.st.d.where = 'London'; return __t.stayRate('h3'); })()")
    ok(lon > r['rate'] * 1.8, f"B6: London dearer than Prague ({lon:.0f})")
    jan = E("(() => { __t.st.d.where = 'Magaluf'; __t.st.d.month = 'January'; const a = __t.stayRate('h3'); __t.st.d.month = 'July'; return [a, __t.stayRate('h3')]; })()")
    ok(jan[1] > jan[0] * 3, f"B6: Magaluf July far dearer than January ({jan})")
    unk = E("(() => { __t.st.d.where = 'Ambleside'; __t.st.d.month = 'June'; return [__t.pxCity(), __t.stayRate('h3')]; })()")
    ok(unk[0] is None and unk[1] == 45, "B6: places not in the table keep the flat rate")
    ok(E("__t.stayGuideTxt(48)") == '£40–£55 each (guide)', f"B6: the range text ({E('__t.stayGuideTxt(48)')})")
    pk = E("(() => { __t.st.d.where = 'Cirencester'; __t.st.d.month = 'March'; __t.st.d.day = 17; const a = __t.peakNow(); __t.st.d.day = null; return a && a.n; })()")
    ok(pk == 'Cheltenham Festival week', f"B6: Cheltenham Festival week near Cirencester ({pk})")
    E("__t.st.d.where = 'Prague'; __t.st.d.month = 'June'; __t.render()")
    # B6 item 5: booked price kept with no personal details
    o = E("(() => { __t.stayObs({i:'bed', stype:'h3'}, 1200); return __t.st.stayObs.slice(-1)[0]; })()")
    print("   ", o)
    ok(o and set(o.keys()) == {'dest', 'stype', 'month', 'dow', 'pppn'}, "B6: a booked stay keeps only place, type, month, weekday and price")
    # B6 Booking.com link: rooms and the availability note
    bo = E("(() => { const it = __t.item('stay'); return it ? __t.bookOn('stay', it) : null; })()")
    print("   ", bo and {k: bo[k] for k in ('href', 'note')})
    if bo:
        ok('no_rooms=' in bo['href'] and 'no_rooms=1&' not in bo['href'] or E("__t.C().going") <= 2, "B6: Booking.com link asks for rooms for the group")
        ok('Availability not checked yet' in ((bo.get('note') or '') + (bo.get('sub') or '')), "B6: no dates yet: 'Availability not checked yet'")
    # B1 the cheaper sheet
    E("__t.st.d.hi = 120; __t.st.d.lo = 80; __t.st.sheet = 'versions'; __t.st.arg = 'less'; __t.render()"); page.wait_for_timeout(400)
    sh = page.inner_text("#sheet") if page.locator("#sheet").count() else ''
    if not sh: sh = page.locator(".sheet").last.inner_text() if page.locator(".sheet").count() else ''
    print("   sheet:", sh[:300].replace('\n', ' | '))
    ok("Keep my plan" in sh, "B1: 'Keep my plan' at the bottom")
    if "Guide prices" in sh:
        ok(sh.rfind("Guide prices") > sh.find("Or pick a ready-made version") if "Or pick a ready-made version" in sh else True, "B1: guide prices below the ready-made versions")
    E("__t.st.sheet = null; __t.render()")
    # B4 busy day
    r4 = E("""(() => { const it = n => ({n, s:'about 15 min by taxi from your stay', i:'bolt', p:40, must:true, found:true});
      __t.st.added[1] = (__t.st.added[1] || []).concat([it('Clay pigeon shooting'), it('Golf'), it('Escape room')]); __t.st.autoMoved = {};
      const before = __t.busyDays(); __t.spreadPlan(); return {before, after: __t.busyDays(), moved: Object.keys(__t.st.autoMoved || {}).length}; })()""")
    print("   ", r4)
    ok(1 in r4['before'], "B4: three activities plus travel make the day packed")
    ok(r4['moved'] >= 1, "B4: spreading moves at least one to another day")
    # B121.5 (16 Dec): daytime must-dos never move to the first or last day, even if the day stays full
    ok(not E("__t.allItems().some(([k, it, d]) => it.must && ['Clay pigeon shooting','Golf','Escape room'].includes(it.n) && (d === 0 || d === __t.DAYS().length - 1))"), "B121.5: no must-do moved to the first or last day")
    E("__t.st.screen = 'plan'; __t.st.open = {0:true, 1:true, 2:true}; __t.render()"); page.wait_for_timeout(300)
    v = page.inner_text("#view")
    ok("to spread the weekend" in v, "B4: the moved activity says it moved to spread the weekend")
    E("__t.st.sheet = 'busyDay'; __t.st.arg = '1'; __t.render()"); page.wait_for_timeout(300)
    ok(page.locator('[data-act="busyPick"]').count() >= 2 and page.locator('[data-act="busySave"]').count() == 1, "B4: the busy-day sheet has day pickers and 'Save these days'")
    E("__t.st.sheet = null; __t.render()")
    # B2 reading page and the tidy description
    ok(E("__t.aiParts({name:'Pottery class', parts:[{name:'Pottery class', gbp:40}]})") == 'About £40 each.', "B2: no 'Covers pottery class' when it repeats the name")
    ok('Covers' in E("__t.aiParts({name:'Afternoon tea', parts:[{name:'Afternoon tea', gbp:35}, {name:'bottomless fizz', gbp:15, optional:true}]})"), "B2: kept when it adds something")
    E("__t.st.readT0 = Date.now(); __t.go('reading')"); page.wait_for_timeout(300)
    ok("Reading your brief" in page.inner_text("#view"), "B2: the reading page shows while the AI works")
    # B3 searching page
    E("__t.st.srch = 2; __t.st.srchDone = 3; __t.st.srchTot = 8; __t.st.searchFail = false; __t.go('searching')"); page.wait_for_timeout(300)
    ok("3 of 8 searches done" in page.inner_text("#view"), "B3: the searching page counts real searches")
    E("__t.st.srch = 4; __t.render()"); page.wait_for_timeout(200)
    ok(page.locator("#view .srchstep, #view .item, #view .card").count() >= 1 and not errs, "B3: the last step is reached")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()

print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED")
sys.exit(1 if fails else 0)
