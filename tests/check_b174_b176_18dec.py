"""B174–B176 (Samuel, 16 Dec 22:22): after saving, "Do you have dates agreed?". Yes (or page 2's fixed date): no vote,
straight to Invite with the exact dates and the number going, then the two links. No: the vote as now. An optional
"Who's coming?" list of typed first names; Home says "Tom has joined. 6 of 8 in, waiting on Jack and Sam." or
"waiting on 2 more" without names."""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import *
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    E("(() => { __t.st.signed = true; __t.st.date = null; __t.st.poll = null; __t.st.pollSaved = false; __t.st.shared = false; __t.st.datesFixed = false; __t.st.datesAgreed = null; __t.st.d.day = null; __t.ACT.save(); })()"); page.wait_for_timeout(300)
    t = page.inner_text('#view')
    ok(E("__t.st.screen") == 'datesQ' and 'Do you have dates agreed?' in t, "B174: after saving, the question comes first")
    E("__t.ACT.datesNo()"); page.wait_for_timeout(200)
    ok(E("__t.st.screen") == 'poll', "B174: No goes to the vote, as now")
    E("__t.go('datesQ'); __t.ACT.datesYes()"); page.wait_for_timeout(200)
    ok(page.locator('#fixDate').count() == 1 and page.locator('#fixDep').count() == 1 and page.locator('#fixArrT').count() == 1 and page.locator('#fixDepT').count() == 1, "B254: Yes asks for the day and time they arrive and leave")
    E("(() => { const m = __t.st.d.month || 'June'; __t.st.d.month = m; })()")
    iso = E("(() => { const x = new Date(new Date().getFullYear() + 1, 5, 11); return x.toISOString().slice(0, 10); })()")
    page.fill('#fixDate', iso); E(f"document.getElementById('fixDep').value = (() => {{ const x = new Date('{iso}T12:00:00'); x.setDate(x.getDate() + 2); return x.toISOString().slice(0, 10); }})()"); page.fill('#fixArrT', '15:30'); page.fill('#fixDepT', '19:00'); E("__t.ACT.datesSet()"); page.wait_for_timeout(300)
    ok(E("__t.st.d.nights") == 2 and E("__t.st.times.arr") == '15:30' and E("__t.st.times.dep") == '19:00', f"B254: nights from the two days, and the arrival and leaving times kept ({E('__t.st.d.nights')}, {E('JSON.stringify(__t.st.times)')})")
    t = page.inner_text('#view')
    ok(E("__t.st.screen") == 'invite' and E("!!__t.st.date") and E("__t.st.datesFixed") is True, f"B175: straight to Invite with the dates set ({E('__t.st.screen')}, {E('__t.st.date')})")
    ok(re.search(r'Arriving \w{3} \d+ \w{3}, leaving \w{3} \d+ \w{3}', t) and 'in the group, including you' in t and 'no vote' in t, f"B175: Invite shows the exact dates and the number in the group ({t[:200]})")
    ok('everyone else' in t.lower() and 'own link' in t.lower(), "B175: the two links as now")
    ok(E("__t.st.poll.length") == 1, "B175: one weekend only, so friends just say if they're in")
    # page 2's fixed date answers yes already
    E("(() => { __t.st.date = null; __t.st.datesFixed = true; __t.st.d.day = 11; __t.st.d.month = 'June'; })()")
    ok(E("__t.datesNext()") == 'invite', "B174: page 2's fixed date skips the question")
    # B176
    E("(() => { __t.st.whoList = []; })()"); E("__t.st.locked = false; __t.tabTo('group')"); page.wait_for_timeout(200)  # night run 26 Dec (L3): "Who's coming?" is on the Group tab
    if page.locator('#view [data-act="whoOpen"]').count(): page.click('#view [data-act="whoOpen"]'); page.wait_for_timeout(200)  # 27 Dec: one row until tapped
    for n in ['Tom', 'jack', 'Sam']:
        page.fill('#whoName', n); E("__t.ACT.whoAdd()"); page.wait_for_timeout(100)
    ok(E("__t.st.whoList") == ['Tom', 'Jack', 'Sam'], f"B176: typed first names, capitalised ({E('__t.st.whoList')})")
    E("(() => { __t.st.shared = true; __t.st.locked = false; __t.st.d.n = 8; })()")
    line = E("__t.whoLine()")
    ok(re.match(r'(\w+ has joined\. )?\d+ of 7 in, waiting on Tom, Jack, Sam and \d+ more\.', line or ''), f"B176: Home says who's in and who it's waiting on ({line})")
    E("(() => { __t.st.ffAnswers = true; })()"); n1 = E("__t.whoJoined()")
    ok(n1['of'] == 7, f"B176: counts against the group, not counting the organiser ({n1})")
    E("(() => { __t.st.whoList = []; })()"); line2 = E("__t.whoLine()")
    ok('more' in line2 or 'waiting' not in line2, f"B176: without names, 'waiting on N more' ({line2})")
    src = open(os.path.join(os.path.dirname(HERE), 'index.html'), encoding='utf-8').read()
    ok('contacts' not in re.sub(r'/\*.*?\*/', '', src[src.index('const whoCard'):src.index('const whoJoined')], flags=re.S).lower(), "B176: typed names only, no contacts permission")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()

    # B196 (testing chat, 18 Dec): a new organiser's plan, then dates agreed. Until the guest list is locked, everyone on
    # Invite counts as going: the price each, the number going and paying are the same before and after Yes, on every tab
    # and the friend's page. Invite says "Nobody has answered yet". The lock screen uses the real answers.
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    brief = "Hen do for Kate in Lisbon, 10 of us, June, 3 nights, £600 each. A boat party and a cocktail class."
    E(f"(() => {{ const t = {brief!r}; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.ACT.buildPlan(); }})()")
    for _ in range(120):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    E("__t.render()"); page.wait_for_timeout(300)
    each0 = E("Math.round(__t.share() + __t.flPart())"); c0 = E("__t.C()")
    ok(c0['going'] == 10 and c0['pay'] == 9, f"B196: the plan is for 10 going, 9 paying ({c0})")
    E("(() => { __t.st.signed = true; __t.st.date = null; __t.st.poll = null; __t.st.pollSaved = false; __t.st.shared = false; __t.st.datesFixed = false; __t.st.datesAgreed = null; __t.st.d.day = null; __t.st.lockedGoing = null; __t.st.locked = false; __t.ACT.save(); })()"); page.wait_for_timeout(300)
    ok(E("__t.st.screen") == 'datesQ', "B196: after saving, 'Do you have dates agreed?'")
    E("__t.ACT.datesYes()"); page.wait_for_timeout(200)
    iso = E("(() => { const y = new Date().getFullYear() + 1; for (let d = 8; d < 15; d++) { const x = new Date(y, 5, d); if (x.getDay() === 5) return `${y}-06-${String(d).padStart(2, '0')}`; } })()")
    page.fill('#fixDate', iso); E(f"document.getElementById('fixDep').value = (() => {{ const x = new Date('{iso}T12:00:00'); x.setDate(x.getDate() + 3); return x.toISOString().slice(0, 10); }})()"); E("__t.ACT.datesSet()"); page.wait_for_timeout(300)
    ok(E("__t.st.screen") == 'invite' and E("!!__t.st.date"), f"B196: Yes goes to Invite with the dates set ({E('__t.st.screen')})")
    c1 = E("__t.C()"); each1 = E("Math.round(__t.share() + __t.flPart())")
    ok(c1['going'] == c0['going'] and c1['pay'] == c0['pay'], f"B196: still {c0['going']} going and {c0['pay']} paying after Yes ({c1})")
    ok(each1 == each0, f"B196: the price each is the same before and after Yes (£{each0} → £{each1})")
    t = page.inner_text('#view')
    ok('10 in the group, including you' in t and '10 going' not in t, "rec 4 (25 Dec): Invite says 10 in the group, not 10 going (going = said yes)")
    ok('Who’s answered' not in t and 'of them are going' not in t, "B256: Invite has no 'Who's answered' until the list is locked")
    money = f"£{each0:,}"
    for tab, nm in [('home', 'Home'), ('itin', 'Plan'), ('group', 'Group'), ('money', 'Money')]:
        E(f"__t.tabTo('{tab}')"); page.wait_for_timeout(250)
        t = page.inner_text('#view')
        bad = [x for x in ['1 paying', 'Just you pay', '£2,0'] if x in t]  # rec 4 (25 Dec): '2 going' is right now (going = said yes); the price stays the plan's
        ok(not bad, f"B196: {nm} doesn't count only the 2 who've said yes ({bad})")
        if tab in ('itin', 'money'):
            ok(money in t, f"B196: {nm} shows about {money} each ({re.findall(r'£[0-9,]+', t)[:6]})")
        if tab in ('itin', 'group'):
            tt = t.replace('\n', ' '); ok('10 going' not in tt and (tab != 'group' or '2 going' in tt or '10 people' in tt), f"rec 4: {nm} doesn't say 10 going; Group says 2 going (said yes), or 10 people before the invite is out (B325.13)")
    pub = E("__t.invitePublic('friend')")
    ok(pub['going'] == 10 and pub['cost']['each'] == each0, f"B196: the friend's page has the same figures ({pub['going']} going, £{pub['cost']['each']} each)")
    # someone who can't make it comes off; people who haven't answered stay on
    c2 = E("(() => { const d = __t.st.date; __t.st.shared = true; __t.st.members = [{name: 'Raj', answers: {weeks: {[d]: 'no'}}}, {name: 'Dan', answers: {weeks: {[d]: 'yes'}}}]; const c = __t.C(); delete __t.st.members; return c; })()")
    ok(c2['going'] == 9 and c2['pay'] == 8, f"B196: a 'can't make it' comes off, people who haven't answered stay on ({c2})")
    # the lock screen counts the real answers, and says so when most haven't answered
    E("(() => { __t.st.joined = 0; __t.st.shared = true; })()"); E("__t.go('lock')"); page.wait_for_timeout(300)
    t = page.inner_text('#view')
    real = E("__t.goingIds().length")
    ok(real == 10 and int(re.sub(r'\D', '', E("__t.lockEach()"))) > each0 and page.locator('#lockNow').count() == 1 and 'Most of the group hasn’t answered yet' in t, f"rec 4: Lock shows the plan's price and what locking now comes to, and explains it ({real} planned, £{E('__t.lockEach()')} now)")
    E("__t.back()"); page.wait_for_timeout(200)
    ok(E("__t.C().going") == 10 - E("__t.asked().filter(i => __t.ansOf(__t.st.date, i) === 'no').length"), "B196: back from the lock screen, the plan's figures again")
    # the vote route is unchanged: once a weekend is confirmed, the yeses count
    E("(() => { __t.st.datesAgreed = false; __t.st.datesFixed = false; })()")
    yes = E("__t.asked().filter(i => i === 'TS' || __t.ansOf(__t.st.date, i) === 'yes').length + 1")
    ok(E("__t.yesIds().length") == yes and yes < 10, f"B196: the vote route counts the yeses as going once a weekend is confirmed ({yes})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
