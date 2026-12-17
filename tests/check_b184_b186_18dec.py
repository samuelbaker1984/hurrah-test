"""B184–B186 (Samuel, 17 Dec 18:21, the Miami stag, "Random test briefs - 16 Dec" no. 1): any boat trip is one kind and
any shared kind is a repeat; free slots our list can't fill use a live search for places free by nature, "Free · near
your stay"; a wheelchair user means no bike tours, parasailing, hikes, climbing or small boats, and page 2 says
"Needs to be accessible"."""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'x', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
MIAMI = "Hi! So I'm organising Liam's stag do and honestly I've no idea where to start. We've been going back and forth but I think we've landed on Miami, probably October. It's looking like 13 people at the moment but that could change by a few. We were thinking 3 nights, maybe arriving Friday afternoon. In terms of money, people have said about £2000 a head plus flights is about the limit. Things people have mentioned: karaoke and the local nightlife street. Money is no object. Most of us are over 50. We have one wheelchair user, so it needs to be accessible. A couple of us are teetotal. Thanks!"
T = ["2-Hours Private Miami Boat Rental With Champagne", "Private Miami Boat Charter: Sightseeing, Sunset & Sandbar", "50ft Luxury Yacht Rental in Miami Beach Captain, Fun & Party!"]
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    ok(all(E(f"__t.sameAct({a!r}, {c!r})") for i, a in enumerate(T) for c in T[i + 1:]), "B184: the three Miami boat trips are one kind")
    ok(E(f"__t.actGroups({T[2]!r})") == ['boat'] and 'walk' not in E(f"__t.actGroups({T[1]!r})"), "B184: a yacht is a boat; a boat trip with 'sightseeing' isn't a city walk")
    ok(not E("__t.sameAct('Private Group Art Deco & History Bike Tour', 'Private Miami Boat Charter')"), "B184: a bike tour and a boat trip are different kinds")
    D = build(page, MIAMI); page.wait_for_timeout(1500)
    names = [x['n'] for d in D for x in d]
    boats = [n for n in names if E(f"__t.actGroups({n!r}).includes('boat')")]
    ok(len(boats) <= 1, f"B184: at most one boat trip in the plan ({boats})")
    ok(E("__t.needAccess()") is True, "B186: the brief's wheelchair user is read")
    bad = [n for n in names if re.search(r'bike|cycl|parasail|hike|climb|boat rental|charter|yacht rental|kayak|jet ?ski', n, re.I)]
    ok(not bad, f"B186: no bike tours, parasailing, hikes, climbing or small boats ({bad})")
    ok(E("__t.accBad('Fly South Beach Via Flysobe Parasail')") and E("__t.accBad('Private Group Art Deco & History Bike Tour with Local Historian')") and E("__t.accBad('2-Hours Private Miami Boat Rental With Champagne')") and not E("__t.accBad('Art Deco Walking Tour')"), "B186: what's left out when it must be accessible")
    E("__t.st.screen = 'playback'; __t.render()"); page.wait_for_timeout(300)
    ok('Needs to be accessible' in page.inner_text('#view'), "B186: page 2 says 'Needs to be accessible', with Change")
    fm = [x for d in D for x in d if re.match(r'free morning', x['n'], re.I)]
    live = E("__t.allItems().filter(([k, it]) => it && it.liveFree).map(([k, it]) => [it.n, it.s])")
    ok(not fm or not live, f"B185: a free slot is a named place when one is found ('Free morning' left: {len(fm)}; live: {live[:2]})")
    ok(all('Free · near your stay' in s for _, s in live), "B185: live free places say 'Free · near your stay'")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
