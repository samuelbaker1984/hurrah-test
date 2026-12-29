"""B321 part B (Samuel, 29 Dec, from the affiliate check of 15 plans): a product counts only when it is the activity; must-dos the plan builder placed get a
partner's product; a matched place's name never outranks the activity. Made-up places and products (Testville)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import new_page, sync_playwright
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
CORS = {"Access-Control-Allow-Origin": "*"}
# what's asked for, the partner's title, its description, should it count
CASES = [
 ('Escape room', 'Testville Escape Room: The Vault', '', True), ('Escape room', 'Testville City Escape: Outdoor Smartphone Game', '', False), ('Escape room', 'Escape to the Hills: Day Trip from Testville', '', False),
 ('Clay pigeon shooting', 'Clay Pigeon Shooting near Testville', '', True), ('Clay pigeon shooting', 'Indoor Shooting Range with Glock', '', False), ('Shooting range', 'Clay Pigeon Shooting near Testville', '', False), ('Shooting range', 'Testville Shooting Range Package', '', True), ('Shooting range', 'Photo Shooting Session in the Old Town', '', False),
 ('Bubble football', 'Testville Football Stadium Tour', '', False), ('Bubble football', 'Bubble Football in Testville', '', True),
 ('Stand-up paddleboarding', 'Stand Up Comedy Night Testville', '', False), ('Stand-up paddleboarding', 'Testville SUP Tour', '', True),
 ('Spa day', 'Testville Food Tour', '', False), ('Spa day', 'Day Spa Entry in Testville', '', True), ('Spa day', 'Spanish Cooking Class', '', False),
 ('Gin tasting', 'Testville Gin School', '', True), ('Gin tasting', 'Original Testville Walking Tour', '', False), ('Gin tasting', 'Wine Tasting in Testville', '', False),
 ('Axe throwing', 'Axe Throwing Testville', '', True), ('Axe throwing', 'Relaxed Evening Cruise', '', False), ('Cocktail class', 'Cocktail Making Masterclass', '', True), ('Cocktail class', 'Sunset Cruise with Welcome Cocktail', '', False),
 ('Golf', 'Golf Cart Tour of Testville', '', False), ('Golf', 'Round of Golf at Testville Links', '', True), ('Bowling', 'Testville Bowling', '', True), ('Bowling', 'Make Your Own Wooden Bowl', '', False),
 ('Ghost tour', 'Haunted Testville by Night', '', True), ('Ghost tour', 'Testville Food Tour', '', False), ('Horse riding', 'Horse Riding on Testville Beach', '', True), ('Zip line', 'Testville Zipline Adventure', '', True), ('Zip line', 'Testville Bike Tour', '', False),
 ('Paella class', 'Traditional Paella Workshop', '', True), ('Paella class', 'Traditional Pasta Class', '', False), ('Food tour', 'Testville Tapas Crawl', '', True),
 ('Ferret racing', 'Testville Horse Racing Day', '', False), ('Falconry experience', 'Falconry Experience at Testville Castle', '', True), ('Falconry experience', 'Testville Experience', '', False)]
with sync_playwright() as p:
    b, page, errs = new_page(p, w=360, h=800); E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    for want, title, desc, yes in CASES:
        g = E("([n, t, d]) => __t.ptGrade('a1_0', {n, mm: n, must: true, i: 'bolt', p: 40, h: 2}, t, {title: t, desc: d})", [want, title, desc])
        ok(bool(g) == yes, f"{want} / {title}: {'counts' if yes else 'does not count'} ({g})")
    # a place's own name
    g = E("(t) => __t.ptGrade('a1_0', {n: 'Cocktail class: The Bold Heron', n0: 'Cocktail class', sup: 'The Bold Heron', mm: 'Cocktail class', must: true, found: true, i: 'bolt', p: 40, h: 2}, t, {title: t})", 'Pub Tour starting at The Bold Heron'); ok(g == 0, f"a pub tour that names the pub isn't a cocktail class ({g})")
    # what is searched for
    for n, partner, want in (('Testville: 3 Hours by Boat', True, '3 Hours by Boat'), ('Escape room: The Vault', False, 'Escape room'), ('Boat Trip: Caves and Coast', True, 'Boat Trip: Caves and Coast')):
        r = E("([n, p]) => { __t.st.d.where = 'Testville'; return __t.vtQ('a1_0', {n, partner: p, i: 'bolt'}); }", [n, partner]); ok(r == want, f"{n}: searched as {want!r} ({r!r})")
    # the builder's own must-dos take a partner's product, the organiser's choices never do
    r = E("""() => { const base = {n: 'Axe throwing', mm: 'Axe throwing', must: true, i: 'bolt', p: 40, h: 2, nf: true}; __t.st.affPick = {}; const o = {};
      __t.st.swaps['a1'] = {...base}; o.mine = !!__t.affOk('a1', __t.st.swaps['a1']); __t.st.swaps['a1'] = {...base, bld: true}; o.bld = !!__t.affOk('a1', __t.st.swaps['a1']); __t.setIt('a1', {n: 'Axe throwing'}); o.after = !!__t.st.swaps['a1'].bld; return o; }""")
    ok(r['bld'] and not r['mine'] and not r['after'], f"placed by the builder: yes; chosen or changed by the organiser: left alone ({r})")
    ok(not errs, f"no page errors ({errs[:2]})"); b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
