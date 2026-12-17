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
    ok(page.locator('#fixDate').count() == 1, "B174: Yes asks for the day they arrive and the nights")
    E("(() => { const m = __t.st.d.month || 'June'; __t.st.d.month = m; })()")
    iso = E("(() => { const x = new Date(new Date().getFullYear() + 1, 5, 11); return x.toISOString().slice(0, 10); })()")
    page.fill('#fixDate', iso); E("__t.ACT.fixN('2')"); page.fill('#fixDate', iso); E("__t.ACT.datesSet()"); page.wait_for_timeout(300)
    t = page.inner_text('#view')
    ok(E("__t.st.screen") == 'invite' and E("!!__t.st.date") and E("__t.st.datesFixed") is True, f"B175: straight to Invite with the dates set ({E('__t.st.screen')}, {E('__t.st.date')})")
    ok(re.search(r'Arriving \w{3} \d+ \w{3}, leaving \w{3} \d+ \w{3}', t) and 'going, including you' in t and 'no vote' in t, f"B175: Invite shows the exact dates and the number going ({t[:200]})")
    ok('The group’s link' in t and 'own link' in t, "B175: the two links as now")
    ok(E("__t.st.poll.length") == 1, "B175: one weekend only, so friends just say if they're in")
    # page 2's fixed date answers yes already
    E("(() => { __t.st.date = null; __t.st.datesFixed = true; __t.st.d.day = 11; __t.st.d.month = 'June'; })()")
    ok(E("__t.datesNext()") == 'invite', "B174: page 2's fixed date skips the question")
    # B176
    E("(() => { __t.st.whoList = []; })()"); E("__t.go('invite')"); page.wait_for_timeout(200)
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
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
