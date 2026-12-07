"""The "Add a WhatsApp chat" sheet end to end: an Android .txt export, an iPhone .zip export, pasted messages,
the example chats, the "which place?" choice on What we heard, and the microphone fallback.
The export files are made from chat_cases.py. The iPhone .zip needs JSZip locally, because the workspace
can't reach cdnjs: npm install jszip@3.10.1 --prefix /tmp/jszipdl
"""
import glob
import re
import sys

from common import new_page, sync_playwright, screen, tap
from chat_cases import SCENARIOS

JSZIP = "/tmp/jszipdl/node_modules/jszip/dist/jszip.min.js"
fails = []

import os, zipfile
os.makedirs("/tmp/chatfiles", exist_ok=True)
open("/tmp/chatfiles/WhatsApp Chat with Toms Stag.txt", "w", encoding="utf-8").write(SCENARIOS[0]["chat"])
with zipfile.ZipFile("/tmp/chatfiles/WhatsApp Chat - Chloes Hen.zip", "w") as z:
    z.writestr("_chat.txt", SCENARIOS[5]["chat"])


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.context.route(re.compile(r".*cdnjs\.cloudflare\.com/ajax/libs/jszip/.*"),
                       lambda r: r.fulfill(status=200, content_type="application/javascript", body=open(JSZIP).read()))
    page.click('[data-go="brief"]')
    page.wait_for_timeout(200)

    # 1. Android .txt export
    tap(page, '[data-sheet="pastechat"]')
    ok(page.locator('#chatFile').count() == 1, "Sheet has a file chooser")
    page.set_input_files('#chatFile', glob.glob('/tmp/chatfiles/*.txt')[0])
    page.wait_for_timeout(600)
    view = page.inner_text('#view')
    ok("WhatsApp chat: Tom's Stag" in view or "WhatsApp chat: Tom’s Stag" in view, "Android export: chip shows the group")
    ok('Krakow' in view and '11' in view, "Android export: Krakow and 11 people picked up")
    ok(not page.locator('#buildBtn').is_disabled(), "Build my plan is enabled with only a chat")
    page.screenshot(path='/tmp/chat_brief.png')
    tap(page, '#buildBtn', wait=900)
    ok(screen(page) == 'playback', "Chat -> What we heard")
    pb = page.inner_text('#view')
    ok('Krakow' in pb and 'Make sure your passport is in date' in pb and 'Vegetarian' in pb, "What we heard shows place, note and diet")
    page.screenshot(path='/tmp/chat_playback.png')
    page.evaluate("__t.go('brief')")
    page.wait_for_timeout(200)

    # 2. iPhone .zip export (tie between two places)
    tap(page, '[data-sheet="pastechat"]')
    page.set_input_files('#chatFile', glob.glob('/tmp/chatfiles/*.zip')[0])
    page.wait_for_timeout(900)
    view = page.inner_text('#view')
    ok("Chloe" in view, "iPhone zip export read")
    tap(page, '#buildBtn', wait=900)
    ok(page.locator('[data-act="wherePick"]').count() == 2, "Tie: asks Ibiza or Majorca")
    ok(page.locator('[data-act="toPlan"]').count() == 0, "Can't build until the place is chosen")
    page.screenshot(path='/tmp/chat_tie.png')
    page.locator('[data-act="wherePick"]').nth(1).click()
    page.wait_for_timeout(300)
    if page.locator('[data-act="honPick"]').count(): page.locator('[data-act="honPick"]').first.click(); page.wait_for_timeout(200)
    ok(page.evaluate("__t.st.d.where") in ('Majorca', 'Mallorca') and page.locator('[data-act="toPlan"]').count() == 1,
       "Choosing a place unlocks Build the plan")
    page.evaluate("__t.go('brief')")
    page.wait_for_timeout(200)

    # 3. Pasted messages (copied from WhatsApp, time first)
    tap(page, '[data-sheet="pastechat"]')
    tap(page, '[data-act="pasteOpen"]')
    page.fill('#chatText', "[10:15, 06/12/2026] Jess: Emma's hen! Lisbon 19th to 22nd September\n[10:16, 06/12/2026] Jess: 8 of us, £400 each, flights not included\n[10:17, 06/12/2026] Amy: Wine tasting please 🍷")
    tap(page, '[data-act="chatRead"]', wait=400)
    view = page.inner_text('#view')
    ok('Lisbon' in view and 'Emma' in view, "Pasted messages read")
    # typed notes add to the chat
    page.fill('#notes', 'One vegan.')
    page.wait_for_timeout(300)
    ok('Vegan' in page.inner_text('#picked'), "Typed notes add to what the chat gave")
    tap(page, '[data-act="chatDrop"]')
    ok(page.evaluate("__t.st.chatD") is None, "Remove clears the chat")

    # 4. Example chats rotate
    seen = set()
    for _ in range(3):
        tap(page, '[data-sheet="pastechat"]')
        tap(page, '[data-act="chatExample"]', wait=300)
        seen.add(page.evaluate("__t.st.chat && __t.st.chat.group"))
    ok(len(seen) == 3, f"3 different example chats: {seen}")

    # 5. Not a chat file at all -> read as plain text
    tap(page, '[data-sheet="pastechat"]')
    tap(page, '[data-act="pasteOpen"]')
    page.fill('#chatText', "Jake's stag, about 20 of us, Newcastle in March, 150 a head")
    tap(page, '[data-act="chatRead"]', wait=300)
    ok(page.evaluate("__t.st.chatD && __t.st.chatD.where") == 'Newcastle', "Plain pasted text is read too")

    # 6. Microphone without speech support: explains, no example filled in
    page.evaluate("__t.ACT.chatDrop(); document.getElementById('notes').value = ''; __t.st.notes = ''; __t.render()")
    page.evaluate("window.SpeechRecognition = undefined; window.webkitSpeechRecognition = undefined")
    tap(page, '[data-act="listen"]', wait=300)
    ok(page.evaluate("__t.st.notes") == '', "Mic without speech support doesn't fill in the example")
    ok('keyboard' in (page.inner_text('.toast') if page.locator('.toast').count() else ''), "Mic explains to use the keyboard microphone")

    ok(not errs, f"No page errors: {errs}")
    b.close()

print("\nFAILED:" if fails else "\nALL PASSED", fails if fails else "")
