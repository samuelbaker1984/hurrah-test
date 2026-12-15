"""B93-B96 (v131 chat test, 15 Dec): the word reader's fixes, one phrase at a time.
Run from the repo root with the local server on port 8765: python3 tests/check_b93_b96.py"""
import sys
from common import new_page, sync_playwright

TYPED = [
    # (brief, field, check, what it should be)
    ("Jess's hen, San Antonio in Ibiza, June. Sunset Strip for Café del Mar.", 'month', lambda v: v == 'June', 'June, not March (Café del Mar)'),
    ("Jess's hen, San Antonio in Ibiza, June. Sunset Strip for Café del Mar.", 'where', lambda v: v == 'San Antonio', 'San Antonio, kept as written'),
    ("Jess's hen, San Antonio in Ibiza, June. Sunset Strip for Café del Mar.", 'must', lambda v: 'Sunset bars' in v and not any('strip' in x.lower() for x in v), 'Sunset bars, never a strip club'),
    ("Hen do in Ibiza. Sunset bars and Café Mambo please.", 'must', lambda v: v.count('Sunset bars') == 1, 'one Sunset bars'),
    ("Sam's stag, somewhere hot in June. Pool party and a boat.", 'where', lambda v: v is None, 'no place (Pool party is not Poole)'),
    ("Connor's stag in Riga. AK47 shooting and a sauna.", 'must', lambda v: 'Sauna' in v and 'Spa' not in v, 'Sauna, not Spa'),
    ("Zoe's hen in Albufeira. Boat trip to the caves and a beach club.", 'must', lambda v: 'Boat trip to the caves' in v and 'Boat trip' not in v, 'Boat trip to the caves'),
    ("Josh's stag in Newcastle. Paintball and a curry on the Friday.", 'must', lambda v: 'Curry' in v, 'Curry'),
    ("Rich's stag in Bournemouth. Jet skiing on Saturday and a pub crawl.", 'must', lambda v: 'Jet skiing' in v, 'Jet skiing'),
    ("Will's stag plan:\nPrague, June, 3 nights\nThings to do:\n- beer spa\n- go karting\n- steak night\n- strip club (optional, we'll see)", 'must',
     lambda v: {'Beer spa', 'Steak night', 'Go-karting', 'Strip club'} <= set(v) and 'Spa' not in v and not any('(' in x or x.startswith('-') for x in v), 'Beer spa, Steak night, Go-karting, Strip club'),
    ("Amy's hen in Liverpool. Cocktail bar crawl and karaoke.", 'must', lambda v: 'Cocktail bar crawl' in v and 'Pub crawl' not in v and 'Cocktails' not in v, 'Cocktail bar crawl'),
    ("Joint sten do for me and Chloe! Lisbon in September.", 'type', lambda v: v == 'sten', 'sten'),
    ("Joint sten do for me and Chloe! Lisbon in September.", 'name', lambda v: v and 'Chloe' in v, 'keeps Chloe'),
    ("Tom's stag, Amsterdam. So far: me, Dan, Lee, Raj, Kai, Ben, Ollie and Finn, plus Tom. 9 of us.", 'n', lambda v: v == 9, '9 (a stated number wins)'),
    ("Tom's stag, Amsterdam. So far: me, Dan, Lee, Raj, Kai, Ben, Ollie and Finn, plus Tom. 9 of us.", 'must', lambda v: 'Tom' not in v, 'Tom is not a must-do'),
    ("Jack's stag. Dublin, February, 3 nights. £350 each including flights from Leeds Bradford.", 'where', lambda v: v == 'Dublin', 'Dublin, never Bradford'),
    ("Laura's hen. Thinking Prague, August. Budapest it is.", 'where', lambda v: v == 'Budapest', 'Budapest (decided)'),
    ("Tom's stag in Krakow. Everyone needs their passport obviously.", 'bring', lambda v: 'Passport' in v, 'Passport'),
    ("Becky's hen in Marbella. Everyone in white on the Saturday so bring something white.", 'bring', lambda v: 'Something white' in v, 'Something white'),
    ("Josh's stag in Newcastle. Yes fancy dress Saturday night, sort your costumes.", 'bring', lambda v: 'Fancy dress costumes' in v, 'Fancy dress costumes'),
    ("Josh's stag in Newcastle. Yes fancy dress Saturday night, sort your costumes.", 'must', lambda v: 'Fancy dress night' in v, 'Fancy dress night'),
    ("Hen do in Magaluf, in August, 3 nights. We want a proper party weekend: a cocktail bar crawl and fancy dress night, plus a good dinner and a night out.", 'must',
     lambda v: 'Cocktail bar crawl' in v and 'Fancy dress night' in v and 'Cocktails' not in v, "Samuel's Magaluf brief: Cocktail bar crawl and Fancy dress night"),
    ("Hen do in Magaluf, in August, 3 nights. We want a proper party weekend: a cocktail bar crawl and fancy dress night, plus a good dinner and a night out.", 'bring',
     lambda v: 'Fancy dress costumes' in v, "Samuel's Magaluf brief: fancy dress on Must bring"),
    ("Hen do in Sant Antoni de Portmany in June, 3 nights. Sunset strip and a boat party.", 'must',
     lambda v: 'Sunset bars' in v and not any('strip' in x.lower() for x in v), 'Sant Antoni: Sunset bars, never a strip club'),
    ("Dave's stag in Benidorm. No fancy dress please.", 'must', lambda v: 'Fancy dress night' not in v, 'no fancy dress when they say no'),
]
CHAT = """01/12/2026, 19:00 - Dave: Big Dave's stag lads. Benidorm it is, July, 3 nights
01/12/2026, 19:01 - Dave: £300 each plus flights
01/12/2026, 19:02 - Gav: Haha class
01/12/2026, 19:03 - Gav: Can't, got parents evening
01/12/2026, 19:04 - Raj: Kids have chickenpox
01/12/2026, 19:05 - Raj: We need a better team name
01/12/2026, 19:06 - Gav: Secret Santa limit £20 yeah?
01/12/2026, 19:07 - Raj: £20 is fine
01/12/2026, 19:08 - Ollie: Sadly Lou can't make it
01/12/2026, 19:09 - Raj: Go karting and a bar crawl"""
STEN = """01/12/2026, 19:00 - Ben: Joint sten do for me and Chloe! Lisbon in September
01/12/2026, 19:01 - Ben: Surf lesson please
02/12/2026, 19:00 - Ste: Can't make it lads, sorting my stag"""
MYSTAG = """01/12/2026, 19:00 - Ste: Sorting my stag. Leeds, 2 nights in April, £250 each
01/12/2026, 19:01 - Ste: Clay pigeon shooting and a brewery tour"""

fails = 0
with sync_playwright() as p:
    b, page, errs = new_page(p)
    for text, f, ok, want in TYPED:
        d = page.evaluate("t => __t.parse(t)", text)
        good = ok(d.get(f)); fails += not good
        print(('ok  ' if good else 'FAIL'), f'{f:6}', want, '' if good else f'-> {d.get(f)!r}')
    rd = "t => { const r = __t.readChat(t); return __t.chatFix(__t.parse(r.text), r.msgs); }"
    d = page.evaluate(rd, CHAT)
    for f, good, want in [('hi', d['hi'] == 300, '£300 each, never the Secret Santa £20'),
                          ('must', set(d['must']) == {'Go-karting', 'Bar crawl'}, 'only real activities'),
                          ('where', d['where'] == 'Benidorm', 'Benidorm')]:
        fails += not good; print(('ok  ' if good else 'FAIL'), f'{f:6}', 'chat:', want, '' if good else f"-> {d.get(f)!r}")
    d = page.evaluate(rd, STEN)
    good = d['type'] == 'sten' and d['name'] == 'Ben and Chloe'; fails += not good
    print(('ok  ' if good else 'FAIL'), 'name  ', 'chat: sten for Ben and Chloe', '' if good else f"-> {d['type']} {d['name']!r}")
    d = page.evaluate(rd, MYSTAG)
    good = d['name'] == 'Ste'; fails += not good
    print(('ok  ' if good else 'FAIL'), 'name  ', 'chat: "my stag" names the sender', '' if good else f"-> {d['name']!r}")
    dsc = page.evaluate("() => { __t.st.d.where = 'Sant Antoni de Portmany'; return [__t.mustDef('Sunset bars').label, __t.mustDef('Sunset bars').opts[0].desc]; }")
    good = dsc == ['Sunset bars', 'Watch the sunset at the Sant Antoni bars']; fails += not good
    print(('ok  ' if good else 'FAIL'), 'page 2 ', 'Sunset bars · Watch the sunset at the Sant Antoni bars', '' if good else f'-> {dsc}')
    if errs: print('FAIL page errors', errs); fails += 1
print('PASS' if not fails else f'FAIL {fails}')
sys.exit(1 if fails else 0)
