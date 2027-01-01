"""B356 (Samuel, 1 Jan 2027, screenshot from his Android phone): talking filled the box with "you're welcome that you're welcome that I'm you're welcome that I'm testing…".
Some Android phones send the whole sentence again as each word is heard, each time as a new result. A made-up microphone plays what each kind of phone sends."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
FAILS = []
def ok(c, t): print(('PASS ' if c else 'FAIL ') + t, flush=True); FAILS.append(t) if not c else None
FAKE = """() => { let t = 1e12; Date.now = () => t; window.__tick = ms => { t += ms; };
 window.SpeechRecognition = window.webkitSpeechRecognition = class { constructor() { window.__r = this; this.res = []; } start() { this.on = true; } stop() { this.on = false; if (this.onend) this.onend(); } abort() { this.aborted = true; this.stop(); }
  send(i, txt, fin) { this.res[i] = Object.assign([{transcript: txt, confidence: fin ? .9 : 0}], {isFinal: !!fin}); this.onresult({resultIndex: i, results: this.res}); } }; }"""
with sync_playwright() as p:
    b, page, errs = new_page(p, 360, 740); E = page.evaluate; E(FAKE)
    val = lambda: page.input_value('#notes')
    def start(txt=''): E("t => { if (__t.st.listening) __t.ACT.listen(); __t.st.notes = t; __t.go('brief'); __t.render(); }", txt); page.click('[data-act="listen"]'); page.wait_for_timeout(80)
    def grow(words, i0=0, gap=250, sep=''):  # Samuel's phone: a new, longer result for each word
        w = words.split()
        for i in range(len(w)): E("([i, s, g]) => { __tick(g); __r.send(i, s, true); }", [i0 + i, sep + ' '.join(w[:i + 1]), gap])
        return i0 + len(w)
    start(); grow("you're welcome that I'm testing this for you"); ok(val() == "you're welcome that I'm testing this for you", f"his sentence, once ({val()!r})")
    start(); grow("Tom's stag in Leeds for eight of us", gap=2500); ok(val() == "Tom's stag in Leeds for eight of us", f"said slowly, still once ({val()!r})")
    start(); k = grow("Tom's stag in Leeds"); E("__tick(3000)"); k = grow("He loves golf", k); E("__tick(3000)"); grow("He loves go karting", k)
    ok(val() == "Tom's stag in Leeds He loves golf He loves go karting", f"three sentences with pauses: all kept, even two that start the same ({val()!r})")
    start(); [E("([i, s]) => { __tick(300); __r.send(i, s, true); }", [i, s]) for i, s in enumerate(["Tom", "Tom's", "Tom's stag in leads", "Tom's stag in Leeds for", "Tom's stag in Leeds for a", "Tom's stag in Leeds for eight of us"])]
    ok(val() == "Tom's stag in Leeds for eight of us", f"the phone changes its mind about a word: the last version only ({val()!r})")
    start(); [E("([i, s]) => { __tick(300); __r.send(i, s, true); }", [i, s]) for i, s in enumerate(["you", "your", "you're welcome", "You're welcome.", "You're welcome. It's in May"])]; ok(val() == "You're welcome. It's in May", f"capitals and full stops don't matter ({val()!r})")
    # a computer, and phones that behave: one result that changes, then the next
    start()
    for i, parts in enumerate((["Jo's hen", "Jo's hen in Bath"], [" she likes", " she likes wine"], [" she likes cheese"])):
        for s in parts: E("([i, s, f]) => { __tick(400); __r.send(i, s, f); }", [i, s, s == parts[-1]])
        E("__tick(2000)")
    ok(val() == "Jo's hen in Bath she likes wine she likes cheese", f"a phone or computer that already worked: nothing lost ({val()!r})")
    start("Stag do for Ben."); grow("ten of us in May"); ok(val() == "Stag do for Ben. ten of us in May", f"what was typed first stays ({val()!r})")
    page.click('[data-act="listen"]'); page.wait_for_timeout(80); page.click('[data-act="listen"]'); page.wait_for_timeout(80); grow("with go karting"); ok(val() == "Stag do for Ben. ten of us in May with go karting", f"stopped and started again: added on the end ({val()!r})")
    start(); grow("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty and so on and on until the box is full and then some more words after that to be sure"); ok(E("(() => { const t = document.getElementById('notes'); return t.scrollHeight - t.clientHeight - t.scrollTop < 3; })()"), "a long one: the newest words stay in view")
    start(); grow("Tom's stag in Leeds"); E("__t.ACT.exStart()"); page.wait_for_timeout(80); E("(() => { __tick(300); __r.send(4, \"Tom's stag in Leeds for eight\", true); })()"); ok(E("__t.st.notes") == '' and E("!!__r.aborted"), "Start again while it's listening: nothing from before is added")
    ok(not errs, f"no page errors ({errs[:2]})"); b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
