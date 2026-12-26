"""Six made-up stag and hen dos, each written three ways:
  chat   - a WhatsApp "Export chat (without media)" file, Android or iPhone format
  typed  - what an organiser types into the box
  spoken - what phone dictation produces when the organiser says it
           (proper nouns capitalised, no punctuation, mostly digits, some slips)
All names and businesses are invented. `key` is what a correct reading picks up.
`must`: each entry is a list of alternative words; one must appear in a must-do,
note or question. `diet`/`notes` are words that must appear somewhere.
"""

LRM = "‎"  # iPhone exports put this mark before system and media lines

SCENARIOS = [
    {
        "id": "S1",
        "title": "Stag, Krakow, Android: place changed by a poll, one drops out",
        "key": {"type": "stag", "name": "Tom", "n": 11, "where": ["Krakow"], "month": "June", "nights": 3,
                "hi": 350, "total": False, "incl": True, "from": "Manchester",
                "must": [["kart"], ["gun", "shoot"]], "not_must": ["clay"], "diet": ["veg"], "notes": ["passport"]},
        "chat": """14/11/2026, 20:01 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
14/11/2026, 20:01 - Sam Baker created group "Tom's Stag 🍻"
14/11/2026, 20:01 - Sam Baker added Jamie, Lee, Chris, Rob, Dave
14/11/2026, 20:03 - Sam Baker: Right lads. Tom's asked me to be best man so I'm sorting the stag 🎉
14/11/2026, 20:03 - Jamie: Get in!! 🍻🍻
14/11/2026, 20:05 - Sam Baker: Thinking abroad, June, Friday to Monday. About 12 of us
14/11/2026, 20:06 - Lee: Prague?? Did it for Rob's 30th, it's mental
14/11/2026, 20:06 - Rob: 😂😂 never again
14/11/2026, 20:09 - Chris: Krakow is way cheaper tbh
14/11/2026, 20:12 - Sam Baker: POLL:
Where are we going?
OPTION: Prague (3 votes)
OPTION: Krakow (7 votes)

14/11/2026, 20:40 - Sam Baker: Krakow it is 🇵🇱
14/11/2026, 20:41 - Dave: <Media omitted>
14/11/2026, 20:44 - Jamie: Has to be go karting, Tom won't shut up about it
14/11/2026, 20:45 - Lee: And shooting! Real guns not clay pigeons
14/11/2026, 20:47 - Sam Baker: Budget wise I'm thinking £350 each including flights. Flying from Manchester
14/11/2026, 20:48 - Rob: Fine by me
14/11/2026, 20:52 - Chris: Just so you know I'm veggie these days 🥦
14/11/2026, 21:15 - Dave: Lads I can't make June, sorry, wedding that weekend 😩
14/11/2026, 21:17 - Sam Baker: Gutted mate. So 11 of us then
14/11/2026, 21:20 - Sam Baker: Everyone make sure your passport is in date please""",
        "typed": "Tom's stag. 11 of us, Krakow in June, Friday to Monday. £350 each including flights from Manchester. "
                 "Must do go-karting and shooting with real guns. One vegetarian. Everyone needs a passport that's in date.",
        "spoken": "Right so it's Tom's stag there's 11 of us we're going to Krakow in June Friday to Monday budget's about 3:50 each "
                  "including flights flying from Manchester he wants go karting and shooting real guns not clay pigeons oh and Chris "
                  "is vegetarian and tell everyone to check their passports are in date",
    },
    {
        "id": "S2",
        "title": "Hen, Brighton, iPhone: UK, exact date, surprise and dress code",
        "key": {"type": "hen", "name": "Sophie", "n": 10, "where": ["Brighton"], "month": "June", "day": 12, "nights": 2,
                "hi": 250, "total": False,
                "must": [["afternoon tea"], ["cocktail"], ["spa"]], "diet": ["gluten"], "notes": ["white", "friday"]},
        "chat": f"""[02/12/2026, 18:30:12] Sophie's Hen 💍: {LRM}Messages and calls are end-to-end encrypted. No one outside of this chat, not even WhatsApp, can read or listen to them.
[02/12/2026, 18:30:12] Emma: {LRM}Emma created group “Sophie's Hen 💍”
[02/12/2026, 18:31:40] Emma: Hiii girls!! 💕💕 As maid of honour I'm organising Sophie's hen!!
[02/12/2026, 18:32:05] Lucy: Yesss 🥂
[02/12/2026, 18:33:51] Emma: I'm thinking Brighton, the weekend of 12th June, 2 nights
[02/12/2026, 18:35:10] Hannah: Love Brighton 😍
[02/12/2026, 18:36:22] Emma: Budget about £250 each, I know money's tight for some of us
[02/12/2026, 18:38:00] Megan: {LRM}image omitted
[02/12/2026, 18:38:45] Megan: She'd LOVE a bottomless afternoon tea
[02/12/2026, 18:40:13] Lucy: And a cocktail making class!!
[02/12/2026, 18:41:30] Katie: Spa morning on the Sunday? 🧖‍♀️
[02/12/2026, 18:42:02] Emma: Yes!! Don't tell Sophie about the spa, it's a surprise 🤫
[02/12/2026, 18:44:19] Chloe: Just a heads up I'm gluten free x
[02/12/2026, 18:47:55] Emma: So that's 10 of us including Sophie
[02/12/2026, 18:49:31] Hannah: {LRM}This message was deleted.
[02/12/2026, 18:52:07] Emma: Dress code Saturday night is all white 🤍 Can everyone let me know by Friday if you're in?""",
        "typed": "Sophie's hen do. 10 of us including her. Brighton, the weekend of 12th June, 2 nights. About £250 each. "
                 "She'd love a bottomless afternoon tea, a cocktail making class and a spa morning on the Sunday (it's a surprise). "
                 "One of us is gluten free. Dress code on Saturday night is all white. Can everyone let me know by Friday if you're in?",
        "spoken": "So it's Sophie's hen do there's 10 of us including her we're going to Brighton the weekend of the 12th of June for "
                  "2 nights budget is about £250 each she'd love a bottomless afternoon tea and a cocktail making class and a spa "
                  "morning on the Sunday but that's a surprise one of the girls is gluten free and the dress code on Saturday night "
                  "is all white can everyone let me know by Friday if they're in",
    },
    {
        "id": "S3",
        "title": "Stag, Benidorm, Android: banter, links, deleted messages, 'all in' budget",
        "key": {"type": "stag", "name": "Dan", "n": 16, "where": ["Benidorm"], "month": "August", "nights": 4,
                "hi": 500, "total": False, "incl": True, "from": "Bristol",
                # B95 (testing chat, 15 Dec): "fancy dress on the Saturday" is a must-do (a themed night out) as well as a note
                "must": [["boat"], ["beach club"], ["fancy dress"]], "notes": ["fancy dress"]},
        "chat": """20/10/2026, 22:14 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
20/10/2026, 22:14 - Big Kev created group "DAN'S STAG 🔥"
20/10/2026, 22:15 - Big Kev: Lads!!! Dan's stag. Benidorm. August. No arguments 😂
20/10/2026, 22:15 - Ste: BENIDORM 🍻🍻🍻
20/10/2026, 22:16 - Ash: Fancy dress on the Saturday obviously
20/10/2026, 22:18 - Big Kev: Thursday to Monday, 4 nights
20/10/2026, 22:19 - Ste: <Media omitted>
20/10/2026, 22:19 - Ste: <Media omitted>
20/10/2026, 22:21 - Ash: How much we looking at
20/10/2026, 22:23 - Big Kev: No more than 500 quid all in, flights from Bristol
20/10/2026, 22:24 - Mo: Boat party has to happen
20/10/2026, 22:24 - Mo: https://www.example.com/benidorm-boat-party-2027
20/10/2026, 22:30 - Ste: And a beach club day ☀️
20/10/2026, 22:31 - Jord: This message was deleted
20/10/2026, 22:35 - Big Kev: 16 of us so far, I'll add the rest tomorrow
20/10/2026, 22:40 - Jord: I'm in, what dates in August?
20/10/2026, 22:41 - Big Kev: TBC, I'll do a poll""",
        "typed": "Dan's stag, 16 lads, Benidorm in August, Thursday to Monday. No more than £500 each all in, flying from Bristol. "
                 "Boat party and a beach club day, fancy dress on the Saturday.",
        "spoken": "Dan's stag 16 of us Benidorm in August Thursday to Monday 4 nights no more than 500 quid all in flying from "
                  "Bristol we need a boat party a beach club day and fancy dress on the Saturday",
    },
    {
        "id": "S4",
        "title": "Hen, Lisbon, iPhone: total budget, flights not included, exact dates",
        "key": {"type": "hen", "name": "Emma", "n": 8, "where": ["Lisbon"], "month": "September", "day": 19, "nights": 3,
                "hi": 3200, "total": True, "incl": False, "from": "London",
                "must": [["wine"], ["boat"], ["dinner"]], "diet": ["vegan"], "notes": ["pink"]},
        "chat": f"""[15/11/2026, 09:12:44] Emma's Hen 👰‍♀️: {LRM}Messages and calls are end-to-end encrypted. No one outside of this chat, not even WhatsApp, can read or listen to them.
[15/11/2026, 09:13:02] Jess: Morning ladies ☀️ Emma's hen planning thread!
[15/11/2026, 09:13:40] Jess: Lisbon, 19th to 22nd September 🇵🇹
[15/11/2026, 09:15:11] Amy: Can we fly from Gatwick?
[15/11/2026, 09:16:30] Jess: Yes Gatwick 👍 Flights aren't included in the budget btw, everyone books their own
[15/11/2026, 09:20:05] Jess: Emma's parents have given us £3,200 towards it so that's our total budget for the 8 of us
[15/11/2026, 09:22:18] Becky: Wine tasting!!! 🍷
[15/11/2026, 09:24:47] Laura: Sunset boat trip 🌅
[15/11/2026, 09:25:30] Jess: And a nice dinner on the Saturday night
[15/11/2026, 09:27:52] Amy: Remember I'm vegan 🌱
[15/11/2026, 09:30:00] Jess: {LRM}GIF omitted
[15/11/2026, 09:31:15] Jess: Bring something pink for the Saturday 💗""",
        "typed": "Emma's hen do, 8 of us, Lisbon 19th to 22nd September. Total budget £3,200 between us, not including flights. "
                 "Flying from Gatwick. Wine tasting, a sunset boat trip and a nice dinner on the Saturday night. One vegan. "
                 "Bring something pink for the Saturday.",
        "spoken": "It's Emma's hen do 8 of us Lisbon from the 19th to the 22nd of September we've got £3200 between us in total not "
                  "including flights we're flying from Gatwick wine tasting a sunset boat trip and a nice dinner on the Saturday "
                  "night Amy is vegan and everyone bring something pink for Saturday",
    },
    {
        "id": "S5",
        "title": "Stag, Newcastle, Android: short, slang ('Toon game'), budget per head",
        "key": {"type": "stag", "name": "Jake", "n": 20, "where": ["Newcastle"], "month": "March",
                "hi": 150, "total": False,
                "must": [["football", "match", "toon"], ["pub crawl", "crawl"]]},
        "chat": """03/12/2026, 12:00 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
03/12/2026, 12:01 - Matty: Jake's stag lads 🍺
03/12/2026, 12:02 - Matty: Newcastle sometime in March
03/12/2026, 12:03 - Gaz: Toon game if they're at home ⚽
03/12/2026, 12:05 - Matty: Pub crawl on the quayside obviously
03/12/2026, 12:06 - Woody: How many of us?
03/12/2026, 12:08 - Matty: About 20
03/12/2026, 12:10 - Gaz: Keep it cheap, 150 a head max
03/12/2026, 12:11 - Woody: 👍""",
        "typed": "Jake's stag, about 20 of us, Newcastle sometime in March. Toon game if they're at home, and a pub crawl on the "
                 "quayside. Keep it cheap, £150 a head max.",
        "spoken": "Jake's stag about 20 of us Newcastle sometime in March football if Newcastle are at home and a pub crawl on the "
                  "quayside keep it cheap 150 a head max",
    },
    {
        "id": "S6",
        "title": "Hen, Ibiza or Mallorca, iPhone: destination still a tie, number words",
        "key": {"type": "hen", "name": "Chloe", "n": 12, "where": ["Ibiza", "Mallorca", "Majorca"], "undecided": True,
                "month": "July", "nights": 3, "hi": 600, "total": False, "incl": True, "from": "Birmingham",
                "must": [["beach club"]], "stay": ["villa"], "diet": ["coeliac", "gluten"]},  # v201 change 4 (25 Dec): a villa is the stay, not a must-do
        "chat": f"""[01/12/2026, 21:05:33] Chloe's Hen 🌴: {LRM}Messages and calls are end-to-end encrypted. No one outside of this chat, not even WhatsApp, can read or listen to them.
[01/12/2026, 21:06:10] Gemma: Chloe's hen!!! Somewhere hot in July ☀️
[01/12/2026, 21:06:58] Gemma: Ibiza or Mallorca? Vote below
[01/12/2026, 21:07:12] Gemma: {LRM}POLL:
{LRM}Ibiza or Mallorca?
{LRM}OPTION: Ibiza (4 votes)
{LRM}OPTION: Mallorca (4 votes)
[01/12/2026, 21:10:40] Rach: Villa with a pool please 🙏
[01/12/2026, 21:11:22] Gemma: 3 nights, 12 of us, £600 each including flights from Birmingham
[01/12/2026, 21:13:05] Sian: Beach club day for sure
[01/12/2026, 21:14:41] Nat: I'm coeliac so need to be careful with food x
[01/12/2026, 21:20:19] Gemma: Still need to decide Ibiza or Mallorca, tie at the moment 🙈""",
        "typed": "Chloe's hen do, 12 of us, somewhere hot in July, Ibiza or Mallorca (not decided yet). 3 nights, £600 each including "
                 "flights from Birmingham. Villa with a pool and a beach club day. One coeliac.",
        "spoken": "Chloe's hen do twelve of us somewhere hot in July Ibiza or Mallorca we haven't decided three nights about six "
                  "hundred each including flights from Birmingham villa with a pool and a beach club day and Nat is coeliac",
    },
    {
        "id": "S7",
        "title": "Stag, Benidorm (Samuel's phone test, 15 Dec 14:06): 'Also a strip club.' on its own, a named boat trip, no budget",
        "key": {"type": "stag", "name": None, "n": None, "where": ["Benidorm"], "month": "August", "nights": 2,
                "hi": None, "total": False,
                "must": [["paintball"], ["benidorm island"], ["dinner"], ["strip"]], "not_must": ["private"]},  # 22 Dec: the strip club covers the night out (B192)
        "chat": """15/12/2026, 14:00 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
15/12/2026, 14:01 - Sam Baker: Stag do in Benidorm, in August, 2 nights
15/12/2026, 14:02 - Sam Baker: We want an active weekend: paintball and boat trip to Benidorm Island, plus a good dinner and a night out
15/12/2026, 14:03 - Sam Baker: Also a strip club""",
        "typed": "Stag do in Benidorm, in August, 2 nights. We want an active weekend: paintball and boat trip to Benidorm Island, "
                 "plus a good dinner and a night out. Also a strip club.",
        "spoken": "stag do in Benidorm in August 2 nights we want an active weekend paintball and boat trip to Benidorm Island "
                  "plus a good dinner and a night out. Also a strip club",
    },
    {
        "id": "S8",
        "title": "Stag, Marbella (Samuel's phone test, 15 Dec 14:45): 'Also' on its own is never a must-do; a raunchy show; a good dinner",
        "key": {"type": "stag", "name": None, "n": None, "where": ["Marbella"], "month": "July", "nights": 3,
                "hi": None, "total": False,
                "must": [["boat party"], ["dinner"], ["night out"], ["raunchy", "adult"]], "not_must": ["also"]},
        "chat": """15/12/2026, 14:40 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
15/12/2026, 14:41 - Sam Baker: Stag do in Marbella in July, 3 nights
15/12/2026, 14:42 - Sam Baker: Boat party, a good dinner and a night out
15/12/2026, 14:43 - Sam Baker: Also, a raunchy show""",
        "typed": "Stag do in Marbella in July, 3 nights. Boat party, a good dinner and a night out. Also, a raunchy show.",
        "spoken": "stag do in Marbella in July 3 nights. Boat party, a good dinner and a night out. Also a raunchy show as well",
    },
    {
        "id": "S9",
        "title": "Stag, Prague (testing chat, 15 Dec 15:40): things to bring are never must-dos",
        "key": {"type": "stag", "name": None, "n": None, "where": ["Prague"], "month": "May", "nights": 2,
                "hi": None, "total": False,
                "must": [["kart"]], "not_must": ["passport", "fancy", "charger", "euro"], "notes": ["passport"]},
        "chat": """15/12/2026, 15:30 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
15/12/2026, 15:31 - Sam Baker: Stag do in Prague in May, 2 nights, go karting
15/12/2026, 15:32 - Sam Baker: Please bring your passport and a fancy-dress outfit
15/12/2026, 15:33 - Sam Baker: Don't forget euros and a phone charger""",
        "typed": "Stag do in Prague in May, 2 nights, go karting. Please bring your passport and a fancy-dress outfit. Don't forget euros and a phone charger.",
        "spoken": "stag do in Prague in May 2 nights go karting. Please bring your passport and a fancy dress outfit. Don't forget euros and a phone charger",
    },    {
        "id": "S10",
        "title": "Hen, Edinburgh (v122 end-to-end test, B53): 'a nice dinner' at the end of a list keeps its word, so Dinner out is picked without asking",
        "key": {"type": "hen", "name": None, "n": None, "where": ["Edinburgh"], "month": "March", "nights": 2,
                "hi": None, "total": False,
                "must": [["cocktail"], ["ghost"], ["nice dinner"]]},
        "chat": """15/12/2026, 17:30 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
15/12/2026, 17:31 - Sam Baker: Hen do in Edinburgh in March, 2 nights
15/12/2026, 17:32 - Sam Baker: Cocktail class, a ghost tour and a nice dinner""",
        "typed": "Hen do in Edinburgh in March, 2 nights. Cocktail class, a ghost tour and a nice dinner.",
        "spoken": "hen do in Edinburgh in March 2 nights. Cocktail class, a ghost tour and a nice dinner",
    },
    {
        "id": "S11",
        "title": "Stag, Bristol (v125 end-to-end test, B66): 'just me and him' is two people, never a must-do",
        "key": {"type": "stag", "name": "Lewis", "n": 2, "where": ["Bristol"], "month": "June", "nights": 1,
                "hi": 150, "total": False,
                "must": [["kart"], ["curry"]]},
        "chat": """15/12/2026, 19:20 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
15/12/2026, 19:21 - Sam Baker: Stag do for Lewis in Bristol, just me and him, June, 1 night, £150 each
15/12/2026, 19:22 - Sam Baker: Go karting and a curry""",
        "typed": "Stag do for Lewis in Bristol, just me and him, June, 1 night, £150 each. Go karting and a curry.",
        "spoken": "stag do for Lewis in Bristol just me and him June 1 night £150 each. Go karting and a curry",
    },
    {
        "id": "S12",
        "title": "Stag, York (B66): 'me, Dan and Tom' is three people, and no names become must-dos",
        "key": {"type": "stag", "name": None, "n": 3, "where": ["York"], "month": "May", "nights": 2,
                "hi": None, "total": False,
                "must": [["brewery", "beer"], ["darts"]]},
        "chat": """15/12/2026, 19:25 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
15/12/2026, 19:26 - Sam Baker: Stag in York in May, me, Dan and Tom, 2 nights
15/12/2026, 19:27 - Sam Baker: Brewery tour and darts""",
        "typed": "Stag in York in May, me, Dan and Tom, 2 nights. Brewery tour and darts.",
        "spoken": "stag in York in May me Dan and Tom 2 nights. Brewery tour and darts",
    },
    {
        "id": "S13",
        "title": "Hen, Ibiza (v129 re-check, B86): a superclub night and a pool party, never a villa",
        "key": {"type": "hen", "name": None, "n": 12, "where": ["Ibiza"], "month": "July", "nights": 3,
                "hi": None, "total": False,
                "must": [["boat"], ["superclub"], ["pool party"]]},
        "chat": """15/12/2026, 21:40 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
15/12/2026, 21:41 - Sam Baker: Hen do in Ibiza in July, 3 nights, 12 of us
15/12/2026, 21:42 - Sam Baker: Boat party, a superclub night and a pool party""",
        "typed": "Hen do in Ibiza in July, 3 nights, 12 of us. Boat party, a superclub night and a pool party.",
        "spoken": "hen do in Ibiza in July 3 nights 12 of us. Boat party a superclub night and a pool party",
    },
    {
        "id": "S14",
        "title": "Hen, Playa d'en Bossa (B87, B89): the whole place name, and the name after it",
        "key": {"type": "hen", "name": "Gemma", "n": 10, "where": ["Playa d'en Bossa"], "month": "August", "nights": 3,
                "hi": None, "total": False, "must": [["night out"]]},
        "chat": """15/12/2026, 21:43 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
15/12/2026, 21:44 - Sam Baker: Hen do in Playa d'en Bossa for Gemma, August, 3 nights, 10 of us
15/12/2026, 21:45 - Sam Baker: A big night out""",
        "typed": "Hen do in Playa d'en Bossa for Gemma, August, 3 nights, 10 of us. A big night out.",
        "spoken": "hen do in Playa d'en Bossa for Gemma August 3 nights 10 of us. A big night out",
    },
    {
        "id": "S15",
        "title": "Stag, Prague (B89): 'for Will' is the name",
        "key": {"type": "stag", "name": "Will", "n": 8, "where": ["Prague"], "month": "May", "nights": 2,
                "hi": None, "total": False, "must": [["kart"]]},
        "chat": """15/12/2026, 21:46 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
15/12/2026, 21:47 - Sam Baker: Stag do in Prague for Will, May, 2 nights, 8 of us
15/12/2026, 21:48 - Sam Baker: Go karting""",
        "typed": "Stag do in Prague for Will, May, 2 nights, 8 of us. Go karting.",
        "spoken": "stag do in Prague for Will May 2 nights 8 of us. Go karting",
    },
    {
        "id": "S16",
        "title": "Stag, Silverstone (v155 end-to-end test, B198): 'Grand Prix' is never Granada",
        "key": {"type": "stag", "name": "Ben", "n": 8, "where": ["Silverstone"], "month": "July", "nights": 2,
                "hi": 600, "total": False,
                "must": [["grand prix", "formula 1"]]},
        "chat": """18/12/2026, 10:10 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
18/12/2026, 10:11 - Sam Baker: Stag do for Ben in Silverstone, 8 of us, July, 2 nights, £600 each
18/12/2026, 10:12 - Sam Baker: Watch the British Grand Prix""",
        "typed": "Stag do for Ben in Silverstone, 8 of us, July, 2 nights, £600 each. Watch the British Grand Prix.",
        "spoken": "stag do for Ben in Silverstone 8 of us July 2 nights £600 each. Watch the British Grand Prix",
    },
    {
        "id": "S17",
        "title": "Stag, Silverstone (B198): 'in Silverstone for the Grand Prix' keeps Silverstone",
        "key": {"type": "stag", "name": None, "n": None, "where": ["Silverstone"], "month": "July", "nights": 2,
                "hi": None, "total": False,
                "must": [["grand prix", "formula 1"]]},
        "chat": """18/12/2026, 10:14 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
18/12/2026, 10:15 - Sam Baker: Stag do in Silverstone for the Grand Prix, July, 2 nights""",
        "typed": "Stag do in Silverstone for the Grand Prix, July, 2 nights.",
        "spoken": "stag do in Silverstone for the Grand Prix July 2 nights",
    },
    {
        "id": "S18",
        "title": "Stag, Manchester (B198): a Manchester United match keeps its capitals",
        "key": {"type": "stag", "name": "Tom", "n": 10, "where": ["Manchester"], "month": "March", "nights": 2,
                "hi": 400, "total": False,
                "must": [["manchester united"], ["night out"]]},
        "chat": """18/12/2026, 10:16 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
18/12/2026, 10:17 - Sam Baker: Stag do for Tom in Manchester, 10 of us, March, 2 nights, £400 each
18/12/2026, 10:18 - Sam Baker: A Manchester United match and a night out""",
        "typed": "Stag do for Tom in Manchester, 10 of us, March, 2 nights, £400 each. A Manchester United match and a night out.",
        "spoken": "stag do for Tom in Manchester 10 of us March 2 nights £400 each. A Manchester United match and a night out",
    },
]

# Written after the reader was fixed, and not used to tune it: a fair check of how it copes with new wording.
HELDOUT = [
    {
        "id": "H1",
        "title": "Stag, Amsterdam, Android: someone drops out on cost, ID note",
        "key": {"type": "stag", "name": "Craig", "n": 14, "where": ["Amsterdam"], "month": "May", "nights": 3,
                "hi": 400, "total": False, "incl": True, "from": "London",
                "must": [["canal", "boat"], ["steak", "dinner"]], "notes": ["id"]},
        "chat": """09/11/2026, 19:44 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
09/11/2026, 19:44 - Liam created group "Craig's stag 🇳🇱"
09/11/2026, 19:45 - Liam: Evening gents. Amsterdam for Craig's stag, May bank holiday weekend, Friday to Monday
09/11/2026, 19:46 - Liam: 15 lads at the moment
09/11/2026, 19:50 - Pete: What's the damage?
09/11/2026, 19:52 - Liam: Around 400 quid inc flights, flying out of Stansted
09/11/2026, 19:55 - Tommo: Canal boat with beers on board 🍺
09/11/2026, 19:57 - Pete: Steak dinner Saturday night
09/11/2026, 20:30 - Gav: Sorry lads I'm out, can't afford it this year
09/11/2026, 20:34 - Liam: No worries Gav. 14 then
09/11/2026, 20:36 - Liam: Bring ID, they check at the clubs""",
        "typed": "Craig's stag do in Amsterdam, May bank holiday weekend, Friday to Monday. 14 lads. Around £400 each including flights "
                 "from Stansted. A canal boat with beers and a steak dinner on the Saturday night. Bring ID, they check at the clubs.",
        "spoken": "It's Craig's stag do we're going to Amsterdam over the May bank holiday weekend Friday to Monday there's 14 of us "
                  "budget is around 400 each including flights flying from Stansted we want a canal boat with beers and a steak "
                  "dinner on the Saturday night and tell everyone to bring ID because they check at the clubs",
    },
    {
        "id": "H2",
        "title": "Hen, Edinburgh, iPhone: '8 or 9 of us', 'first weekend in October'",
        "key": {"type": "hen", "name": "Hannah", "n": 9, "where": ["Edinburgh"], "month": "October", "nights": 2,
                "hi": 200, "total": False,
                "must": [["whisky", "whiskey"], ["ghost"], ["dinner"]], "diet": ["vegetarian"], "notes": ["dietary"]},
        "chat": f"""[20/11/2026, 13:02:10] Hannah's Hen 👑: {LRM}Messages and calls are end-to-end encrypted. No one outside of this chat, not even WhatsApp, can read or listen to them.
[20/11/2026, 13:03:01] Kirsty: Edinburgh for Hannah's hen!! First weekend in October, Friday to Sunday 🏴
[20/11/2026, 13:04:12] Kirsty: Should be 8 or 9 of us
[20/11/2026, 13:05:40] Rosie: Whisky tasting 🥃
[20/11/2026, 13:06:02] Amber: A ghost tour would be hilarious
[20/11/2026, 13:07:30] Kirsty: And a nice dinner on the Saturday. £200pp max
[20/11/2026, 13:09:44] Rosie: Two of us are vegetarian btw
[20/11/2026, 13:12:05] Kirsty: Let me know your dietary requirements by the end of the month please""",
        "typed": "Hannah's hen, Edinburgh, first weekend in October, Friday to Sunday. 8 or 9 of us. £200pp max. Whisky tasting, a ghost "
                 "tour and a nice dinner on the Saturday. Two vegetarians. Let me know your dietary requirements by the end of the month.",
        "spoken": "Hannah's hen do in Edinburgh the first weekend in October Friday to Sunday there'll be 8 or 9 of us budget 200 each "
                  "max we want whisky tasting a ghost tour and a nice dinner on the Saturday two of us are vegetarian and can everyone "
                  "let me know their dietary requirements by the end of the month",
    },
    {
        "id": "H3",
        "title": "Stag, Dublin: exact weekend, negative ('no strip clubs'), new activities",
        "key": {"type": "stag", "name": "Mark", "n": 18, "where": ["Dublin"], "month": "March", "day": 6, "nights": 2,
                "hi": 300, "total": False, "incl": False, "from": "Liverpool",
                "must": [["guinness", "brewery", "beer"], ["hurling", "match", "sport"]], "not_must": ["strip"]},
        "chat": """05/12/2026, 10:10 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
05/12/2026, 10:10 - Joe created group "Mark's Stag ☘️"
05/12/2026, 10:12 - Joe: Dublin, weekend of the 6th of March, 2 nights
05/12/2026, 10:13 - Joe: About 18 of us
05/12/2026, 10:15 - Ryan: Guinness Storehouse obviously
05/12/2026, 10:16 - Sully: Can we get to a hurling match?
05/12/2026, 10:20 - Joe: 300 each not including flights, we're flying from Liverpool
05/12/2026, 10:22 - Joe: And no strip clubs, Mark's made me promise 😂""",
        "typed": "Mark's stag do, Dublin, weekend of the 6th of March, 2 nights. About 18 of us. £300 each not including flights, flying "
                 "from Liverpool. Guinness Storehouse and a hurling match. No strip clubs.",
        "spoken": "Mark's stag do Dublin the weekend of the 6th of March 2 nights about 18 of us budget is 300 each not including "
                  "flights flying from Liverpool Guinness Storehouse and a hurling match and no strip clubs",
    },
]

# Round 3 (6 Dec, 12:40): five more dos, written before looking at how the reader handles them.
ROUND3 = [
    {
        "id": "R1",
        "title": "Hen, Budapest, Android: the plan as one bulleted message, 'Fri 15th to Mon 18th May'",
        "key": {"type": "hen", "name": "Lucy", "n": 9, "where": ["Budapest"], "month": "May", "day": 15, "nights": 3,
                "hi": 450, "total": False, "incl": True, "from": "London",
                "must": [["bath", "spa", "thermal"], ["crawl", "ruin bar"], ["cruise", "boat"]], "diet": ["vegan"],
                "notes": ["swimwear", "room"]},
        "chat": """22/11/2026, 18:02 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
22/11/2026, 18:02 - Natalie created group "Lucy's Hen 💃 Budapest"
22/11/2026, 18:05 - Natalie: Right ladies, here's the plan so far:
- Budapest 🇭🇺
- Fri 15th to Mon 18th May
- £450pp inc flights from Stansted
- Thermal baths on the Saturday
- Ruin bar crawl Saturday night
- Danube cruise on the Sunday
22/11/2026, 18:07 - Priya: Yesss!! Just reminding everyone I'm vegan 🌱
22/11/2026, 18:09 - Gemma: How many of us is it now?
22/11/2026, 18:10 - Natalie: 9 including Lucy
22/11/2026, 18:12 - Natalie: Bring swimwear for the baths!
22/11/2026, 18:15 - Natalie: Let me know by Sunday if you want to share a room""",
        "typed": "Lucy's hen do in Budapest, Friday 15th to Monday 18th May. 9 of us including Lucy. £450pp including flights from "
                 "Stansted. Thermal baths on the Saturday, a ruin bar crawl on Saturday night and a Danube cruise on the Sunday. "
                 "One vegan. Bring swimwear for the baths. Let me know by Sunday if you want to share a room.",
        "spoken": "OK so it's Lucy's hen do we're going to Budapest Friday the 15th to Monday the 18th of May there's 9 of us including "
                  "Lucy budget's 450 per person including flights from Stansted we want the thermal baths on the Saturday a ruin bar "
                  "crawl on Saturday night and a Danube cruise on Sunday Priya is vegan everyone bring swimwear for the baths and let "
                  "me know by Sunday if you want to share a room",
    },
    {
        "id": "R2",
        "title": "Hen, Bath, iPhone: a place that's also a word, one night, group budget",
        "key": {"type": "hen", "name": "Sarah", "n": 6, "where": ["Bath"], "month": "March", "day": 27, "nights": 1,
                "hi": 1500, "total": True,
                "must": [["spa"], ["afternoon tea"], ["cocktail"]], "diet": ["nut"], "notes": ["1920s"]},
        "chat": f"""[25/11/2026, 20:14:03] Sarah's Hen 🥂: {LRM}Messages and calls are end-to-end encrypted. No one outside of this chat, not even WhatsApp, can read or listen to them.
[25/11/2026, 20:15:22] Jo: Sarah's hen is booked in for Bath!! Saturday 27th March, one night 🛁
[25/11/2026, 20:16:40] Jo: There's 6 of us
[25/11/2026, 20:18:05] Kate: Thermae spa?? 😍
[25/11/2026, 20:18:51] Jo: Yes! Then afternoon tea and cocktails in the evening
[25/11/2026, 20:20:13] Jo: Budget is £1,500 for the whole group
[25/11/2026, 20:22:30] Ellie: FYI I've got a nut allergy
[25/11/2026, 20:25:44] Jo: Dress code Saturday night is 1920s 💃
[25/11/2026, 20:27:10] Kate: I'll bring bath bombs for everyone""",
        "typed": "Sarah's hen do in Bath, Saturday 27th March, one night. 6 of us. Budget £1,500 for the whole group. Thermae spa, "
                 "afternoon tea and cocktails in the evening. One nut allergy. Dress code on Saturday night is 1920s.",
        "spoken": "It's Sarah's hen do in Bath on Saturday the 27th of March just one night there's 6 of us budget is £1500 for the "
                  "whole group we want the Thermae spa afternoon tea and cocktails in the evening Ellie has a nut allergy and the "
                  "dress code on Saturday night is 1920s",
    },
    {
        "id": "R3",
        "title": "Stag, Albufeira, US-format iPhone export: 12-hour times, a 'no', halal, t-shirt sizes",
        "key": {"type": "stag", "name": "Ben", "n": 16, "where": ["Albufeira"], "month": "August", "day": 20, "nights": 4,
                "hi": 500, "total": False, "incl": True, "from": "Newcastle",
                "must": [["golf"], ["boat party"], ["quad"]], "not_must": ["strip"], "diet": ["halal"], "notes": ["t-shirt"]},
        "chat": f"""[11/20/26, 7:45:12 PM] Ben's Stag ⛳: {LRM}Messages and calls are end-to-end encrypted. No one outside of this chat, not even WhatsApp, can read or listen to them.
[11/20/26, 7:46:01 PM] Robbo: Lads, Ben's stag. Albufeira, 20th-24th August
[11/20/26, 7:46:30 PM] Robbo: 16 of us confirmed
[11/20/26, 7:48:12 PM] Deano: Golf on the first day ⛳
[11/20/26, 7:49:55 PM] Robbo: Boat party and quad biking too
[11/20/26, 7:52:10 PM] Robbo: No strip clubs, his missus will kill him 😂
[11/20/26, 7:55:42 PM] Robbo: Budget £500 all in, flying from Newcastle
[11/20/26, 7:58:03 PM] Faz: Just so you know I eat halal
[11/20/26, 8:02:17 PM] Robbo: Can everyone tell me their t-shirt size by Friday?""",
        "typed": "Ben's stag do, Albufeira, 20th to 24th August, 16 lads. £500 each all in, flying from Newcastle. Golf on the first "
                 "day, a boat party and quad biking. No strip clubs. One lad eats halal. Can everyone tell me their t-shirt size by Friday?",
        "spoken": "Ben's stag do Albufeira from the 20th to the 24th of August 16 of us budget is 500 each all in flying from Newcastle "
                  "golf on the first day a boat party and quad biking no strip clubs one of the lads eats halal and can everyone tell "
                  "me their t-shirt size by Friday",
    },
    {
        "id": "R4",
        "title": "Stag, Porto, Android: changes of mind on place, numbers and budget; edited message, location",
        "key": {"type": "stag", "name": "Harry", "n": 12, "where": ["Porto"], "month": "September", "nights": 3,
                "hi": 350, "total": False, "incl": False, "from": "Bristol",
                "must": [["port"], ["kart"]]},
        "chat": """01/12/2026, 09:30 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
01/12/2026, 09:30 - Callum created group "Harry's Stag 🍷"
01/12/2026, 09:31 - Callum: Harry's stag lads. Thinking Lisbon in September?
01/12/2026, 09:35 - Jordan: Porto is better for a stag, cheaper beer
01/12/2026, 09:40 - Callum: Fair. Porto it is
01/12/2026, 09:41 - Callum: About 10 of us, Thursday to Sunday
01/12/2026, 09:45 - Mike: Port tasting has to happen 🍷
01/12/2026, 09:47 - Josh: And go karting
01/12/2026, 09:50 - Callum: 300 each?
01/12/2026, 09:52 - Jordan: Make it £350 each to be safe <This message was edited>
01/12/2026, 10:05 - Callum: Actually 12, Mike and Josh are in
01/12/2026, 10:06 - Callum: location: https://maps.google.com/?q=41.1496,-8.6109
01/12/2026, 10:08 - Callum: Flights from Bristol, not included in the 350
01/12/2026, 10:10 - Jordan: <Media omitted>""",
        "typed": "Harry's stag do, Porto in September, Thursday to Sunday. 12 of us. £350 each, flights from Bristol not included. "
                 "Port tasting and go karting.",
        "spoken": "Harry's stag do we were thinking Lisbon but actually Porto in September Thursday to Sunday about 10 no 12 of us "
                  "budget 300 actually make it 350 each flights from Bristol not included port tasting and go karting",
    },
    {
        "id": "R5",
        "title": "Hen, Newquay, Android 12-hour times: 'a dozen', travel not included, surf and life drawing",
        "key": {"type": "hen", "name": "Megan", "n": 12, "where": ["Newquay"], "month": "July", "nights": 2,
                "hi": 200, "total": False,
                "must": [["surf"], ["drawing"], ["bbq", "barbecue"]], "diet": ["dairy"], "notes": ["wetsuit", "drive"]},
        "chat": """18/11/2026, 1:15 pm - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. Learn more.
18/11/2026, 1:15 pm - Abi created group "Megan's Hen 🌊"
18/11/2026, 1:16 pm - Abi: Hiya! Megan's hen do, Newquay, first weekend of July 🏄‍♀️
18/11/2026, 1:17 pm - Abi: A dozen of us so far
18/11/2026, 1:19 pm - Zoe: Surf lesson!!
18/11/2026, 1:20 pm - Abi: Yes and a life drawing class, she'll die 😂
18/11/2026, 1:22 pm - Lou: Beach BBQ on the Saturday night?
18/11/2026, 1:25 pm - Abi: £200 a head, not including travel
18/11/2026, 1:27 pm - Lou: I'm dairy free btw
18/11/2026, 1:30 pm - Abi: Bring a wetsuit if you have one
18/11/2026, 1:32 pm - Abi: Who can drive? Let me know so we can sort lifts""",
        "typed": "Megan's hen do in Newquay, first weekend of July. A dozen of us. £200 a head, not including travel. Surf lesson, "
                 "life drawing class and a beach BBQ on the Saturday night. One dairy free. Bring a wetsuit if you have one. "
                 "Who can drive? Let me know so we can sort lifts.",
        "spoken": "Megan's hen do in Newquay the first weekend of July about a dozen of us 200 a head not including travel we want a "
                  "surf lesson a life drawing class and a beach barbecue on the Saturday night Lou is dairy free tell everyone to "
                  "bring a wetsuit if they have one and let me know who can drive so we can sort lifts",
    },
]
