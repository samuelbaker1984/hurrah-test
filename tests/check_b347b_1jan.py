"""B347 (testing chat, Samuel, Fri 1 Jan): 1. a pasted invite link opens with a full stop, a bracket or other punctuation against it;
2. one rule for initials on every screen: the first letters of the first and last names (the email's only when there's no name)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m, flush=True)
    if not c: FAILS.append(m)
L = 'https://hurrahapp.com/join/?code=abcd1234'
with sync_playwright() as p:
    br, pg, errs = new_page(p); E = pg.evaluate; J = lambda t: E("t => __t.joinUrl(t)", t)
    for t in (L, L + '.', f'({L})', f'({L}).', f'[{L}]', f'“{L}”', f"'{L}'", L + ',', L + '!', L + '?', L + ';', L + ':', L + '…', f'*{L}*', f'<{L}>', f'Are you coming? {L}. Let me know!', f'Here ({L}), thanks', L + '&x=1.', 'hurrahapp.com/join/?code=abcd1234.', f'{L}.\nSee you'):
        ok(J(t) == L, f"1: opens {t!r} ({J(t)})")
    ok(J('https://hurrahapp.com/join/?code=ab_cd-12_') == 'https://hurrahapp.com/join/?code=ab_cd-12_', "1: a code's own _ and - stay")
    for t in ('https://example.com/join/?code=abcd1234.', 'https://hurrahapp.com.example.com/join/?code=abcd1234)', 'https://hurrahapp.com/join/?code=.', 'https://hurrahapp.com/join/?code=abc.', 'https://hurrahapp.com/privacy/.', 'https://hurrahapp.com/join/?code=ab"cd1234', 'https://hurrahapp.com/join/?code=abcd(1234)x'): ok(J(t) is None, f"1: still refused: {t}")
    # 2: the same person, on their own phone and on the organiser's
    av = lambda i: E("i => { const d = document.createElement('div'); d.innerHTML = __t.av(i); return d.textContent; }", i)
    NAMES = {'Sam Baker': 'SB', 'Bo': 'BO', 'Mary Jane Smith': 'MS', ' ana  de la Cruz ': 'AC', 'Zoë': 'ZO'}
    for n, want in NAMES.items():
        E("""n => { const s = __t.st; s.friendOf = null; s.guest = null; s.orgName = 'Kit Lane'; s.d = {...s.d, name: 'Priya', type: 'hen', more: 9}; s.members = [{id: 'm1', name: n, rsvp: 'yes', answers: {}}]; }""", n); org = av(E("__t.pSlot('m1')"))
        E("""n => { const s = __t.st; s.friendOf = 'm1'; s.myP = 'm1'; s.guest = {name: n}; }""", n); own = av(E("__t.pSlot('m1')")); k = av('SB')
        ok(own == org == want, f"2: {n!r} is {want} on the organiser's phone ({org}) and their own ({own})"); ok(k == 'KL', f"2: and the organiser is KL on theirs ({k})")
        E("n => { const s = __t.st; s.friendOf = null; s.myP = null; s.guest = null; s.orgName = n; }", n); ok(av('SB') == want, f"2: as the organiser, {want} too ({av('SB')})")
        E("n => { const s = __t.st; s.d = {...s.d, name: n.trim()}; }", n); ok(av('TS') == want, f"2: as the guest of honour, {want} too ({av('TS')})")
    E("() => { const s = __t.st; s.orgName = ''; }"); ok(av('SB') == 'SB', "2: no name: left for the app's email rule (the example is Sam Baker)")
    E("() => { const s = __t.st; s.friendOf = 'm1'; s.myP = 'm1'; s.guest = {name: 'Bo'}; s.orgName = '<b>x</b> y'; }"); ok(E("__t.av('SB')").count('<b>') == 0, "2: a name can't put code on the page")
    ok(not errs, f"no page errors ({errs[:2]})"); br.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
