"""Samuel, 13 Dec 11:30: a busy Saturday is spread again when the plan first shows (after late additions); plans made with
'Not sure what to do yet?' say 'Change for something else?' instead of 'Not what you meant?'."""
import sys
from common import new_page, sync_playwright
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    r = E("""(() => { const it = (n, i) => ({n, s:'about 15 min by taxi from your stay', i, p:30, found:true});
      __t.st.added[1] = (__t.st.added[1] || []).concat([it('Sightseeing: Port cellar tour', 'bolt'), it('Beach club afternoon', 'sun'), it('Flower-crown class', 'bolt')]);
      __t.st.autoMoved = {}; __t.st.spreadOnce = false; window.__before = __t.dayLoad(1); __t.st.screen = 'plan'; __t.render(); return 0; })()""")
    page.wait_for_function("__t.st.spreadOnce === true", timeout=20000)  # B32: the first show waits for Viator's stag or hen list
    r = E("[window.__before, __t.dayLoad(1), Object.keys(__t.st.autoMoved || {}).length]")
    print("   ", r)
    ok(r[1] < r[0], "late additions are spread when the plan first shows (with no Moved label, B15.2)")
    E("__t.st.added[0] = (__t.st.added[0] || []).concat([{n:'Golf', s:'Some Club', i:'bolt', p:20, loose:true, found:true}]); __t.st.fromIdea = true; __t.st.open = {0:true,1:true,2:true}; __t.render()"); page.wait_for_timeout(200)
    v = page.inner_text('#view')
    ok("Change for something else?" not in v and "Not what you meant?" not in v and "Change something" in v, "no per-item change link; 'Change something' at the top of the day (Samuel 13 Dec 15:25)")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
