"""B310 (Samuel, 29 Dec; agreed 25 Dec as change 5): a joint do has two guests of honour, each with their own invite link and answers,
"Are you Ellie or Marcus?", a kitty switch each, their own initials, and their cost when they pay. Sections: python3 tests/check_b310_29dec.py [names]"""
import sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
from flow import *
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
want = lambda k: len(sys.argv) < 2 or k in sys.argv[1:]
STEN = "Joint stag and hen for Jonny and Chloe in Leeds, 10 of us, May 2027, 2 nights, £450 each. Go-karting."
SHOTS = os.environ.get('SHOTS')
def shot(g, n):
    if SHOTS: g.page.screenshot(path=f'{SHOTS}/{n}.png', full_page=True)
with sync_playwright() as p:
    if want('read'):
        b, page, errs = new_page(p); P = lambda t: page.evaluate("t => { const o = __t.parse(t); return [o.type, o.name, o.n, o.must]; }", t)
        for t, ty, nm in [("Joint stag and hen for Jonny and Chloe. 14 of us, Ibiza, June, 4 nights, £500 each including flights.", 'sten', 'Jonny and Chloe'), ("Joint stag and hen do for Sam and Alex in Leeds, 10 of us", 'sten', 'Sam and Alex'),
                ("Stag and hen for Ben and Emma, 12 of us, Bath, May", 'sten', 'Ben and Emma'), ("Hen and stag do for Ben & Emma, 12 of us, Bath", 'sten', 'Ben and Emma'), ("Sten do for Mark and Lucy in York", 'sten', 'Mark and Lucy'),
                ("Joint stag and hen in Newcastle for Tom and Priya", 'sten', 'Tom and Priya'), ("Ben and Emma's joint stag and hen, Bath, 9 of us", 'sten', 'Ben and Emma'), ("Tom and Priya are having a joint do in Bath, 9 of us", 'sten', 'Tom and Priya'),
                ("Hen do for Jess and stag do for Rob together in Bath, 16 of us", 'sten', 'Jess and Rob'), ("Amy and Beth's hen in York, 9 of us", 'hen', 'Amy and Beth'), ("Stag for the twins Jack and Harry in York", 'stag', 'Jack and Harry'),
                ("Hen do for Emma, sister of Ben and Kate, in Bath", 'hen', 'Emma'), ("Stag for Dan in Bath, the hotel says no stag and hen groups", 'stag', 'Dan'), ("Hen for Amy in York. Do they allow stag and hen parties?", 'hen', 'Amy'), ("Stag for Dan and Rob is best man, Leeds", 'stag', 'Dan'), ("Stag do for Dan and 10 mates in Leeds", 'stag', 'Dan')]:
            o = P(t); ok(o[0] == ty and o[1] == nm and not any(x in (nm or '').split(' and ') for x in o[3]), f"read: {t[:60]!r} ({o})")
        # the AI names one, or calls it a hen: the brief's own words win
        for D in ("{type:'hen', names:['Jonny'], people:14}", "{type:'sten', names:['Jonny','Chloe'], people:14}"):
            o = page.evaluate(f"(() => {{ __t.st.notes = 'Joint stag and hen for Jonny and Chloe. 14 of us, Ibiza'; __t.st.d = __t.parse(__t.st.notes); __t.aiApply({{details: {D}, musts: []}}); return [__t.st.d.type, __t.st.d.name, __t.N(), __t.honN()]; }})()"); ok(o == ['sten', 'Jonny and Chloe', 14, 2], f"read: with the AI's {D} ({o})")
        b.close()

    if want('plan'):
        g = G(p, STEN, lock=False); E = g.E
        t = g.tab('home'); shot(g, 'home'); ok('jonny and chloe’s last stand' in E("document.getElementById('app') ? document.body.innerText.toLowerCase() : document.body.innerText.toLowerCase()"), "plan: the poster says Jonny and Chloe's last stand")
        ok(E("[__t.N(), __t.C().going, __t.C().pay]") == [10, 10, 8], f"plan: 10 of us, 8 paying, both free ({E('[__t.N(), __t.C().going, __t.C().pay]')})")
        t = g.tab('group'); shot(g, 'group'); ok(t.count('honour') >= 2 and 'Jonny' in t and 'Chloe' in t, "plan: Group lists both as guests of honour")
        ini = E("[...document.querySelectorAll('#view .av')].map(x => x.textContent.trim())"); ok('JO' in ini and 'CH' in ini and 'TS' not in ini and 'T2' not in ini, f"plan: their own initials ({ini[:5]})")
        # no surprises: one link that asks which of them it is
        E("(() => { __t.st.honMode = 'none'; __t.st.honSees = 'plan'; })()"); t = g.go('invite'); shot(g, 'invite1'); ok('It asks if it’s Jonny or Chloe' in t, "plan: one link asks if it's Jonny or Chloe")
        # surprises: a link each
        E("(() => { __t.st.honMode = 'some'; __t.st.honSees = 'plan'; const x = __t.allItems().find(([k, it]) => it && k !== 'stay'); __t.st.surp = {[x[0]]: {n: x[1].n0 || x[1].n}}; __t.render(); })()"); t = g.V(); shot(g, 'invite2'); ok('Send 3 links' in t and g.page.locator('#view [data-act="shareHon"]').count() == 2, f"plan: a link each to send ({[l for l in t.split(chr(10)) if 'link' in l.lower()][:8]})")
        m1, m2 = E("[__t.honMsg('TS'), __t.honMsg('T2')]"); u = lambda m: re.search(r'hurrahapp\.com/\S+', m).group(0); ok(m1.startswith('Jonny, ') and m2.startswith('Chloe, ') and u(m1) != u(m2), f"plan: each message is to one of them, with their own link ({m1[:80]!r} / {m2[:80]!r})")
        E("(() => { window.__sent = []; navigator.share = async o => { window.__sent.push(o.text); }; })()"); tap(g.page, '#view [data-act="shareHon"][data-arg="T2"]', wait=300); s0 = E("window.__sent"); t = g.V()
        ok(len(s0) == 1 and s0[0].startswith('Chloe, ') and g.page.locator('#view [data-lkrow]').nth(2).inner_text().endswith('Sent') and g.page.locator('#view [data-lkrow]').nth(1).inner_text().endswith('Share'), f"plan: sending Chloe's link sends only hers ({[x[:40] for x in s0]})")
        ok(not g.errs, f"plan: no page errors ({g.errs[:2]})"); g.close()

    if want('answers'):
        # the app's real group: with a second link each answers for themselves; without one they share the first, as before
        g = G(p, STEN, lock=False); E = g.E
        r = E("""(() => { const s = __t.st; s.date = null; s.locked = false; s.datesFixed = false; s.datesAgreed = false; s.poll = __t.WK().slice(0, 2); s.pollSaved = true; s.shared = true; const [a, b] = __t.pollList();
          s.members = [{id:'m1', name:'Raj', rsvp:'yes', answers:{weeks:{[a]:'yes',[b]:'yes'}}}]; s.honMember = {id:'h1', name:'Jonny', rsvp:'yes', answers:{weeks:{[a]:'yes',[b]:'yes'}}}; s.honMember2 = {id:'h2', name:'Chloe', rsvp:'yes', answers:{weeks:{[a]:'no',[b]:'yes'}}};
          s.honCode = 'aaaaaa111111'; const one = __t.ansOf(a, 'T2'); s.honCode2 = 'bbbbbb222222'; return {one, two: __t.ansOf(a, 'T2'), ts: __t.ansOf(a, 'TS'), u: ['TS','T2'].map(i => __t.honUrl(i)), can: [a, b].map(w => __t.canFor(w)), a}; })()""")
        ok(r['one'] == 'yes', f"answers: with one link they answer together ({r['one']})"); ok(r['two'] == 'no' and r['ts'] == 'yes', f"answers: with a link each, Chloe's answer is her own ({r['two']}, {r['ts']})")
        ok(r['u'] == ['https://hurrahapp.com/join/?code=aaaaaa111111', 'https://hurrahapp.com/join/?code=bbbbbb222222'], f"answers: each link has its own code and nothing else ({r['u']})")
        ok('T2' not in r['can'][0] and 'TS' in r['can'][0] and 'T2' in r['can'][1], f"answers: Chloe isn't counted for the weekend she can't make ({r['can']})")
        t = g.go('results'); shot(g, 'results'); ok('Chloe can’t' in t and 'Jonny and Chloe can’t' not in t and 'Jonny can’t' not in t, f"answers: the weekend says it's Chloe who can't ({[l for l in t.split(chr(10)) if 'can’t' in l][:3]})")
        n = E("a => __t.canFor(a).length", r['a']); line = E("a => __t.whoGoing(__t.canFor(a).length, __t.canFor(a))", r['a']); ok('Jonny' in line and 'Chloe' not in line and n == 3, f"answers: who can make it names only Jonny ({n}: {line})")
        E("(() => { __t.st.honMember2 = null; __t.render(); })()"); w = E("__t.waitWho()"); ok('Chloe' in w and 'Jonny' not in w, f"answers: waiting on Chloe by name ({w})")
        E("(() => { __t.st.honMode = 'none'; })()"); v = E("(() => { const v = __t.invitePublic(); return [v.oneLink, v.honCode, v.honCode2, v.hons, __t.invitePublic('hon').honCode2]; })()"); ok(v == [True, 'aaaaaa111111', 'bbbbbb222222', ['Jonny', 'Chloe'], None], f"answers: the group's page gets both codes, their own pages neither ({v})")
        E("(() => { __t.st.honCode2 = null; __t.st.honMode = 'some'; __t.st.honSees = 'plan'; })()"); t = g.go('invite'); ok('Jonny and Chloe' in t and g.page.locator('#view [data-lkrow]').count() == 2, "answers: until the second link exists, one link for both")
        ok(not g.errs, f"answers: no page errors ({g.errs[:2]})"); g.close()

    if want('join'):
        for i, nm in (('TS', 'Jonny'), ('T2', 'Chloe')):
            g = G(p, STEN, lock=False); E = g.E
            E("(() => { const s = __t.st; s.honMode = 'none'; s.honSees = 'plan'; s.honPays = true; s.guest = null; s.gStep = 0; s.gIsHon = null; s.viewAs = 'friend'; __t.go('guest'); })()"); t = g.V(); shot(g, 'join' + i)
            ok('Are you Jonny or Chloe?' in t and 'I’m Jonny' in t and 'I’m Chloe' in t and 'Neither' in t, "join: 'Are you Jonny or Chloe?' with a button each")
            tap(g.page, f'#view [data-act="gIsHon"][data-arg="{i}"]', wait=400); t = g.V(); shot(g, 'hon' + i); body = E("document.body.innerText")
            ok(f'This is {nm}’s own page' in body, f"join: 'This is {nm}'s own page'"); ok('YOUR COST' in t.upper() and re.search(r'About £\d+', t), f"join: {nm} pays, so sees what it costs")
            ok(not g.errs, f"join: no page errors ({g.errs[:2]})"); g.close()

    if want('money'):
        g = G(p, STEN); E = g.E
        ok('TS' not in g.ids() and 'T2' not in g.ids() and len(g.ids()) == E("__t.C().going") - 2, f"money: both go free ({g.ids()})")
        s = g.sheet('kittyset'); shot(g, 'kitty'); ok('Jonny in the kitty' in s and 'Chloe in the kitty' in s and 'Jonny and Chloe in the kitty' not in s, "money: a kitty switch each")
        k0 = E("__t.kitPick()"); g.tapS('[data-act="kHon"][data-arg="T2"]'); k1 = E("__t.kitPick()"); ok(('T2' in k0) != ('T2' in k1) and ('TS' in k0) == ('TS' in k1), f"money: Chloe's switch changes only hers ({k0} / {k1})")
        g.tapS('[data-act="kittySave"]', 400); g.x(); ok(sorted(E("__t.kMem()")) == sorted(k1), f"money: the kitty is who was picked ({E('__t.kMem()')})")
        g.trip(); bad = []
        for sc in ('home', 'itin', 'group', 'money', 'photos'):
            g.tab(sc); bad += E("[...document.querySelectorAll('#view .av')].map(x => x.textContent.trim()).filter(x => x === 'TS' || x === 'T2')"); txt = g.V(); bad += re.findall(r'\bT2\b|\bTS\b', txt); shot(g, 'trip-' + sc)
        ok(not bad, f"money: no made-up initials on the trip ({bad[:4]})"); ok(not g.errs, f"money: no page errors ({g.errs[:2]})"); g.close()
        g = G(p, STEN, lock=False); E = g.E; E("(() => { __t.st.honPays = true; __t.go('lock'); })()"); g.page.wait_for_timeout(300); g.x(); tap(g.page, '#view [data-act="lock"]', wait=500); tap(g.page, '#view [data-act="premNo"]', wait=400)
        P = g.ids(); S = g.share(); T = E("__t.total() * __t.C().going"); ok('TS' in P and 'T2' in P and len(P) == E("__t.C().going"), f"money: paying their own, each has a row ({len(P)} paying)")
        ok(abs(S * len(P) - T) < 0.1 * len(P), f"money: {len(P)} shares of £{S} make £{T}")
        g.sheet('payDet'); g.page.fill('#pdName', 'S Baker'); g.page.fill('#pdSort', '112233'); g.page.fill('#pdAcct', '12345678'); g.tapS('[data-act="pdSave"]'); g.x(); g.send('askdep'); g.dep('T2'); ok(E("[__t.st.dep.TS, __t.st.dep.T2]")[1] == 'paid' and E("__t.st.dep.TS") != 'paid', "money: Chloe's deposit is hers, Jonny's is still to pay"); s = g.sheet('person', 'T2'); ok('Chloe' in s and 'Paid' in s, "money: Chloe's own row"); g.close()

    if want('one'):
        g = G(p, "Hen do for Nadia in Leeds, 8 of us, May 2027, 2 nights, £450 each. Go-karting.", lock=False); E = g.E
        E("(() => { __t.st.honMode = 'some'; __t.st.honSees = 'plan'; })()"); t = g.go('invite'); ok('Send 2 links' in t and 'Nadia' in t and g.page.locator('#view [data-lkrow]').count() == 2, "one: a hen's own link, as before")
        E("(() => { const s = __t.st; s.honMode = 'none'; s.guest = null; s.gStep = 0; s.gIsHon = null; s.viewAs = 'friend'; __t.go('guest'); })()"); t = g.V(); ok('Are you Nadia?' in t and 'Yes, I’m Nadia' in t and 'Neither' not in t, "one: 'Are you Nadia?', as before")
        g.org() if E("!!window.__own") else None; ok('last fling' in E("document.body.innerText.toLowerCase()"), "one: Nadia's last fling"); ok(not g.errs, f"one: no page errors ({g.errs[:2]})"); g.close()

    if want('island'):
        b, page, errs = new_page(p); r = page.evaluate("[__t.whereNm(__t.parse('Joint stag and hen for Jonny and Chloe. 14 of us, San Antonio in Ibiza, June, 4 nights')), __t.whereNm({where: 'San Antonio', country: 'Spain'})]"); ok(r == ['San Antonio, Ibiza', 'San Antonio, Ibiza'], f"island: San Antonio, Ibiza ({r})"); b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
