"""B205 (testing chat, 18 Dec; Samuel: one journey with joint as a type, one link for the couple): on a joint (sten) do the
couple are two guests of honour, each a person in the headcount, going and paying, each with their own payment row; "12 of us"
stays 12; partner searches cover stag and hen ideas; no adult nights unasked; wording "Do Jonny and Chloe pay their own share?";
mixed-group vibes. A single guest of honour works as before."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'x', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
QS = []
TITLES = ["Lisbon Sunset Boat Party with Drinks", "Butlers in the Buff Hen Party Lisbon", "Lisbon Strip Club Night with VIP Entry",
          "Lisbon Kayak and Beach Day", "Lisbon Tuk Tuk City Tour", "Lisbon Surf Lesson for Groups"]
def viator(route):
    try: body = json.loads(route.request.post_data or "{}")
    except Exception: body = {}
    if isinstance(body.get('meet'), list):
        route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps({"meet": {}})); return
    QS.append(body.get('q'))
    L = [{"title": t, "url": f"https://www.viator.com/tours/Lisbon/x/d{100+i}-{7000+i}P{i}?pid=P00000&mcid=42383", "from": 25 + i * 5, "rating": 4.8, "reviews": 200, "minutes": 120, "code": f"{7000+i}P{i}"} for i, t in enumerate(TITLES)]
    route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps({"products": L, "total": 6, "dest": {"id": 538, "name": "Lisbon", "km": 1}}))
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    page.context.route(re.compile(r".*supabase\.co/functions/v1/viator.*"), viator)
    D = build(page, "Joint sten do for Jonny and Chloe in Lisbon, 12 of us, June, 3 nights, £600 each. A boat party and a beach day.")
    page.wait_for_timeout(1500)
    ok(E("__t.joint()") is True and E("__t.N()") == 12, f"a joint do of 12 ({E('__t.N()')})")
    ids = E("__t.ppl().map(p => p[0])")
    ok(len(ids) == 12 and 'TS' in ids and 'T2' in ids and 'SB' in ids, f"12 people, both guests of honour among them ({ids[:4]})")
    ok(E("__t.PN('TS')") == 'Jonny' and E("__t.PN('T2')") == 'Chloe', f"each has their own name ({E('__t.PN(\"TS\")')}, {E('__t.PN(\"T2\")')})")
    c = E("__t.C()")
    ok(c['going'] == 12 and c['pay'] == 10, f"12 going, 10 paying while the couple go free ({c})")
    t = page.inner_text('#view').replace('\n', ' ')
    ok('13 going' not in t.lower() and '12 people' in t.lower() or 'For each of the 10 paying' in t, f"the plan counts 12, not 13 ({re.findall(r'[Ff]or each of the \d+ \w+', t)[:2]})")
    ok('stag do' in QS and 'hen party' in QS, f"partner searches cover stag and hen ideas ({sorted(set(q for q in QS if q))[:8]})")
    names = ' | '.join(x['n'] for d in D for x in d)
    ok('Butlers' not in names and 'Strip Club' not in names and E("__t.adultAsked()") is False, "no adult nights added unasked")
    ok(E("__t.vibeList()").__contains__('act') and 'sport' not in E("__t.vibeList()") and 'pamper' not in E("__t.vibeList()") and {'sport', 'pamper'} <= set(E("__t.vibeMore()")), f"mixed vibes: shared ones first, the rest under More vibes ({E('__t.vibeList()')} / {E('__t.vibeMore()')})")
    E("__t.st.honPays = true"); c = E("__t.C()"); E("__t.st.honPays = false")
    ok(c['pay'] == 12, f"when the couple pay their own share, 12 paying ({c})")
    # dates by vote; the couple share one link, so they answer together
    E("(() => { const s = __t.st; s.signed = true; s.started = true; s.poll = __t.WK().slice(0, 3); s.pollSaved = true; s.shared = true; s.ffAnswers = true; s.date = null; s.datesAgreed = false; s.datesFixed = false; s.locked = false; s.lockedGoing = null; })()")
    W = E("__t.pollList()")
    ok(all(E(f"__t.ansOf({w!r}, 'T2') === __t.ansOf({w!r}, 'TS')") for w in W), "one link: the second guest of honour's answer is the first's")
    for w in W:
        n = E(f"__t.goingFor({w!r}).length"); line = E(f"__t.whoGoing({n}, __t.goingFor({w!r}))")
        m = re.search(r'and (\d+) friends?', line); k = int(m.group(1)) if m else 0
        ok(1 + 2 + k == n, f"'{n} can make it: {line}' adds up")
    E(f"__t.st.date = {W[0]!r}; __t.go('lock')"); page.wait_for_timeout(300)
    t = page.inner_text('#view').replace('\n', ' ')
    ok('Do Jonny and Chloe pay their own share?' in t, "lock: 'Do Jonny and Chloe pay their own share?'")
    g, pay = E("[__t.goingIds().length, __t.C().pay]")  # rec 4 (25 Dec): before locking Lock shows who's said yes; the paying count is in the price basis
    ok(pay == g - 2, f"lock counts both: {g} in the plan, {pay} paying")
    m2 = re.search(r'[Yy]ou, Jonny and Chloe and (\d+) friends?', t)
    gy = E("__t.goingFor(__t.st.date).length")  # 26 Dec (personas 8): Lock counts the people who said yes, the same on every line
    ok(m2 and 3 + int(m2.group(1)) == gy and f'{gy} going' in t, f"lock lists everyone going ({m2.group(0) if m2 else ''}, {gy} going)")
    E("__t.ACT.honTog()"); page.wait_for_timeout(200)
    E("__t.ACT.lock ? __t.ACT.lock() : null"); E("__t.st.locked = true; __t.st.lockedGoing = __t.st.lockedGoing || __t.goingFor(__t.st.date)"); page.wait_for_timeout(200)
    pi = E("__t.payIds()")
    ok('TS' in pi and 'T2' in pi and len(pi) == E("__t.C().pay"), f"each guest of honour has their own payment row ({len(pi)} paying)")
    E("__t.tabTo('group')"); page.wait_for_timeout(300)
    t = page.inner_text('#view')
    ok('Jonny' in t and 'Chloe' in t and 'Jonny and Chloe · Deposit' not in t.replace('\n', ' '), "Group lists Jonny and Chloe as two people")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
    # a single guest of honour, as before
    b, page, errs = new_page(p)
    E = page.evaluate
    build(page, "Stag do for Dan in Krakow, 8 of us, May, 2 nights, £400 each. Go karting and a big night out.")
    c = E("__t.C()"); ids = E("__t.ppl().map(p => p[0])")
    ok(E("__t.joint()") is False and 'T2' not in ids and len(ids) == 8 and c['going'] == 8 and c['pay'] == 7, f"a stag do: 8 going, 7 paying, one guest of honour ({c})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
