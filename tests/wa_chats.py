"""25 WhatsApp group chats for testing the chat upload and the brief reading (15 Dec 2026, testing chat).
Each chat has the expected brief, written before any reader was run. Copied from "claude/WhatsApp chat test - 15 Dec.md";
W26 (added by the build chat for B92/B97) is W07's details inside a 520-message chat.
expected keys: type (stag/hen/sten), name, n (people incl. organiser and guest of honour), where, month, nights,
budget (per person £), incl (True: budget includes flights; False: before flights; None: not said),
from (flying from, or None), musts (keywords that must appear among the must-dos), bring (keywords), never (words that
must NOT be must-dos), notes."""
import random
from datetime import datetime, timedelta

FILLER = [
    "Anyone watching the darts tonight?", "😂😂😂", "<Media omitted>", "Who's got the Netflix login again", "Lol",
    "Did anyone see the state of the M6 this morning", "Happy birthday Jonno!! 🍻", "Cheers lads", "Can't believe that penalty",
    "Proper robbery that was", "Anyone fancy 5-a-side Thursday?", "I'm in for Thursday", "Can't, got parents evening",
    "This message was deleted", "Kids are off school all next week, send help", "image omitted", "Haha class",
    "What time's kick off Saturday?", "3pm I think", "Who's driving to the match?", "I'll drive if someone gets the petrol",
    "Did you see Gav's new car 👀", "Mid life crisis in motion", "Absolute weapon", "My boiler's packed in again",
    "Get a man in mate", "Sticker omitted", "Morning all", "Is the pub quiz on this week?", "Yeah 8pm usual place",
    "We need a better team name", "Quiz Team Aguilera", "Ha that's been done", "Anyone got a ladder I can borrow?",
    "Mine's in the shed, come grab it", "Legend", "Black Friday deals are a con", "Just bought a telly anyway",
    "Secret Santa limit £20 yeah?", "£20 is fine", "Who's got who", "Not saying", "<Media omitted>",
    "Weather's grim today", "Christmas jumpers at work Friday 🎄", "Mine lights up", "Course it does",
    "Missed voice call", "Can someone send me the photos from Saturday", "Will do when I'm home", "audio omitted",
    "The new series is class", "No spoilers please", "Gutted for him", "Anyone know a good plumber?", "Try Dave's brother",
    "Training's moved to 7", "Nice one", "Train strike Monday again", "Working from home then 😎",
]
FILLER_HEN = [
    "Has anyone seen Love Island?", "😂😂", "<Media omitted>", "Omg that dress 😍", "Where's it from?", "Zara I think",
    "Kids have chickenpox, pray for me", "Sending wine 🍷", "Happy birthday Lou!! 🎂", "Thank you girlies xx",
    "This message was deleted", "Anyone free for coffee Tuesday?", "Can do Weds?", "Weds works", "image omitted",
    "Did you see the state of the car park at Tesco", "Nightmare", "Book club this month is the one with the lighthouse",
    "Haven't started it 🙈", "Same", "Christmas nails booked 💅", "Pics please", "Secret Santa £15?", "Yes £15",
    "Missed voice call", "Can someone send me the photos from the wedding", "Will do", "Weather is vile",
    "Who's doing the school run Friday?", "I can", "Love you x", "Rob's snoring is getting worse", "Earplugs hun",
    "My mum's coming to stay for a week help", "Stay strong", "Sticker omitted", "Has anyone tried the new Thai place?",
    "It's lush", "Morning ladies ☀️", "Bake sale Friday, I've done 24 cupcakes", "Overachiever", "audio omitted",
]


def stamp(dt, fmt):
    if fmt == 'ios':
        return dt.strftime('[%d/%m/%Y, %H:%M:%S] ')
    if fmt == 'android12':
        h = dt.hour % 12 or 12
        return dt.strftime('%d/%m/%Y, ') + f"{h}:{dt.minute:02d} {'am' if dt.hour < 12 else 'pm'} - "
    return dt.strftime('%d/%m/%Y, %H:%M - ')


def build(msgs, fmt='ios', start='2026-11-02 19:00', group=None, filler=0, filler_at=None, hen=False, seed=1):
    """msgs: list of (who, text). filler: number of noise messages; filler_at: list of indexes in msgs before which
    to spread filler (default: spread evenly through the chat)."""
    rnd = random.Random(seed)
    people = ['Dan', 'Lee', 'Matt', 'Raj', 'Kai', 'Ollie', 'Finn', 'Jack'] if not hen else ['Sophie', 'Gemma', 'Lou', 'Priya', 'Hannah', 'Megan', 'Jess', 'Amy']
    pool = FILLER_HEN if hen else FILLER
    dt = datetime.strptime(start, '%Y-%m-%d %H:%M')
    out = []
    if group:
        out.append(stamp(dt, fmt) + (f'{msgs[0][0]}: ' if fmt != 'ios' else '') + f'Messages and calls are end-to-end encrypted. No one outside of this chat, not even WhatsApp, can read or listen to them.' if fmt != 'ios' else stamp(dt, fmt) + f'{group}: Messages and calls are end-to-end encrypted. No one outside of this chat, not even WhatsApp, can read or listen to them.')
        out.append(stamp(dt, fmt) + f'{msgs[0][0]} created group "{group}"' if fmt == 'ios' else stamp(dt, fmt) + f'{msgs[0][0]} created group "{group}"')
    slots = filler_at if filler_at is not None else list(range(0, len(msgs) + 1))
    per = {}
    for i in range(filler):
        k = slots[i % len(slots)] if filler_at is not None else rnd.choice(slots)
        per[k] = per.get(k, 0) + 1
    for i in range(len(msgs) + 1):
        for _ in range(per.get(i, 0)):
            dt += timedelta(minutes=rnd.randint(3, 400))
            out.append(stamp(dt, fmt) + f'{rnd.choice(people)}: {rnd.choice(pool)}')
        if i < len(msgs):
            who, text = msgs[i]
            dt += timedelta(minutes=rnd.randint(1, 30))
            lines = text.split('\n')
            out.append(stamp(dt, fmt) + f'{who}: {lines[0]}')
            out.extend(lines[1:])
    return '\n'.join(out)


CHATS = []


def add(cid, title, chat, exp):
    CHATS.append({'id': cid, 'title': title, 'chat': chat, 'exp': exp})


add('W01', 'Clear: Krakow stag, iPhone export', build([
    ('Dan', "Right lads, Tom's stag. I've had a look and Krakow looks the one"),
    ('Dan', "12 of us including Tom, 3 nights in May, Friday to Monday"),
    ('Lee', "How much we talking?"),
    ('Dan', "About £400 each including flights from Manchester"),
    ('Matt', "Sound. Go karting has to happen"),
    ('Raj', "And shooting, the proper guns place"),
    ('Dan', "Yep karting, shooting and a big night out on the Saturday"),
    ('Dan', "Everyone needs their passport obviously"),
], group="Tom's Stag 🍻"), dict(type='stag', name='Tom', n=12, where='Krakow', month='May', nights=3, budget=400, incl=True, frm='Manchester',
                                musts=['kart', 'shoot', 'night'], bring=['passport'], never=[]))

add('W02', 'Clear: Marbella hen, Android export', build([
    ('Gemma', "Hi girls!! So Becky's hen 🥂 we're going to Marbella!"),
    ('Gemma', "Thursday to Sunday in June, so 3 nights"),
    ('Gemma', "There's 10 of us and it's £550 each including flights from Bristol"),
    ('Lou', "Yesss! Beach club please"),
    ('Priya', "Boat party!!"),
    ('Gemma', "Beach club, boat party and a cocktail class, all booked in my head 😂"),
    ('Gemma', "Everyone in white on the Saturday so bring something white"),
], fmt='android', hen=True), dict(type='hen', name='Becky', n=10, where='Marbella', month='June', nights=3, budget=550, incl=True, frm='Bristol',
                                 musts=['beach club', 'boat', 'cocktail'], bring=['white'], never=[]))

add('W03', 'Clear: Newcastle stag, UK', build([
    ('Lee', "Josh's stag. Newcastle, 2 nights in March"),
    ('Lee', "14 of us, £250 each"),
    ('Matt', "Paintballing?"),
    ('Lee', "Paintball Saturday morning, then a Toon night out, curry on the Friday"),
    ('Kai', "Fancy dress?"),
    ('Lee', "Yes fancy dress Saturday night, sort your costumes"),
]), dict(type='stag', name='Josh', n=14, where='Newcastle', month='March', nights=2, budget=250, incl=None, frm=None,
         musts=['paint', 'night', 'curry'], bring=['fancy dress', 'costume'], never=[]))

add('W04', 'Clear: Bath hen with a "no"', build([
    ('Hannah', "Sophie's hen plans! Bath, April, 2 nights"),
    ('Hannah', "8 of us, budget £300 each"),
    ('Megan', "Spa please 🙏"),
    ('Hannah', "Spa day at Thermae, afternoon tea and a cocktail class"),
    ('Hannah', "And NO strippers, her mum is coming 😂"),
], hen=True), dict(type='hen', name='Sophie', n=8, where='Bath', month='April', nights=2, budget=300, incl=None, frm=None,
                   musts=['spa', 'afternoon tea', 'cocktail'], bring=[], never=['strip']))

add('W05', 'Poll decides the place', build([
    ('Finn', "Ollie's stag, where are we going?"),
    ('Finn', "POLL:\nWhere for Ollie's stag?\nOPTION: Krakow (5 votes)\nOPTION: Budapest (3 votes)\nOPTION: Prague (2 votes)"),
    ('Finn', "Krakow it is then. 10 of us, 3 nights in September"),
    ('Jack', "Budget?"),
    ('Finn', "£350 each, flights on top. Flying from London"),
    ('Jack', "Shooting, go karting and a steak dinner"),
    ('Finn', "Agreed"),
]), dict(type='stag', name='Ollie', n=10, where='Krakow', month='September', nights=3, budget=350, incl=False, frm='London',
         musts=['shoot', 'kart', 'steak'], bring=[], never=['budapest', 'prague']))

add('W06', 'Changes its mind: Prague then Budapest, 12 then 10', build([
    ('Jess', "Laura's hen!! Thinking Prague, August, 3 nights"),
    ('Jess', "12 of us so far"),
    ('Amy', "Prague's meant to be good"),
    ('Jess', "Change of plan, flights to Prague are mad. Budapest it is"),
    ('Megan', "Love Budapest! The thermal baths!"),
    ('Jess', "Sadly Lou and Priya can't make it so it's 10 of us now"),
    ('Jess', "£450 each including flights from Stansted"),
    ('Amy', "Spa party at the baths, ruin bars and a boat party on the Danube"),
], hen=True), dict(type='hen', name='Laura', n=10, where='Budapest', month='August', nights=3, budget=450, incl=True, frm='Stansted',
                   musts=['bath', 'ruin', 'boat'], bring=[], never=['prague']))

add('W07', 'Long and noisy: Benidorm stag, details in the middle', build([
    ('Raj', "Big Dave's stag lads. Benidorm it is"),
    ('Raj', "July, 3 nights, there's 16 of us"),
    ('Raj', "£300 each spending money, flights not included, we're flying from Birmingham"),
    ('Ollie', "Fancy dress on the Saturday has to happen, it's Benidorm"),
    ('Raj', "Fancy dress Saturday, a bar crawl and the Benidorm Palace show"),
], filler=180, filler_at=[0, 0, 0, 0, 1, 2, 3, 4, 5, 5, 5, 5, 5, 5, 5, 5], seed=7), dict(type='stag', name='Dave', n=16, where='Benidorm', month='July', nights=3, budget=300, incl=False, frm='Birmingham',
                                                                                     musts=['fancy dress', 'bar crawl', 'show'], bring=['fancy dress'], never=[]))

add('W08', 'Long and noisy: Edinburgh hen, details in the middle', build([
    ('Lou', "Ok Kate's hen!! Edinburgh in October, 2 nights"),
    ('Lou', "9 of us, £200 each"),
    ('Gemma', "Gin tasting!"),
    ('Lou', "Gin tasting, a ghost tour and drag brunch on the Sunday"),
], filler=200, filler_at=[0, 0, 0, 1, 2, 3, 4, 4, 4, 4, 4, 4, 4], hen=True, seed=8), dict(type='hen', name='Kate', n=9, where='Edinburgh', month='October', nights=2, budget=200, incl=None, frm=None,
                                                                                     musts=['gin', 'ghost', 'drag'], bring=[], never=[]))

add('W09', 'Android, voice notes and media: Bournemouth stag', build([
    ('Kai', "Rich's stag. Bournemouth 2 nights in August"),
    ('Kai', "<Media omitted>"),
    ('Kai', "8 of us, about £200 each"),
    ('Matt', "Missed voice call"),
    ('Matt', "Jet skis!!"),
    ('Kai', "Jet skiing Saturday and a pub crawl, beach in the day"),
], fmt='android', filler=20, seed=9), dict(type='stag', name='Rich', n=8, where='Bournemouth', month='August', nights=2, budget=200, incl=None, frm=None,
                                         musts=['jet ski', 'pub crawl'], bring=[], never=[]))

add('W10', 'Very little detail: "somewhere hot"', build([
    ('Jack', "Sam's stag. Somewhere hot in June"),
    ('Jack', "About 10 of us I reckon"),
    ('Finn', "Pool party and a boat"),
    ('Jack', "Need to sort a budget"),
]), dict(type='stag', name='Sam', n=10, where=None, month='June', nights=None, budget=None, incl=None, frm=None,
         musts=['pool', 'boat'], bring=[], never=[]))

add('W11', 'Total budget for the group: Liverpool hen', build([
    ('Megan', "Amy's hen in Liverpool!"),
    ('Megan', "November, 2 nights, 12 of us"),
    ('Megan', "We've got £3000 in total for the whole group"),
    ('Jess', "Bottomless brunch please"),
    ('Megan', "Bottomless brunch, karaoke and a Beatles tour for a laugh"),
], hen=True), dict(type='hen', name='Amy', n=12, where='Liverpool', month='November', nights=2, budget=250, incl=None, frm=None,
                   musts=['brunch', 'karaoke', 'beatles'], bring=[], never=[]))

add('W12', 'Who is it for? Jack\'s stag, Harry organising', build([
    ('Harry', "Lads, I'm organising Jack's stag, not mine 😂"),
    ('Harry', "Dublin, February, 3 nights. 10 of us"),
    ('Harry', "£350 each including flights from Leeds Bradford"),
    ('Lee', "Six Nations match?"),
    ('Harry', "Ireland v England is on that weekend, we're going. Plus the Guinness Storehouse and Temple Bar"),
]), dict(type='stag', name='Jack', n=10, where='Dublin', month='February', nights=3, budget=350, incl=True, frm='Leeds',
         musts=['rugby', 'guinness', 'temple bar'], bring=[], never=[]))

add('W13', 'Slang: Gaz\'s Magaluf stag', build([
    ('Dan', "Gaz's stag. Magaluf. 20 lads. August. 4 nights. £500 all in"),
    ('Lee', "BCM!!"),
    ('Dan', "Boat party, foam party at BCM and the strip"),
    ('Dan', "Bring passports and the matching t-shirts I'm ordering"),
]), dict(type='stag', name='Gaz', n=20, where='Magaluf', month='August', nights=4, budget=500, incl=True, frm=None,
         musts=['boat', 'foam'], bring=['passport', 't-shirt'], never=[]))

add('W14', 'An exact date: Brighton hen', build([
    ('Priya', "Hen do for Priya!! Wait that's me 🙈 Ok it's my sister Anjali's hen"),
    ('Priya', "Brighton, weekend of Saturday 15 May, 2 nights"),
    ('Priya', "11 of us, £180 each"),
    ('Hannah', "Drag show!"),
    ('Priya', "Drag show, cocktail class and the beach"),
], hen=True), dict(type='hen', name='Anjali', n=11, where='Brighton', month='May', nights=2, budget=180, incl=None, frm=None,
                   musts=['drag', 'cocktail'], bring=[], never=[]))

add('W15', 'Joint sten do: Lisbon', build([
    ('Ben', "Joint sten do for me and Chloe! Lisbon in September"),
    ('Ben', "3 nights, 14 of us, £500 each including flights from Gatwick"),
    ('Chloe', "Surf lesson, a sunset boat and a night out in Bairro Alto"),
]), dict(type='sten', name='Ben', n=14, where='Lisbon', month='September', nights=3, budget=500, incl=True, frm='Gatwick',
         musts=['surf', 'boat', 'night'], bring=[], never=[]))

add('W16', 'Counting heads and a cannabis "no"', build([
    ('Matt', "Tom's stag, Amsterdam, early December, 2 nights"),
    ('Matt', "So far: me, Dan, Lee, Raj, Kai, Ben, Ollie and Finn, plus Tom. 9 of us"),
    ('Matt', "£400 each including flights"),
    ('Raj', "Coffeeshop?"),
    ('Matt', "No coffeeshops lads, Tom's not into it. Canal boat, bike tour and a night out"),
]), dict(type='stag', name='Tom', n=9, where='Amsterdam', month='December', nights=2, budget=400, incl=True, frm=None,
         musts=['canal', 'bike', 'night'], bring=[], never=['coffee', 'cannabis', 'weed']))

add('W17', 'Budget changes, and the Sunset Strip: Sant Antoni hen', build([
    ('Amy', "Jess's hen!! San Antonio in Ibiza, June, 3 nights, 10 of us"),
    ('Amy', "Budget £300 each plus flights?"),
    ('Megan', "Can we push to £400? Ibiza's dear"),
    ('Amy', "Fine, £400 max, flights on top"),
    ('Megan', "Sunset Strip for Café del Mar, a boat party and Ibiza Rocks pool party"),
], hen=True), dict(type='hen', name='Jess', n=10, where='San Antonio', month='June', nights=3, budget=400, incl=False, frm=None,
                   musts=['sunset', 'boat', 'pool'], bring=[], never=['strip club', 'gentlemen']))

add('W18', 'Mostly Christmas chat, stag in 3 lines', build([
    ('Lee', "Lee's stag is sorted btw. Bristol, March, 2 nights"),
    ('Lee', "About 10 of us, £200 each"),
    ('Lee', "Go karting and a curry, that's all I want"),
], filler=60, filler_at=[0, 1, 2, 3, 3, 3], seed=18), dict(type='stag', name='Lee', n=10, where='Bristol', month='March', nights=2, budget=200, incl=None, frm=None,
                                                           musts=['kart', 'curry'], bring=[], never=[]))

add('W19', 'Five-a-side group, stag in passing', build([
    ('Coach', "Training moved to 7 Thursday"),
    ('Ste', "Can't make it lads, sorting my stag"),
    ('Ste', "Leeds, 2 nights in April, 12 of us so far, £250 each"),
    ('Ste', "Want clay pigeon shooting and a brewery tour"),
    ('Coach', "Good lad. Pitch 3 Thursday"),
], filler=40, seed=19), dict(type='stag', name='Ste', n=12, where='Leeds', month='April', nights=2, budget=250, incl=None, frm=None,
                             musts=['clay', 'brewery'], bring=[], never=[]))

add('W20', 'Vague month and words for money: Cardiff hen', build([
    ('Jess', "Megan's hen, Cardiff, after Easter so April"),
    ('Jess', "2 nights, ten of us"),
    ('Jess', "Around two hundred quid each"),
    ('Lou', "Escape room and bottomless brunch!"),
], hen=True), dict(type='hen', name='Megan', n=10, where='Cardiff', month='April', nights=2, budget=200, incl=None, frm=None,
                   musts=['escape', 'brunch'], bring=[], never=[]))

add('W21', 'Numbers in words: Riga stag', build([
    ('Finn', "Connor's stag. Riga. October"),
    ('Finn', "Twelve of us, three nights, four hundred each including flights from Liverpool"),
    ('Jack', "AK47 shooting and a sauna"),
    ('Finn', "Plus a night out obviously"),
]), dict(type='stag', name='Connor', n=12, where='Riga', month='October', nights=3, budget=400, incl=True, frm='Liverpool',
         musts=['shoot', 'sauna', 'night'], bring=[], never=[]))

add('W22', 'Country first, town later: Albufeira hen', build([
    ('Zara', "Zoe's hen, Portugal somewhere?"),
    ('Lou', "Algarve!"),
    ('Zara', "Albufeira then. July, 3 nights, 15 of us"),
    ('Zara', "£600 each including flights from East Midlands"),
    ('Lou', "Boat trip to the caves and a beach club"),
], hen=True), dict(type='hen', name='Zoe', n=15, where='Albufeira', month='July', nights=3, budget=600, incl=True, frm='East Midlands',
                   musts=['cave', 'beach club'], bring=[], never=[]))

add('W23', 'A long multi-line plan: Will\'s stag in Prague', build([
    ('Dan', "Will's stag plan:\nPrague, June, 3 nights\n10 of us\n£400 each plus flights from London\n\nThings to do:\n- beer spa\n- go karting\n- steak night\n- strip club (optional, we'll see)"),
    ('Will', "Looks mega"),
]), dict(type='stag', name='Will', n=10, where='Prague', month='June', nights=3, budget=400, incl=False, frm='London',
         musts=['beer spa', 'kart', 'steak'], bring=[], never=[]))

add('W24', '12-hour Android times, edits and deleted messages: Belfast stag', build([
    ('Lee', "Dan's stag. Belfast, January, 2 nights"),
    ('Lee', "This message was deleted"),
    ('Lee', "8 of us, £250 each <This message was edited>"),
    ('Raj', "Black taxi tour?"),
    ('Lee', "Black taxi tour, Game of Thrones tour and a night out in the Cathedral Quarter"),
], fmt='android12', filler=15, seed=24), dict(type='stag', name='Dan', n=8, where='Belfast', month='January', nights=2, budget=250, incl=None, frm=None,
                                            musts=['taxi', 'thrones', 'night'], bring=[], never=[]))

add('W25', 'Hen with several "no"s: Bristol', build([
    ('Amy', "Hannah's hen. Bristol, May, 2 nights, 10 of us"),
    ('Amy', "£220 each"),
    ('Amy', "No strippers, nothing too wild, her mum's coming"),
    ('Lou', "Spa, cocktail making and a boat trip round the harbour?"),
    ('Amy', "Perfect. Bring swimwear for the spa"),
], hen=True), dict(type='hen', name='Hannah', n=10, where='Bristol', month='May', nights=2, budget=220, incl=None, frm=None,
                   musts=['spa', 'cocktail', 'boat'], bring=['swim'], never=['strip']))

# W26 (build chat, B92): W07's details spread through a 520-message chat, as in the testing chat's length test
add('W26', 'Very long chat (520 messages): Benidorm stag', build([
    ('Raj', "Big Dave's stag lads. Benidorm it is"),
    ('Raj', "July, 3 nights, there's 16 of us"),
    ('Raj', "£300 each spending money, flights not included, we're flying from Birmingham"),
    ('Ollie', "Fancy dress on the Saturday has to happen, it's Benidorm"),
    ('Raj', "Fancy dress Saturday, a bar crawl and the Benidorm Palace show"),
], filler=515, filler_at=[0, 0, 1, 2, 3, 4, 5, 5], seed=26), dict(type='stag', name='Dave', n=16, where='Benidorm', month='July', nights=3, budget=300, incl=False, frm='Birmingham',
                                                                 musts=['fancy dress', 'bar crawl', 'show'], bring=['fancy dress'], never=[]))

if __name__ == '__main__':
    for c in CHATS:
        print(c['id'], c['title'], len(c['chat']), 'chars,', c['chat'].count('\n') + 1, 'lines')
