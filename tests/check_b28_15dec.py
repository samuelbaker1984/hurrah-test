"""Samuel, 15 Dec 12:12 (Bratislava stag, "Private boat"), B28 and B27.1:
1. "Book on Viator" no longer opens a second sheet: one option links straight to Viator; several are listed on the
   item page (top 3, ours first, under 4 stars only when nothing better), then "See more on Viator".
2. A must-do confirmed on page 2 isn't asked about again in the plan ("Not what you meant?").
3. The item page never says "Estimated price · No price yet": only "No price yet"."""
import sys
from common import new_page, sync_playwright
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
P = lambda t, r, u, f=146: {"title": t, "rating": r, "reviews": 4, "from": f, "minutes": 240, "url": u, "g": 1}
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    E("__t.st.d.where = 'Bratislava'; __t.st.d.month = 'June'; __t.st.ideaQ = {vibe:'party'}; __t.st.screen = 'plan'; __t.render()")
    ak = E("__t.allItems().find(([k, it]) => ['bolt','sun'].includes(it.i) && k !== 'stay')[0]")
    row = "(i, t, s, a) => `<a ${a}><b>${t}</b><i>${s}</i></a>`"
    one = [P("Bratislava Boat Trip to the Devin Castle", 3.8, "https://www.viator.com/tours/x1")]
    h = E(f"(() => {{ const it = __t.item('{ak}'); return __t.vtRows('{ak}', it, {one!r}, {row}); }})()")
    ok(h.count("<a ") == 1 and "viator.com/tours/x1" in h and "vtOpen" not in h and "Book on Viator" in h, "one option: a single 'Book on Viator' row that opens the product on Viator")
    many = [P("Low rated boat", 3.1, "https://www.viator.com/tours/a"), P("Danube private boat", 4.7, "https://www.viator.com/tours/b"),
            P("Party boat", 4.2, "https://www.viator.com/tours/c"), P("Sunset cruise", 4.9, "https://www.viator.com/tours/d"), P("Fourth good", 4.5, "https://www.viator.com/tours/e")]
    picks = E(f"__t.vtPicks('{ak}', __t.item('{ak}'), {many!r}).map(p => p.title)")
    ok(len(picks) == 3 and "Low rated boat" not in picks, f"several options: top 3, and one under 4 stars is left out when better ones exist ({picks})")
    low = [P("Only low", 3.5, "https://www.viator.com/tours/z")]
    ok(E(f"__t.vtPicks('{ak}', __t.item('{ak}'), {low!r}).length") == 1, "a low-rated option is still offered when it's the only one")
    h = E(f"__t.vtRows('{ak}', __t.item('{ak}'), {many!r}, {row})")
    ok(h.count("viator.com/tours/") == 3 and "vtOpen" not in h, "several options are listed on the item page itself, no second sheet")
    E(f"__t.ACT.vtOpen('{ak}')"); page.wait_for_timeout(200)
    ok(E("__t.st.itView") in (None, '') or E("__t.st.sheet") == 'pedit', "vtOpen opens the item page, not the Viator sheet")
    E("__t.st.d.mustSel = Object.assign({}, __t.st.d.mustSel, {'Private boat': 'boat'})")
    ok(E("__t.mustConf('Private boat')") and not E("__t.mustConf('Something unconfirmed')"), "a must-do picked on page 2 counts as confirmed")
    E(f"(() => {{ const it = __t.item('{ak}'); it.p = 0; it.nf = false; it.free = false; it.ok = false; it.own = false; }})(); __t.sheet('pedit', '{ak}')"); page.wait_for_timeout(250)
    t = page.inner_text('.sheet')
    ok("Estimated price · No price yet" not in t, "no 'Estimated price · No price yet'")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
