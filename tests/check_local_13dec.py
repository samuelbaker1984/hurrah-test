"""Samuel, 13 Dec 13:05: beaches by place and season (nearest seaside first, never a beach club in the UK); what each place
is known for and a free top-10 thing by vibe and season, added after the partner activities where a day has room; over
budget, paid extras make way for free things."""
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
    ns = E("__t.nearSea('Chatham', 3).map(x => x[0])"); print("   ", ns)
    ok(ns and ns[0] == 'Whitstable', "Chatham's nearest seaside is Whitstable")
    ok(E("__t.isSeaside('Bournemouth')") and not E("__t.isSeaside('Chatham')"), "Bournemouth is seaside, Chatham isn't")
    r = E("""(() => { let beachJune = 0, beachMar = 0, club = 0; for (let i = 0; i < 300; i++) { const a = __t.ideaFrom(false, false, 'June', 'chilled'), c = __t.ideaFrom(false, false, 'March', 'chilled'); if (/Bournemouth|Brighton/.test(a) && /beach/i.test(a)) beachJune++; if (/beach/i.test(c)) beachMar++; if (/beach club/i.test(a + c)) club++; } return [beachJune, beachMar, club]; })()""")
    print("   ", r)
    ok(r[2] == 0 and r[1] == 0, "UK ideas: never a beach club; no beach in March")
    k = E("""(() => { for (let i = 0; i < 200; i++) { const a = __t.ideaFrom(false, true, 'September', 'party'); if (/Munich/.test(a)) return a; } return ''; })()""")
    ok(k == '' or 'oktoberfest' in k.lower(), f"a Munich party idea in September includes Oktoberfest ({k[:90]})")
    E("__t.st.d.where = 'Munich'; __t.st.d.month = 'September'; __t.st.ideaQ = {vibe:'party'}; __t.st.found = null")
    pk = E("__t.localPicks('k', 2).map(e => e.n)"); print("   ", pk)
    ok(pk and pk[0] == 'Oktoberfest', "Munich in September, party: Oktoberfest comes first")
    E("__t.st.d.month = 'January'")
    ok('Oktoberfest' not in E("__t.localPicks('k', 3).map(e => e.n)") and 'Bathing in the Isar at Flaucher' not in E("__t.localPicks('f', 6).map(e => e.n)"), "out of season: no Oktoberfest or river bathing in January")
    E("__t.st.d.where = 'Majorca'; __t.st.d.month = 'June'")
    ok(E("__t.localPicks('k', 2).length") == 0, "places not on the list get nothing made up")
    # plan order: known for + free added where a day has room
    E("__t.st.d.where = 'Prague'; __t.st.d.month = 'June'; __t.st.ideaQ = {vibe:'chilled'}; __t.st.localDone = false; __t.addLocal()")
    la = E("__t.st.localAdded"); print("   ", la)
    la2 = E("__t.allItems().filter(([k, it, d]) => it.local && !it.eve && d !== __t.DAYS().length - 1).map(([k, it]) => it.n)")  # B115/B116 (16 Dec) reserve the last morning and the arrival evening first
    ok(la and 'Beer spa' in la and (not la2 or la2[0] == 'Beer spa' or la.index('Beer spa') <= 2), f"the known-for thing comes first among the other extras (beer spa, chilled) ({la})")
    ok(E("(() => { const x = __t.allItems().find(([k, it]) => it.local); return !!x && __t.dayLoad(x[2]) <= __t.dayCap(x[2]) + 0.01; })()"), "nothing is crammed: it goes on a day with room")
    E("__t.st.added = {}; __t.st.removed = {quad:true, aft:true}; __t.st.localDone = false; __t.addLocal()")
    la = E("__t.st.localAdded"); print("   ", la)
    ok(la and len(la) >= 2, "with room, one known-for thing and free things are added")
    its = E("__t.allItems().filter(([k, it]) => it.local).map(([k, it]) => [it.n, it.p, it.s])"); print("   ", its)
    ok(any(x[1] == 0 and 'Free · our pick' in x[2] for x in its), "the free one shows as 'Free · our pick' (B23, 15 Dec)")
    # over budget: paid extras make way for free things
    E("__t.st.found = {town:'Prague', place:'Prague', stays:[], food:[], cafes:[], night:[], pubs:[], acts:[], kind:{}}; __t.st.autoFit = null")
    s0 = E("__t.share()"); E(f"__t.st.d.total = false; __t.st.d.hi = {round(s0) - 40}; __t.autoFit()")
    f = E("__t.st.autoFit"); print("   ", f)
    ok(f and f['now'] < round(s0) and any('free' in r[1] or r[0] in ('Swapped', 'Took out', 'Stay') for r in f['rows']), "over budget: cheaper stay or free swaps bring it down")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
