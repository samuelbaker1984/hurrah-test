"""B58–B60 (testing chat's v124 re-check, 15 Dec; confirmed by Samuel): B58 nothing for sunset or the evening on the last day;
B59 a known-for thing with a price says "pay on the day" once, in the price; B60 "Ask for answers by" never offers
24, 25 or 26 Dec, 31 Dec or 1 Jan, but the nearest weekday before."""
import sys, datetime
from common import new_page, sync_playwright

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    # B60
    E("__t.st.d.month = 'May'")
    opts = E("__t.byOpts([__t.WK()[0]])")
    today = datetime.date.today()
    def to_date(s_):
        d = datetime.datetime.strptime(s_ + ' ' + str(today.year), '%a %d %b %Y').date()
        return d if d >= today - datetime.timedelta(days=1) else d.replace(year=today.year + 1)
    ds = [to_date(x) for x in opts]
    bad = [d for d in ds if (d.month == 12 and d.day in (24, 25, 26, 31)) or (d.month == 1 and d.day == 1)]
    ok(len(ds) == 3 and not bad and all(d.weekday() < 5 for d in ds) and ds == sorted(ds) and len(set(ds)) == 3, f"three weekdays in date order, none on Christmas or New Year ({opts})")
    if today == datetime.date(2026, 12, 15):
        ok(opts == ['Wed 23 Dec', 'Wed 30 Dec', 'Fri 8 Jan'], f"on 15 Dec: Wed 23 Dec, Wed 30 Dec, Fri 8 Jan ({opts})")
    # B58: last day, nothing for sunset or the evening
    for town, month in [('Edinburgh', 'March'), ('Krakow', 'May'), ('Lisbon', 'June'), ('Bath', 'July')]:
        E("__t.ACT.timeTo(1)"); page.wait_for_timeout(250)
        E(f"__t.st.d.where = {town!r}; __t.st.d.month = {month!r}; __t.st.d.uk = {'true' if town in ('Edinburgh', 'Bath') else 'false'}; __t.st.fromIdea = false; __t.st.notes = 'Hen do in {town}, 10 of us'; __t.st.added = {{0: [], 1: [], 2: [], 3: []}}; __t.st.screen = 'plan'; __t.render(); __t.st.localDone = false; __t.addLocal(); __t.render()")
        last = E("__t.DAYS().length - 1")
        late = E(f"__t.allItems().filter(([k, it, d]) => it && it.local && d === {last} && __t.LATERE.test(it.n + ' ' + (it.s || ''))).map(([k, it]) => it.n)")
        ok(not late, f"{town}: nothing for sunset or the evening on the last day ({late})")
    # B59: the pier says "pay on the day" once, in its price
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(250)
    e = E("__t.KNOWN.brighton ? __t.KNOWN.brighton.find(x => /Pier/.test(x.n)) : null")
    if e:
        it = E("__t.localItem(__t.KNOWN.brighton.find(x => /Pier/.test(x.n)))")
        tag = E("__t.priceTag(__t.localItem(__t.KNOWN.brighton.find(x => /Pier/.test(x.n))))")
        # rec 26 (25 Dec) replaces B59's price: the pier is free to walk on (rides extra), never "£7, book on Viator"
        ok('Pay on the day' not in it['s'] and tag.startswith('Free') and 'rides' in it['s'], f"Brighton Palace Pier: free to walk on, rides extra, said once ('{tag}'; {it['s'][:80]})")
    else:
        ok(False, "Brighton's list has the pier")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
