"""B297-B304 (Samuel, 27 Dec 15:25: "Please build B297 to B304 ... I agreed the recommended change for all eight"):
the testing chat's fixes from its v207 test. B297 one locked figure; B298 a deposit said paid but not confirmed stays in Still to come in;
B299 the kitty label counts the same people as the split; B300 settle up has one line per person owed, each with Pay, and the
explanations behind a link; B301 no "Your trip" card on the friend's Home on the trip; B302 the backup reader's stay, travel and
promises (AI reader off); B303 the locked Plan tab uses the trip's name; B304 the winter floor holds for the low end of the guide range."""
import re
from common import *
from playwright.sync_api import sync_playwright
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
money = lambda x: float(str(x).replace('£', '').replace(',', '').replace('−', '-'))
near2 = lambda a, b: abs(a - b) < 0.011
pounds = lambda t: set(re.findall(r'£[\d,]+\.\d\d', t))

def build(page, brief):
    page.click('[data-go="brief"]'); page.fill('#notes', brief); page.wait_for_timeout(300)
    tap(page, '#buildBtn', wait=900)
    for _ in range(4):
        sel = page.locator('[data-act="mustSel"]')
        if not sel.count(): break
        sel.first.click(); page.wait_for_timeout(200)
    p2 = page.inner_text('#view')
    page.click('[data-act="toPlan"]'); page.wait_for_timeout(500)
    if page.locator('.sheet [data-act="travelPick"]').count(): page.locator('.sheet [data-act="travelPick"]').first.click(); page.wait_for_timeout(600)
    if screen(page) == 'flights': page.locator('[data-act="flLater"], [data-act="flBuild"]').first.click(); page.wait_for_timeout(600)
    for _ in range(80):
        if screen(page) in ('plan', 'flights'): break
        page.wait_for_timeout(500)
    return p2

with sync_playwright() as p:
    b, page, errs = new_page(p); E = page.evaluate
    # ---- B297: one figure from locking, on every screen
    E("__t.ACT.timeTo(4)"); page.wait_for_timeout(400)
    ls = E("__t.st.lockShare"); sh = E("__t.share()")
    E("__t.tabTo('home')"); page.wait_for_timeout(300); home = pounds(page.inner_text('#view'))
    E("__t.tabTo('money')"); page.wait_for_timeout(300); coll = pounds(page.inner_text('#view'))
    E("__t.sheet('moneyHow')"); page.wait_for_timeout(300); how = re.findall(r'Each person pays\n(£[\d,.]+)', page.inner_text('div.sheet')); E("__t.st.sheet = null; __t.render()")
    ok(ls == 325.45 and sh == 325.45 and home == {'£325.45'} and coll == {'£325.45'} and how and set(how) == {'£325.45'},
       f"B297: after locking, Home, Collect the money and How it's worked out all say £325.45, the figure stored at locking ({ls}, {sh}, {home}, {coll}, {how})")
    q = E("(() => { const it = __t.allItems().find(([, x]) => x && x.quoted && !x.ok); return it ? [it[1].p, it[1].pEst] : null; })()")
    ok(q is not None and abs(q[0] - q[1]) > 0.5, f"B297: the sample still has a supplier's quote not yet accepted, at a different price from the estimate ({q})")
    E("__t.ACT.pTimeTo(2)"); page.wait_for_timeout(300); E("__t.st.depAsked = true; __t.tabTo('home')"); page.wait_for_timeout(300)
    fh = pounds(page.inner_text('#view'))
    E("__t.tabTo('money')"); page.wait_for_timeout(300); fm = pounds(page.inner_text('#view'))
    ok(fh == {'£325.45'} and '£325.45' in fm, f"B297: the friend sees the same £325.45 on Home and Money ({fh}, {sorted(fm)[:6]})")
    E("__t.ACT.timeTo(5)"); page.wait_for_timeout(400); E("__t.tabTo('money')"); page.wait_for_timeout(300)
    v = page.inner_text('#view'); sv = re.search(r'£([\d,]+\.\d\d) less each than the £([\d,]+\.\d\d) when you locked the guest list \(£([\d,]+\.\d\d) in total\)', v)
    ok(sv and money(sv.group(2)) == 325.45 and abs(money(sv.group(2)) - money(sv.group(1)) - E("__t.share()")) < 0.001,
       f"B297: 'came in under the plan' names the locked £325.45, and £325.45 − the saving = the share now ({sv and sv.groups()}, {E('__t.share()')})")
    # ---- B298: Lee's deposit, said paid but not confirmed, stays in Still to come in
    E("(() => { __t.st.mSeg = 'bal'; __t.render(); })()"); page.wait_for_timeout(200)
    vb = page.inner_text('#view')
    lee = re.search(r'Lee[^\n]*\n(?:[^\n]*\n){0,3}?−?£([\d,]+\.\d\d)', vb); come = re.search(r'STILL TO COME IN\s+(?:Action needed\s+)?£([\d,]+\.\d\d)', vb, re.I)
    dep, bal = E("__t.depOf()"), E("__t.balOf()")
    ok(lee and abs(money(lee.group(1)) - (dep + bal)) < 0.001 and money(lee.group(1)) == 308.66, f"B298: Lee's row is £308.66, the £{dep} deposit to confirm plus the £{bal} balance ({lee and lee.group(1)})")
    nodep = E("__t.payIds().filter(i => !['paid', 'said'].includes(__t.st.dep[i])).length")  # money review fault 3 (28 Dec): deposits never paid are in it too
    ok(come and near2(money(come.group(1)), 1346.96 + nodep * dep), f"B298: Still to come in counts it: £1,346.96 plus {nodep} deposits never paid ({come and come.group(1)})")
    ok('Balance £207.66 not paid yet' in vb, "B298: Lee's row says the balance isn't paid yet")
    lid = E("__t.payIds().find(i => __t.PN(i) === 'Lee')")
    E(f"(() => {{ __t.st.dep['{lid}'] = 'paid'; __t.render(); }})()"); page.wait_for_timeout(200)
    vb2 = page.inner_text('#view'); lee2 = re.search(r'Lee[^\n]*\n(?:[^\n]*\n){0,3}?−?£([\d,]+\.\d\d)', vb2); come2 = re.search(r'STILL TO COME IN\s+(?:Action needed\s+)?£([\d,]+\.\d\d)', vb2, re.I)
    ok(lee2 and money(lee2.group(1)) == 207.66 and come2 and near2(money(come2.group(1)), 1245.96 + nodep * dep), f"B298: once confirmed, Lee's row is £207.66 and Still to come in £1,245.96 plus the deposits never paid ({lee2 and lee2.group(1)}, {come2 and come2.group(1)})")
    # ---- B299: the kitty label counts everyone in the split
    E("__t.ACT.timeTo(6)"); page.wait_for_timeout(400); E("__t.tabTo('kitty')"); page.wait_for_timeout(300)
    vk = page.inner_text('#view')
    ok(re.search(r'Put in \(8 × £40, Harry’s £40 to confirm\)', vk), f"B299: 'Put in (8 × £40, Harry’s £40 to confirm)' ({[l for l in vk.split(chr(10)) if 'Put in' in l]})")
    ok('8 of 9' in vk and '7 of 8' not in vk and '£13.50 each' in vk, f"B299: 'Round at Bar Abaco · 8 of 9 · £13.50 each' ({[l for l in vk.split(chr(10)) if ' of ' in l][:3]})")
    before = E("JSON.stringify(__t.payIds().map(i => __t.kShare ? __t.kShare(i) : 0))") if E("typeof __t.kShare === 'function'") else None
    # ---- B300: settle up, one line per person owed kitty money, each with Pay
    E("__t.ACT.timeTo(7)"); page.wait_for_timeout(400); E("__t.go('settle')"); page.wait_for_timeout(300)
    vs = page.inner_text('#view')
    owe = re.findall(r'You owe (\w+)\n−£([\d,]+\.\d\d)', vs); owed = re.findall(r'(\w+) owes you\n£([\d,]+\.\d\d)', vs)
    tot = re.search(r'Adds up to\n(−?£[\d,]+\.\d\d)', vs); head = re.search(r'OVERALL, YOU PAY OUT\s+£([\d,]+\.\d\d)', vs)
    s_ = round(sum(money(g) for _, g in owed) - sum(money(g) for _, g in owe), 2)
    ok(len(owe) >= 8 and tot and abs(money(tot.group(1)) - s_) < 0.001 and head and abs(money(head.group(1)) + s_) < 0.001,
       f"B300: one line per person you owe ({len(owe)}), and the lines add up to the total ({s_}, {tot and tot.group(1)}, {head and head.group(1)})")
    pays = E("document.querySelectorAll('#view [data-settlecard] .owb.py, #view [data-settlecard] [data-sheet=\"payPerson\"].owb').length")
    ok(pays >= len(owe), f"B300: each line you owe has Pay ({pays} buttons for {len(owe)} lines)")
    ok('Kitty money back ·' not in vs and 'Tap to see each' not in vs, "B300: no folded 'Kitty money back · 8 people' line")
    ok('Only the people who owe you see this' not in vs and 'never holds the money' not in vs and 'How settling up works' in vs, "B300: the two explanations are behind 'How settling up works'")
    page.click('#view [data-sheet="settleHow"]'); page.wait_for_timeout(300); hs = page.inner_text('div.sheet')
    ok('never holds the money' in hs and 'Only the people who owe you see' in hs, f"B300: the link opens both explanations ({hs[:120]!r})")
    E("__t.st.sheet = null; __t.render()")
    # ---- B301: the friend's Home on the trip
    E("__t.ACT.pTimeTo(4)"); page.wait_for_timeout(400); E("__t.go('phome')"); page.wait_for_timeout(300)
    vf = page.inner_text('#view')
    ok(E("__t.st.stage") == 'trip' and 'YOUR TRIP' not in vf.upper().replace('YOUR TRIP\'S', '') and 'Your costs' not in vf and 'Based on' not in vf,
       f"B301: on the trip, no 'Your trip' card, no 'Your costs' or 'Based on 12 going' ({E('__t.st.stage')})")
    ok(all(x in vf for x in ('Next up', 'The weekend on a map', 'TO DO', 'Your flights', 'Add a bill you paid')), f"B301: Next up, the map, To do, flights and 'Add a bill you paid' stay ({vf.replace(chr(10), ' | ')[:300]!r})")
    E("__t.ACT.pTimeTo(3)"); page.wait_for_timeout(300); E("__t.go('phome')"); page.wait_for_timeout(300)
    ok('YOUR TRIP' in page.inner_text('#view').upper(), "B301: before the trip, the 'Your trip' card is still there")
    # ---- B303: the locked Plan tab uses the trip's name
    E("__t.ACT.timeTo(4)"); page.wait_for_timeout(400); E("__t.st.tab = 'itin'; __t.go('itin')"); page.wait_for_timeout(300)
    vp = page.inner_text('#view')
    ok('Tom’s last stand · Majorca' in vp and 'Tom’s stag · Majorca' not in vp, f"B303: 'Tom’s last stand · Majorca' on the locked Plan tab ({[l for l in vp.split(chr(10)) if 'Majorca' in l][:2]})")
    # ---- B304: the winter floor holds for the low end of the range
    def setp(where, month): E(f"(() => {{ __t.st.d = {{...__t.st.d, where: {where!r}, month: {month!r}, nights: 3, day: null, days: null}}; __t.st.date = null; __t.st.dates = null; }})()")
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    setp('Val Thorens', 'January'); nts = E("__t.nights()"); lo, hi = E("__t.stayRange(__t.stayPP('h4'), 'h4')")
    ok(nts == 3 and lo >= 600 and hi >= lo, f"B304: Val Thorens 4-star in January, 3 nights: the guide starts at £600 or more (£{lo}–£{hi}, {nts} nights)")
    t4 = E("__t.stayGuideTxt(__t.stayPP('h4'), 'h4')"); ok(money(re.match(r'£([\d,]+)', t4).group(1)) >= 600, f"B304: the guide text too ({t4})")
    lo3, _ = E("__t.stayRange(__t.stayPP('h3'), 'h3')"); ok(lo3 >= 480, f"B304: 3-star there: at least £480 for 3 nights (£160 a night) ({lo3})")
    setp('Val Thorens', 'July'); ok(E("__t.stayFloorPP('h4')") == 0, "B304: July keeps no floor")
    setp('Barcelona', 'January'); ok(E("__t.stayFloorPP('h4')") == 0, "B304: no floor away from the ski resorts")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()

    # ---- B302: the backup reader (the AI reader is not set up here, so this is the word reader)
    b, page, errs = new_page(p); E = page.evaluate
    P = lambda t: E(f"(() => {{ const o = __t.parse({t!r}); return {{must: o.must || [], stay: o.stayWant || '', travel: o.travel || ''}}; }})()")
    cases = [
        ("Tom's stag, 10 lads, Krakow, March. Staying in a hostel, going by train. Tom doesn't drink. Go-karting and a steak dinner.", 'Hostel', 'train'),
        ("Stag for Dan in Edinburgh, 12 of us, May. Going by car, staying in a hotel. Dan is sober. Must do: paintball", 'Hotel', 'car'),
        ("Hen do for Amy in Brighton, 8 girls, June. We're staying in a 4-star hotel and getting the coach down. Amy's not drinking. Cocktail class, spa day.", '4-star hotel', 'coach'),
        ("Joe's stag in Bath, 6 people, April. Want: escape room, staying in an apartment, travelling by train", 'Apartment', 'train'),
    ]
    for br, stay, tr in cases:
        o = P(br)
        bad = [m for m in o['must'] if re.search(r'hostel|hotel|apartment|train|coach|\bcar\b|drink|sober', m, re.I)]
        ok(not bad and o['stay'].lower() == stay.lower() and o['travel'] == tr, f"B302: {br[:40]!r}…: stay {o['stay']!r}, travel {o['travel']!r}, no must-do made of them ({o['must']})")
    o = P("Stag in Silverstone, 8 of us, July. Supercar driving and a hotel pool party.")
    ok('Supercar driving' in o['must'] and o['travel'] == '', f"B302: 'supercar driving' is still a must-do, not travel ({o})")
    o = P("Stag in York, 8 of us, July. No hostels please. Go-karting.")
    ok(o['stay'] == '' and 'Go-karting' in o['must'], f"B302: 'no hostels' doesn't set a hostel ({o})")
    E("(() => { __t.st.notes = 'Tom’s stag in Krakow. Tom doesn’t drink.'; __t.st.d = {...__t.st.d, name: 'Tom', type: 'stag'}; })()")
    ok(E("__t.dryHon()"), "B302: 'Tom doesn’t drink' with a phone's curly apostrophe is a promise")
    for t in ("Tom's not drinking.", "Tom is off the booze.", "Tom has given up drinking.", "Tom is sober."):
        E(f"__t.st.notes = {t!r}"); ok(E("__t.dryHon()"), f"B302: {t!r} is a promise")
    E("__t.st.notes = 'Tom loves a drink.'"); ok(not E("__t.dryHon()"), "B302: 'Tom loves a drink' isn't")
    b.close()
    b, page, errs = new_page(p); E = page.evaluate
    p2 = build(page, "Tom's stag, 10 lads, Krakow, March, 2 nights. Staying in a hostel, going by train. Tom doesn’t drink. Go-karting and a steak dinner.")
    ok(E("__t.st.ai && __t.st.ai.off") == 'setup', "B302: the AI reader is off for this check")
    ok('Staying in a hostel' not in p2 and 'Going by train' not in p2 and re.search(r'Stay\nHostel', p2) and re.search(r'Getting there\nBy train', p2),
       f"B302: What we heard shows Stay: Hostel and Getting there: By train, not as must-dos ({p2.replace(chr(10), ' | ')[300:700]!r})")
    vp = page.inner_text('#view')
    ok(screen(page) == 'plan' and E("__t.st.travel") == 'train' and E("__t.st.noFl"), f"B302: the travel question is skipped: by train ({screen(page)}, {E('__t.st.travel')})")
    ok('Tom doesn’t drink: no bars or boozy activities' in vp, "B302: the plan shows the promise 'Tom doesn’t drink: no bars or boozy activities'")
    ok(not re.search(r'(hostel|train)[^\n]*not found yet', vp, re.I), f"B302: no 'staying in a hostel' or 'going by train' marked not found yet ({[l for l in vp.split(chr(10)) if 'not found' in l]})")
    ok(E("(__t.allItems().find(([k]) => k === 'stay') || [])[1].stype") == 'hostel', "B302: the stay is a hostel")
    ok(not errs, f"B302: no page errors {errs[:2]}")
    b.close()
print('\nALL PASSED' if not FAILS else f'FAILED: {FAILS}')
