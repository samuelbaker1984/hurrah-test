"""Samuel, 10 Dec: the app shows only real friends and their real answers, nothing made up. The app fills st.members from
the database; the prototype keeps its sample people for testing. Here st.members is set by hand to check both."""
import re
from common import new_page, sync_playwright, tap

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


SAMPLE = ['Raj', 'Dan', 'Jack', 'Lee', 'Matt', 'Alfie', 'Kai', 'Ben', 'Ollie', 'Finn', 'George', 'Harry']

with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(2)"); page.wait_for_timeout(400)   # dates offered and the invite shared
    ok(not page.evaluate("__t.realG()"), "The prototype: sample people, as before")
    page.evaluate("__t.go('group')"); page.wait_for_timeout(300)
    ok(any(n in page.inner_text('#view') for n in SAMPLE), "(the prototype still shows its sample people)")

    # the app before anyone answers: nobody made up
    page.evaluate("__t.st.members = []; __t.st.joined = 0; __t.st.ffAnswers = false; __t.render()"); page.wait_for_timeout(200)
    page.evaluate("__t.go('group')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok(not any(n in v for n in SAMPLE), f"Real guest list: no sample names on Group ({[n for n in SAMPLE if n in v]})")
    n = page.evaluate("__t.N()")
    # 10 Dec: the guest of honour is invited too, so the counts include him (everyone but you: N() - 1)
    hon = page.evaluate("__t.PN('TS')")
    WAIT = lambda w, t: f"Waiting on the other {w}" in t or f"Waiting on {hon} and {w - 1} more" in t or f"waiting on {w}" in t or f"waiting on {hon} and {w - 1} more" in t
    ok('not answered yet' in v and 'Still waiting on ' in v, f"Group counts everyone invited who hasn't answered (one count line, then 'Still waiting on N', 27 Dec)")
    page.evaluate("__t.go('invite')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('Who’s answered' not in v, "B256: Invite has no 'Who's answered' until the list is locked")
    page.locator('#view [data-sheet="orgNameAsk"]').first.click(); page.wait_for_timeout(250)  # 27 Dec: asked when you first share
    ok("first name" in page.inner_text('.sheet').lower() and page.locator('.sheet #orgName').count() == 1, "Invite asks the organiser's first name (for the friends' page) when you first share")
    page.evaluate("__t.st.sheet = null; __t.render()")

    # two friends answer
    page.evaluate("""(() => { const w = __t.pollList(); __t.st.members = [
        {id:'m1', name:'Chris Evans', rsvp:'yes', answers:{weeks:{[w[0]]:'yes', [w[1]]:'no', [w[2]]:'maybe'}}},
        {id:'m2', name:'Priya', rsvp:'no', answers:{weeks:{[w[0]]:'no', [w[1]]:'no', [w[2]]:'no'}}}]; __t.render(); })()""")
    page.wait_for_timeout(200)
    page.evaluate("__t.st.locked = true; __t.go('invite')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok((re.search(r"\b2 (?:of \d+ )?answered · ", v) and WAIT(n - 3, v)) and 'Chris Evans' in v and 'Priya' in v, "Invite after locking: the two real names and 2 answered")
    ok(page.evaluate("__t.R.invite().h.includes('>CE<')"), "Their initials, not slot codes")
    page.evaluate("__t.st.locked = false; __t.render()")
    page.evaluate("__t.go('group')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('Chris Evans' in v and 'Priya' in v and 'Out' in v and re.search(r'Still waiting on \d+', v), "Group: Chris in, Priya out, the rest counted")
    ok(not any(s in v for s in SAMPLE), "Still no sample names")
    page.evaluate("__t.go('results')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok(not any(s in v for s in SAMPLE), "Results: no sample names")

    # what friends see on the invite page
    page.evaluate("__t.st.orgName = 'Sam'")
    inv = page.evaluate("__t.invitePublic()")
    ok(inv['organiser'] == 'Sam' and inv['title'] and len(inv['weeks']) == 3 and inv['weeks'][0]['label'], f"Invite data: organiser, title, 3 weekends ({inv['title']}, {[w['label'] for w in inv['weeks']]})")
    each = page.evaluate("Math.round(__t.share() + __t.flPart())")
    ok(inv['cost']['each'] == each and inv['cost']['weekend'] + inv['cost']['flights'] in (each - 1, each, each + 1), f"The cost is the one figure the app shows ({inv['cost']})")
    ok(inv['cost']['deposit'] + inv['cost']['rest'] in (inv['cost']['weekend'] - 1, inv['cost']['weekend'], inv['cost']['weekend'] + 1), "Deposit + the rest = the weekend share")
    ok(inv['plan'] and all('items' in d for d in inv['plan']) and sum(len(d['items']) for d in inv['plan']) >= 3, f"The plan, day by day ({[len(d['items']) for d in inv['plan']]})")
    ok('payDet' not in str(inv) and 'chat' not in str(inv).lower(), "Nothing private in it")
    # a surprise stays a surprise
    k = page.evaluate("(() => { const ks = __t.dayItems(1).filter(([k]) => k !== 'stay'); return ks[0][0]; })()")
    page.evaluate(f"(() => {{ const it = __t.item('{k}'); __t.st.surp = {{...(__t.st.surp || {{}}), '{k}': {{n: it.n0 || it.n, note: ''}}}}; }})()")
    inv2 = page.evaluate("__t.invitePublic()")
    nm = page.evaluate(f"__t.item('{k}').n0 || __t.item('{k}').n")
    # 10 Dec: friends see the real plan; only the guest of honour's own page keeps surprises hidden
    ok(any(nm in x for d in inv2['plan'] for x in d['items']), f"Friends see the surprise item ({nm})")
    hon = page.evaluate("__t.invitePublic('hon')")
    ok(not any(nm in x for d in hon['plan'] for x in d['items']), "The guest of honour's page keeps it a surprise")
    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

print(f"\n{len(fails)} failed" if fails else "\nALL PASS")
