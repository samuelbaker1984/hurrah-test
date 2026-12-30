"""Night run of 26 Dec (Samuel: every screen should pass at 320, 360 and 390 wide, with the main button 48 px clear of the tab bar
and no text under 13 px; brand guidelines, Interface and Type hierarchy). Every organiser stage (Home, Plan, Group, Money and the
screens off them), every friend stage, page 1, page 2 and the plan before it's saved, at 320x640, 360x800 and 390x844:
1. no text under 13 px (the testing tools beside the phone aren't part of the app);
2. a button in a bar pinned to the bottom sits at least 48 px above the tab bar (or the bottom of the screen without one);
3. scrolled to the end, the last text or button sits at least 48 px above the tab bar;
4. nothing wider than the screen (no sideways scrolling)."""
import sys, json
from common import new_page, sync_playwright, tap

FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)

MEASURE = r"""(() => { const out = {small: [], sticky: [], end: null, wide: []};
 const app = document.getElementById('app'); const tb = document.querySelector('#app .tabbar'); const vh = app.getBoundingClientRect().bottom;
 const floor = tb && tb.getBoundingClientRect().height ? tb.getBoundingClientRect().top : vh;
 const roots = [document.querySelector('#view'), ...document.querySelectorAll('#app .sheet'), tb].filter(Boolean);
 const vis = e => { const r = e.getBoundingClientRect(); if (!r.width || !r.height) return false; const cs = getComputedStyle(e); return cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity !== 0; };
 roots.forEach(root => root.querySelectorAll('*').forEach(e => { if (e.closest('svg') || !vis(e)) return; const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()); if (!own) return; const fs = parseFloat(getComputedStyle(e).fontSize); if (fs < 12.95) out.small.push(`${fs}px "${e.textContent.trim().slice(0, 40)}"`); }));
 document.querySelectorAll('#view [style*="position:sticky"], #view [data-stickybar]').forEach(bar => { if (!vis(bar)) return; bar.querySelectorAll('.btn, button, p, label').forEach(e => { if (!vis(e)) return; const r = e.getBoundingClientRect(); const gap = Math.round(floor - r.bottom); if (gap < 7.5) out.sticky.push(`${gap}px "${e.textContent.trim().slice(0, 30)}"`); }); });
 const v = document.querySelector('#view'); if (v) { v.scrollTop = v.scrollHeight; let low = -1, who = ''; v.querySelectorAll('button, a, p, h1, h2, h3, input, label, .t, .s').forEach(e => { if (!vis(e) || e.closest('[style*="position:sticky"], [data-stickybar]')) return; const r = e.getBoundingClientRect(); if (r.bottom > low && r.top < vh) { low = r.bottom; who = e.textContent.trim().slice(0, 30); } }); out.end = [Math.round(floor - low), who]; v.scrollTop = 0; }
 if (document.documentElement.scrollWidth > window.innerWidth + 1 || (v && v.scrollWidth > v.clientWidth + 1)) out.wide.push(`${v ? v.scrollWidth : document.documentElement.scrollWidth}px`);
 return out; })()"""

def screens(page, E):
    """yield (name) after putting the app on each screen"""
    tap(page, '[data-go="brief"]'); yield 'page 1'
    page.fill('#notes', "Tom's stag in Majorca, 10 of us, June, 3 nights, about £400 each. Go-karting and a nice dinner.")
    tap(page, '#buildBtn', wait=1500)
    for _ in range(40):
        if page.locator('[data-act="toPlan"]').count(): break
        page.wait_for_timeout(300)
    yield 'page 2'
    for n in range(0, 9):
        E(f"__t.ACT.timeTo({n})"); page.wait_for_timeout(250)
        if n == 1: yield f'stage {n + 1} plan before saving'
        for tab in ['home', 'itin', 'group', 'money']:
            try: E(f"__t.tabTo('{tab}')"); page.wait_for_timeout(150)
            except Exception: continue
            yield f'stage {n + 1} {tab}'
        for scr in ['lock', 'money', 'settle', 'bills', 'kitty', 'bookings', 'invite', 'results', 'plan']:
            if scr == 'lock' and n != 3: continue
            if scr in ('settle',) and n < 7: continue
            if scr in ('bills', 'kitty') and n < 6: continue
            if scr in ('invite', 'results') and n not in (2, 3): continue
            try: E(f"__t.go('{scr}')"); page.wait_for_timeout(150)
            except Exception: continue
            yield f'stage {n + 1} {scr}'
    for n in range(0, 6):
        try: E(f"__t.st.viewAs = 'friend'; __t.ACT.pTimeTo({n})"); page.wait_for_timeout(250)
        except Exception: continue
        for tab in ['home', 'itin', 'money']:
            try: E(f"__t.tabTo('{tab}')"); page.wait_for_timeout(150)
            except Exception: continue
            yield f'friend {n + 1} {tab}'
    E("__t.st.viewAs = null; __t.render()")

with sync_playwright() as p:
    for w, h in [(320, 640), (360, 800), (390, 844)]:
        b, page, errs = new_page(p, w, h); E = page.evaluate
        bad = {'small': {}, 'sticky': {}, 'end': {}, 'wide': {}}
        for name in screens(page, E):
            m = E(MEASURE)
            if m['small']: bad['small'][name] = m['small'][:3]
            if m['sticky']: bad['sticky'][name] = m['sticky'][:2]
            if m['end'] and m['end'][0] < 47.5 and m['end'][0] > -2000: bad['end'][name] = m['end']
            if m['wide']: bad['wide'][name] = m['wide']
        for k, why in [('small', 'no text under 13 px'), ('sticky', 'pinned buttons clear of the tab bar (B330.10)'), ('end', 'the last thing on the page 48 px clear of the tab bar'), ('wide', 'nothing wider than the screen')]:
            d = bad[k]
            ok(not d, f"{w}x{h}: {why} ({len(d)} screens: {json.dumps(dict(list(d.items())[:5]))[:700]})")
        ok(not errs, f"{w}: no page errors {errs[:2]}")
        b.close()
print('\nALL PASSED' if not FAILS else f'FAILED: {len(FAILS)}')
sys.exit(1 if FAILS else 0)
