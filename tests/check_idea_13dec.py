"""B11 (Samuel, 13 Dec): 'Not sure what to do yet?' replaces 'Not sure where yet?' on page 1, asks UK or abroad, when and the vibe, and writes an idea into the brief."""
import sys
from common import new_page, sync_playwright
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.st.started = true; __t.st.screen = 'brief'; __t.st.notes = ''; __t.render()"); page.wait_for_timeout(300)
    v = page.inner_text("#view")
    ok("Not sure what to do yet?" in v and "Not sure where yet?" not in v, "page 1 has the new link instead of the old one")
    page.click("text=Not sure what to do yet?"); page.wait_for_timeout(300)
    page.click('[data-act="ideaMake"]'); page.wait_for_timeout(200)
    ok(E("__t.st.notes") == '', "asks for UK or abroad before making an idea")
    page.click('[data-arg="hen|0"]'); page.wait_for_timeout(100)
    page.click('[data-arg="abroad|1"]'); page.wait_for_timeout(150)
    ok('on' in (page.get_attribute('[data-arg="abroad|1"]', 'class') or ''), "tapping a choice shows it picked")
    page.click('[data-arg="mon|June"]'); page.click('[data-arg="vibe|active"]'); page.click('[data-act="ideaMake"]'); page.wait_for_timeout(300)
    n = E("__t.st.notes"); print("   ", n)
    ok(n.startswith("Stag do in"), "says Stag do, as picked")
    page.wait_for_timeout(600)
    who = page.inner_text("#view")
    ok("Who: The hen" not in who and "Who: The stag" in who.replace("\n", " ") or "Who:" not in who, "the Who chip says stag, not hen")
    ok("in June" in n and "active weekend" in n and E("__t.st.sheet") is None, "writes an abroad, June, active idea into the brief")
    ok(any(c in n for c in ['Benidorm','Prague','Budapest','Krakow','Albufeira','Lisbon','Amsterdam','Tenerife','Riga','Hamburg','Berlin','Dublin','Magaluf','Barcelona','Marbella','Bratislava','Tallinn','Ibiza','Porto','Madrid']), "the place is abroad")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
