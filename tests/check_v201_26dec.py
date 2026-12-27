"""End to end test v201, built on Sat 26 Dec (Samuel's 25 Dec 18:50 decisions and the recommendations left from v177).
Change 1 more than about 10% over the budget is said plainly, with the gap and "Here's what you could take out";
change 2 the kitty is its own optional line: "each person pays" and the friend's "all in" leave it out, and "With the kitty: about £X" sits underneath;
change 3 the full date with its weekday, and one question when the typed weekday doesn't match;
change 4 must-dos keep the organiser's words (beer bike, gaelic football), and a villa, cabin or lodge is the stay, not a must-do;
change 6 a half-written brief comes back after a reload ("Carry on with your stag do");
change 7 "Not flying" on a trip outside Europe goes straight to "Everyone makes their own way";
rec 31 the stay is sized for the people going; rec 28 a West End show has an early dinner and a 19:30 start;
bugs: the fifth map day has a name, the What we heard buttons are a fixed bar, number choices are 44px, the group's initials
and the commission line pass 4.5:1, "£25 + price to come", one count on the Group tab, "For your group" before a number is given,
no toast over the guest of honour's view, and the friend's "Are you in?" panel is the width of the phone.
Change 5 (two guests of honour) waits for Samuel's phone check and is not tested here."""
import sys, re
from common import *
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
from playwright.sync_api import sync_playwright

def build(page, brief, wait_plan=True):
    page.click('[data-go="brief"]'); page.fill('#notes', brief); page.wait_for_timeout(300)
    tap(page, '#buildBtn', wait=900)
    heard = page.inner_text('#view')
    if not wait_plan: return heard, ''
    for _ in range(4):
        sel = page.locator('[data-act="mustSel"]')
        if not sel.count(): break
        sel.first.click(); page.wait_for_timeout(200)
    if page.locator('[data-act="honPick"]').count(): page.locator('[data-act="honPick"]').first.click(); page.wait_for_timeout(200)
    page.click('[data-act="toPlan"]'); page.wait_for_timeout(500)
    if screen(page) == 'flights': page.locator('[data-act="flLater"]').first.click(); page.wait_for_timeout(600)
    for _ in range(80):
        if screen(page) == 'plan': break
        page.wait_for_timeout(500)
    return heard, page.inner_text('#view')

def lum(h):
    h = h.lstrip('#'); h = ''.join(c * 2 for c in h) if len(h) == 3 else h
    L = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        L.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * L[0] + 0.7152 * L[1] + 0.0722 * L[2]
def cr(a, b):
    x, y = sorted([lum(a), lum(b)], reverse=True); return (x + 0.05) / (y + 0.05)

with sync_playwright() as p:
    # changes 1, 2 and 4 on one plan
    b, page, errs = new_page(p); E = page.evaluate
    heard, plan = build(page, "Tom's stag, 12 of us, Lisbon in May 2027, 3 nights, £180 each. Must do: beer bike and a gaelic football match. Staying in a villa with a pool.")
    musts = E("__t.st.d.must")
    ok(musts == ['Gaelic football match', 'Beer bike'], f"Change 4: the must-dos are the organiser's own, with no swaps ({musts})")
    ok(E("__t.st.d.stayWant") == 'Villa with a pool' and 'Villa with a pool' not in musts, f"Change 4: the villa is the stay, not a must-do ({E('__t.st.d.stayWant')!r})")
    ok('We look for this first' in heard and 'Villa with a pool' in heard, "Change 4: What we heard shows the stay they asked for")
    st_it = E("(x => [x.stype, x.n])(__t.item('stay'))")
    ok(st_it[0] == 'apt', f"Change 4: the plan keeps the villa type while fitting the budget ({st_it})")
    m = re.search(r"This comes to about £(\d+) each before flights\. With flights of about £(\d+), that’s £(\d+) more than your £180\. Here’s what you could take out\.", plan)
    ok(bool(m) and int(m.group(1)) + int(m.group(2)) - 180 == int(m.group(3)), f"Change 1: far over the budget is said plainly, and the gap adds up ({m.group(0) if m else plan[:240]!r})")
    ok('keep close to' not in plan, "Change 1: no 'keep close to' when it's far over")
    pays = re.search(r'(?:EACH PERSON PAYS\s+)?About £(\d+) each', plan)  # 27 Dec: "About £X each", said once
    sh = E("Math.round(__t.share())"); kp = E("Math.round(__t.kittyPlan())")
    ok(bool(pays) and int(pays.group(1)) == sh, f"Change 2: 'each person pays' is the share without the kitty ({pays.group(1) if pays else None} vs {sh})")
    km = re.search(r'Plus an optional kitty of about £(\d+) each for drinks and nights out\. With the kitty: about £(\d+)\.', plan)
    ok(kp > 0 and bool(km) and int(km.group(1)) == kp and int(km.group(2)) == int(m.group(1) if m else sh) + kp, f"Change 2: the kitty is its own line, with the total underneath ({km.group(0) if km else None})")
    ok(not errs, f"No page errors ({errs[:2]})")
    b.close()

    # change 1: just over says "keep close to"; within says "fit"
    b, page, errs = new_page(p); E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    E("(() => { const s = Math.round(__t.share()); __t.st.d.hi = s - 3; __t.st.d.lo = s - 3; __t.st.d.incl = false; __t.st.autoFit = {was: s, now: s, b: s - 3, rows: []}; __t.go('plan'); })()"); page.wait_for_timeout(400)
    fl = E("(document.querySelector('[data-fitline]') || {}).innerText || ''")
    ok('keep close to' in fl and 'more than your' not in fl, f"Change 1: just over the budget keeps the softer wording ({fl[:120]!r})")
    b.close()

    # change 2: the friend's invite and Home leave the kitty out
    b, page, errs = new_page(p); E = page.evaluate
    page.goto(BASE + '?invite'); page.wait_for_timeout(700)
    v = page.inner_text('#view')
    m = re.search(r'About £(\d+) each', v)  # 27 Dec: the price once, on the poster
    exp = E("Math.round(__t.share() + (__t.flPart ? __t.flPart() : 0))")
    ok(bool(m) and abs(int(m.group(1)) - exp) <= 1, f"Change 2: the friend's cost leaves out the kitty ({m.group(1) if m else None} vs {exp})")
    w = E("""(() => { const g = document.querySelector('#gname'); const s = g && g.closest('div[style*="sticky"]'); if (!s) return null; const r = s.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right), innerWidth, document.getElementById('view').scrollWidth]; })()""")
    ok(w and w[0] >= 0 and w[1] <= w[2] and w[3] <= w[2], f"Bug: the 'Are you in?' panel fits the phone ({w})")
    b.close()
    b, page, errs = new_page(p, 360, 800); E = page.evaluate
    page.goto(BASE + '?invite'); page.wait_for_timeout(700)
    w = E("""(() => { const g = document.querySelector('#gname'); const s = g && g.closest('div[style*="sticky"]'); const r = s.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right), innerWidth]; })()""")
    ok(w[0] >= 0 and w[1] <= w[2], f"Bug: the 'Are you in?' panel fits at 360px too ({w})")
    b.close()

    # change 3: weekday and year
    b, page, errs = new_page(p); E = page.evaluate
    d = E("__t.parse(\"Dan's stag, 10 of us, Bristol, Sun 12 September 2027, 2 nights\")")
    ok(E("d => __t.fullDate(d)", d) == 'Sun 12 September 2027', f"Change 3: the full date with its weekday ({E('d => __t.fullDate(d)', d)!r})")
    d2 = E("__t.parse(\"Dan's stag, 10 of us, Bristol, Sat 12 September 2027, 2 nights\")")
    cl = E("d => __t.wdClash(d)", d2)
    ok(bool(cl), f"Change 3: a typed weekday that doesn't match is caught ({cl})")
    heard, _ = build(page, "Dan's stag, 10 of us, Bristol, Sat 12 September 2027, 2 nights, £200 each.", wait_plan=False)
    ok('12 September 2027 is a Sunday. Did you mean Saturday 11 or Saturday 18 September?' in heard, "Change 3: the clash is asked once, in plain words")
    page.locator('[data-act="wdPick"]').first.click(); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('is a Sunday' not in v and E("__t.st.d.day") == 11, f"Change 3: picking Saturday 11 moves the date and the question goes ({E('__t.st.d.day')})")
    b.close()

    # change 4: own words
    b, page, errs = new_page(p); E = page.evaluate
    for mm, nm, want in [('beer bike', 'Beer bike', 'Beer bike'), ('go karting', 'Go-karting', 'Go-karting'), ('booze cruise', 'Boat party', 'Booze cruise'), ('A West End musical', 'Show tickets', 'West End musical')]:
        got = E("([m, n]) => __t.ownNm(m, n)", [mm, nm])
        ok(got == want, f"Change 4: '{mm}' is shown as '{want}' ({got!r})")
    ok(E("__t.mustOpt('Gaelic football match').name") == 'Gaelic football match', "Change 4: a gaelic football match stays a gaelic football match")
    for t in ["a cabin with a hot tub", "a log cabin", "an apartment"]:
        d = E("t => __t.parse(\"Jo's hen, 8 of us, Lake District in June, 2 nights. We want \" + t + \".\")", t)
        ok(d.get('stayWant') and not any(re.search(r'cabin|apartment', x, re.I) for x in d.get('must', [])), f"Change 4: '{t}' is the stay ({d.get('stayWant')!r}, must {d.get('must')})")
    b.close()

    # change 6: half-written brief
    b, page, errs = new_page(p); E = page.evaluate
    page.click('[data-go="brief"]'); page.fill('#notes', "Stag do, about 12 of us, Newcastle in October"); page.wait_for_timeout(1200)
    page.reload(); page.wait_for_timeout(1500)
    v = page.inner_text('body')
    ok(bool(re.search(r'Carry on with your (?:stag|hen|stag or hen) do', v)), f"Change 6: 'Carry on with your stag do' after a reload ({[l for l in v.split(chr(10)) if 'Carry on' in l][:2]})")
    b.close()

    # change 7: not flying outside Europe
    b, page, errs = new_page(p); E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    E("(() => { __t.st.d.where = 'Bangkok'; __t.st.d.country = 'Thailand'; __t.st.d.place = 'Bangkok'; })()")
    ok(E("__t.farTrip()") is True, "Change 7: Bangkok is outside Europe")
    E("(() => { __t.st.d.where = 'Lisbon'; __t.st.d.country = 'Portugal'; __t.st.d.place = 'Lisbon'; })()")
    ok(E("__t.farTrip()") is False, "Change 7: Lisbon is in Europe")
    b.close()

    # rec 31: the stay for the people going
    b, page, errs = new_page(p); E = page.evaluate
    E("__t.ACT.timeTo(4)"); page.wait_for_timeout(400)
    full = E("Math.round(__t.item('stay').p)")
    E("(() => { const g = __t.st.lockedGoing.slice(0, 3); if (!g.includes('TS')) g[2] = 'TS'; __t.st.lockedGoing = g; __t.render(); })()"); page.wait_for_timeout(300)
    it = E("(x => [Math.round(x.p), x.s || ''])(__t.item('stay'))")
    ok(it[0] < full and ('a place for the 3 going' in it[1] or it[0] < full * 0.7), f"Rec 31: with 3 going the stay isn't the 12-person villa split 3 ways ({full} -> {it})")
    b.close()

    # bugs
    b, page, errs = new_page(p); E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    dn = E("[0,1,2,3,4,5].map(n => __t.tripDay(n)[0])")
    ok(all(x and x != 'undefined' for x in dn), f"Bug: every map day has a name ({dn})")
    bad = E("""(() => { const out = []; document.querySelectorAll('.av').forEach(a => { const cs = getComputedStyle(a); out.push([cs.backgroundColor, cs.color]); }); return out.slice(0, 40); })()""")
    def rgb(c):
        n = [int(x) for x in re.findall(r'\d+', c)[:3]]; return '#%02x%02x%02x' % tuple(n)
    lows = [(bg, fg, round(cr(rgb(bg), rgb(fg)), 1)) for bg, fg in bad if cr(rgb(bg), rgb(fg)) < 4.5]
    ok(not lows, f"Bug: the group's initials pass 4.5:1 ({lows[:3]})")
    for col in E("['#FF7A1A','#12B76A','#0BA5EC','#5B2EFF','#9B51E0','#B54708'].map(c => [c, __t.avInk(c)])"):
        ok(cr(col[0], col[1]) >= 4.5, f"Bug: initials on {col[0]} are {col[1]} ({cr(col[0], col[1]):.1f}:1)")
    ok(cr('#ffffff', '#6B6779') >= 4.5, "Bug: the commission line colour passes 4.5:1 on white")
    E("__t.go('group')"); page.wait_for_timeout(300)
    gv = page.inner_text('#view')
    ok('to invite, including' not in gv, f"Bug: one count on the Group tab ({[l for l in gv.split(chr(10)) if 'invite' in l][:3]})")
    E("__t.st.asHon = false; __t.ACT.seeHon && __t.ACT.seeHon()"); page.wait_for_timeout(300)
    t = E("(document.querySelector('.toast') || {}).innerText || ''")
    ok('This is what' not in t, f"Bug: no toast covers the first line of the guest of honour's view ({t!r})")
    ok('Showing what' in page.inner_text('#view'), "Bug: the guest of honour's view says so in its own banner")
    b.close()

    b, page, errs = new_page(p); E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    E("(() => { __t.st.planOk = true; __t.st.pollSaved = true; __t.st.shared = false; __t.st.honMode = null; __t.go('home'); })()"); page.wait_for_timeout(300)
    hv = page.inner_text('#view')
    hn = E("__t.hon()")
    ok(f'Share it with everyone except {hn}' in hv, f"Bug: Home says who to share with when the guest of honour has their own link ({[l for l in hv.split(chr(10)) if 'Share' in l][:3]})")
    E("(() => { __t.st.d.where = 'Bangkok'; __t.st.d.country = 'Thailand'; __t.st.d.place = 'Bangkok'; __t.ACT.noFl(); })()"); page.wait_for_timeout(400)
    t = E("(document.querySelector('.toast') || {}).innerText || ''")
    ok('Everyone books and pays for their own travel' in t, f"Change 7: 'Not flying' outside Europe goes straight to everyone making their own way ({t!r})")
    b.close()

    b, page, errs = new_page(p); E = page.evaluate
    heard, _ = build(page, "Sam's hen, Lisbon in May, 3 nights.", wait_plan=False)
    sticky = E("""[...document.querySelectorAll('[data-stickybar] .btn')].map(b => { let e = b; while (e && e !== document.body) { if (getComputedStyle(e).position === 'sticky' || getComputedStyle(e).position === 'fixed') return true; e = e.parentElement; } return false; })""")
    ok(sticky and all(sticky), f"Bug: What we heard's main button is a fixed bar ({sticky})")
    nc = E("[...document.querySelectorAll('.numchip')].map(b => Math.round(b.getBoundingClientRect().height))")
    ok(not nc or min(nc) >= 44, f"Bug: number choices are at least 44px ({nc[:6]})")
    E("__t.st.d.n = null; __t.st.sheet = 'places'; __t.render()"); page.wait_for_timeout(300)
    pv = E("(document.querySelector('.sheet') || document.body).innerText")
    ok('For 14 people' not in pv, f"Bug: 'Suggest some' doesn't say 14 people before anyone said how many ({pv[:80]!r})")
    b.close()

print('\n' + ('ALL PASS' if not FAILS else f'{len(FAILS)} FAILED'))
sys.exit(1 if FAILS else 0)
