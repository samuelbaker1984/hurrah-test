"""Samuel, 15 Dec 12:37 (B29): a Brighton plan's Viator search found Brighton near Melbourne, and "Brighton Palace Pier" became
a must-do though the brief never asked for it (the town's own name matched the entry's name). Also the pier's price said
"Pay on the night"."""
import sys
from common import new_page, sync_playwright
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    E("__t.st.d.where = 'Brighton'; __t.st.d.month = 'July'; __t.st.fromIdea = false; __t.st.notes = 'Stag do in Brighton for 10 of us in July, go karting and a big night out'; __t.render()")
    g = E("__t.vtGeo()")
    ok(g.get('country') == 'United Kingdom' and abs(g.get('lat', 0) - 50.82) < 0.2 and abs(g.get('lng', 9) + 0.14) < 0.3, f"a UK trip sends Viator the country and the town's rounded position ({g})")
    names = E("__t.askedKnown().map(e => e.n)")
    ok(not any('Pier' in n for n in names), f"the town's name in the brief doesn't make Brighton Palace Pier a must-do ({names})")
    E("__t.st.notes = 'Stag do in Brighton, we want to do the Palace Pier'")
    names = E("__t.askedKnown().map(e => e.n)")
    ok(names == [] or all('Pier' in n for n in names), f"'palace' alone isn't enough either; named piers need 'pier' wording handled by the brief reader ({names})")
    E("__t.st.d.where = 'Budapest'; __t.st.d.uk = false; __t.st.notes = 'Hen do in Budapest, we want Szechenyi'")
    names = E("__t.askedKnown().map(e => e.n)")
    ok(any('Sz' in n for n in names), f"a named known-for thing still counts (Budapest, Széchenyi) ({names})")
    ok(E("__t.vtCountry()") in ('', 'Hungary'), "abroad, the country is sent only when we know it")
    # B31 (Samuel, 15 Dec 12:47): Jane's hen, Newcastle
    brief = "I want a nice weekend for Jane, somewhere in the UK, maybe Newcastle, with a spa day. 3 days in total with a £300 budget."
    ms = E(f"__t.parse({brief!r}).must")
    ok(not any('somewhere' in m.lower() or m.lower() == 'uk' for m in ms) and any('spa' in m.lower() for m in ms), f"'somewhere in the UK' isn't a must-do; the spa day is ({ms})")
    E(f"__t.st.notes = {brief!r}; __t.st.fromIdea = false; __t.st.d.where = 'Newcastle'; __t.st.d.month = 'June'; __t.st.d.type = 'hen'")
    r = E("""(() => { __t.st.d.must = ['Spa']; __t.st.d.mustSel = {}; __t.st.swaps = {}; __t.st.added = {};
      __t.placeMusts(null); __t.keepMusts(); const L = __t.DAYS0().length; const hit = __t.allItems().find(([k, it]) => it && it.mm === 'Spa'); return [L, hit ? hit[2] : null, hit ? hit[0] : null]; })()""")
    ok(r[0] >= 3 and r[1] not in (0, r[0] - 1), f"the spa day goes on a middle day, not the arrival or last day ({r})")
    E("__t.st.screen = 'plan'; __t.render(); __t.st.localDone = false; __t.addLocal()")
    la = E("__t.st.localAdded"); print("   ", la)
    ok(len(la) >= 2, f"known-for and free things are added wherever there's room, not just one ({la})")
    ok(E("__t.allItems().filter(([k, it, d]) => it && it.local).every(([k, it, d]) => !__t.busyDays().includes(d))"), "no extra goes on a packed day")
    # B32 (Samuel, 15 Dec 13:00): everything in the typed brief is a must-do; partners fill spare days before free things
    E("__t.st.fromIdea = false; __t.st.notes = 'Hen do in Budapest, 2 nights, an escape game and a big night'")
    ok(not E("__t.isSoft('Escape room')") and not E("__t.isSoft('Night out')"), "whatever words they used, what the brief reader took from it is a must-do")
    E("__t.st.fromIdea = true; __t.st.ideaText = __t.st.notes")
    ok(not E("__t.isSoft('Escape room')"), "B78 (15 Dec): an idea they took is a must-do too")
    E("__t.st.fromIdea = false")
    E("__t.st.d.where = 'Newcastle'; __t.st.d.must = ['Spa']; __t.st.d.mustSel = {}; __t.st.swaps = {}; __t.st.added = {}; __t.placeMusts(null); __t.keepMusts()")
    L = [{"title": "Newcastle Gin Tasting Tour", "rating": 4.8, "reviews": 50, "from": 35, "minutes": 120, "url": "https://www.viator.com/tours/n1"},
         {"title": "Low rated thing", "rating": 3.2, "reviews": 9, "from": 20, "minutes": 60, "url": "https://www.viator.com/tours/n2"},
         {"title": "Hadrian's Wall day trip", "rating": 4.6, "reviews": 300, "from": 60, "minutes": 300, "url": "https://www.viator.com/tours/n3"}]
    E(f"__t.st.d.hi = null; __t.partnerFill({L!r}); __t.st.localDone = false; __t.addLocal()")  # B118 (16 Dec): extras need budget too; no budget set here
    pa = E("__t.st.partnerAdded"); la = E("__t.st.localAdded"); print("   ", pa, la)
    ok(len(pa) >= 1 and "Low rated thing" not in pa, f"partner activities go in first where there's room, under 4 stars left out ({pa})")
    ok(E("__t.allItems().filter(([k, it, d]) => it && (it.partner || it.local)).every(([k, it, d]) => !__t.busyDays().includes(d))"), "no partner or free extra goes on a packed day")
    # B33 (Samuel, 15 Dec 13:15): a list with no "we want" is still read part by part
    ms = E("__t.parse('Stag do in Prague. Pedalos, a good night out and a strip club. 10 lads, £500 budget in August.').must")
    ok(all(x in ms for x in ['Pedalos', 'Strip club']) and len(ms) == 2, f"Pedalos and a strip club are must-dos; the strip club covers the night out (B192, Samuel 22 Dec) ({ms})")
    ms = E("__t.parse(\"Tom’s stag! About 14 of us, Majorca in June, ideally Friday to Monday, flying from London. Budget about £350 each, including flights. He’d love quad biking. A few of the lads are worried about cost, so nothing silly.\").must")
    ok(ms == ['Quad biking'], f"no junk must-dos from the other parts of a brief ({ms})")
    # B34 (Samuel, 15 Dec 13:23): a big budget is used
    r = E("""(() => { __t.ACT.timeTo(1); __t.st.found = {town:'Majorca', place:'Majorca', stays:[], food:[], cafes:[], night:[], pubs:[], acts:[], kind:{}}; const s0 = __t.share(); __t.st.d.total = false; __t.st.d.hi = 2000; __t.st.autoFit = null; __t.autoUp(); return [Math.round(s0), Math.round(__t.share()), (__t.item('stay') || {}).stype]; })()""")
    ok(r[1] > r[0] * 1.3 and r[1] <= 1800, f"with £2,000 each the plan uses more of it: a nicer stay ({r})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
