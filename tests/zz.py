import sys; sys.argv=['x','none']; __file__='/home/claude/hurrah-test/tests/x.py'; exec(open('/home/claude/hurrah-test/tests/check_b330_30dec.py').read().split("\nwith sync_playwright() as p:")[0])
g = lambda i, n, t, la=51.49, lo=-3.18: {"id": f"ChIJtest{i}xxxxxxxx", "name": n, "addr": "1 Test Street", "lat": la, "lon": lo, "type": t, "types": [t, "point_of_interest"]}
with sync_playwright() as p:
    b, page, errs, asked = build(p, "Stag do for Tom in Cardiff, 8 of us, May 2027, 3 nights, £300 each. Surf lesson and go-karting.", PR=PR, places={"surf": [g(1, "Testbay Surf School", "sports_school", 51.95, -4.0)]})
    print(page.evaluate("[JSON.stringify(__t.st.found.far), JSON.stringify(__t.st.d.must), JSON.stringify(__t.mustOpt(__t.st.d.must.find(x => /surf/i.test(x)))), Object.keys(__t.st.found), __t.st.dbgFar, JSON.stringify(__t.st.mustTried)]"))
