import random, json, sys, time
R = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else time.time_ns())
UK = ['Newquay','Bournemouth','Brighton','Blackpool','Liverpool','Manchester','Leeds','Newcastle','York','Chester','Cardiff','Swansea','Tenby','Bath','Bristol','Cheltenham','Oxford','Cambridge','Nottingham','Birmingham','Sheffield','Glasgow','Edinburgh','Aberdeen','Inverness','Aviemore','St Andrews','Belfast','Windermere','Keswick','Betws-y-Coed','Bakewell','the Cotswolds','Margate','Whitstable','Norwich','Southampton','Portsmouth','Plymouth','Exeter','Torquay','Leicester','Hull','Durham','Harrogate','Stratford-upon-Avon','London','Llandudno','Scarborough','Whitby','Brixham','Weymouth','Skegness','Stirling','Oban','Derry','Portrush']
ABROAD = ['Dublin','Galway','Cork','Kilkenny','Killarney','Las Vegas','Nashville','New York','Miami','New Orleans','Cancun','Dubai','Marrakech','Cape Town','Split','Hvar','Dubrovnik','Zagreb','Kotor','Tirana','Zante','Kavos','Malia','Sunny Beach','Ayia Napa','Paphos','Bucharest','Sofia','Belgrade','Gdansk','Wroclaw','Poznan','Krakow','Warsaw','Vilnius','Kaunas','Riga','Tallinn','Ljubljana','Lake Bled','Bratislava','Vienna','Salzburg','Innsbruck','Chamonix','Val Thorens','Andorra','Bordeaux','Nice','Marseille','Cannes','Monaco','Florence','Rome','Milan','Lake Garda','Naples','Sorrento','Mykonos','Santorini','Athens','Corfu','Kos','Rhodes','Bodrum','Antalya','Istanbul','Madeira','Porto','Faro','Lagos in Portugal','Albufeira','Lisbon','Seville','Granada','Malaga','Marbella','Puerto Banus','Valencia','Salou','Lloret de Mar','Barcelona','Bilbao','San Sebastian','Palma','Magaluf','Menorca','Ibiza','San Antonio','Gran Canaria','Lanzarote','Fuerteventura','Tenerife','Reykjavik','Copenhagen','Stockholm','Oslo','Helsinki','Amsterdam','Rotterdam','Antwerp','Ghent','Bruges','Cologne','Dusseldorf','Hamburg','Berlin','Munich','Frankfurt','Prague','Brno','Budapest','Valletta','St Julian\'s','Benidorm','Madrid']
MALE = ['Dan','Tom','Rich','Liam','Callum','Ollie','Jake','Mo','Sanjay','Gareth','Kev','Ali','Fraser','Connor','Rhys','Tyler','Hamish','Jonny','Pete','Ade']
FEM = ['Sophie','Jess','Amy','Hannah','Priya','Megan','Chloe','Lauren','Aisha','Kirsty','Gemma','Niamh','Zara','Bethan','Rosie','Ellie','Sian','Leah','Grace','Fran']
MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December']
ACTS = ['paintball','go karting','a boat party','a cocktail class','a spa day','clay pigeon shooting','a brewery tour','an escape room','axe throwing','a comedy night','a bottomless brunch','a beach club','quad biking','a wine tasting','a food tour','white water rafting','a drag brunch','life drawing','a football match','go ape','a gin tasting','karaoke','jet skiing','a surf lesson','golf','bowling','a ghost tour','a burlesque show','a cooking class','a casino night','a sunset cruise','a tuk tuk tour','a catamaran trip','a segway tour','a bike tour','a hike','kayaking','a pottery class','a dance class','a murder mystery','crazy golf','darts','a distillery tour','a hot air balloon','a helicopter ride','skydiving','a shooting range','a sailing day','a dolphin trip','a cave tour','snorkelling','a hammam','a thermal spa','a rooftop bar','a jazz bar','a flamenco show','a beer hall','a vineyard tour','a food market','a horse race','a rugby match','a cricket match','an F1 race','a festival','a stand-up show','a drag show','a silent disco','a pub quiz','a treasure hunt','archery','a bushcraft day','zorbing','a rage room','a mixology masterclass','a chocolate making class','a perfume workshop','a photoshoot','a yoga session']
NIGHT = ['a night out','a big night out','a proper night out','clubbing','a pub crawl','a bar crawl','the best bars','a club night','a messy night out','cocktail bars then a club','a rooftop bar and a club','the local nightlife street','a strip club','live music bars','a gay bar','a karaoke bar then clubbing','a beach party','a foam party','a booze cruise']
EXTRAS = ['One of us is vegetarian.','Two of the group are coeliac.','Someone is pregnant so nothing too wild.','Keep it a surprise from the groom.','The bride wants nothing too cringey.','We have one wheelchair user, so it needs to be accessible.','A couple of us are teetotal.','Most of us are over 50.','We want matching t-shirts.','Fancy dress on the Saturday night.','Half the group are flying from Manchester, the rest from Glasgow.','We\'re driving there.','We\'d like a big house all together if possible.','Hotel is fine, nothing fancy.','We want somewhere with a pool.','Ideally a villa.','Cheap as possible to be honest.','Money is no object.','We\'d love something we\'ll remember forever.','No early starts please.','Keep Sunday chilled, we\'ll be hanging.','Dad is coming too.','We need to be back for work Monday.','Not sure on dates yet.','Has to be a weekend in the school holidays.','Avoid anything with boats, someone gets seasick.','A couple of the lads have never been abroad.','She loves anything Mamma Mia.','He\'s mad into football.','We did Benidorm last year so not there.','Bring your passports!','Everyone bring something white.']
def pick_dest(scope=None):
    s = scope or R.choice(['uk','abroad','abroad'])
    return (R.choice(UK) if s == 'uk' else R.choice(ABROAD)), s
def ex_for(t):
    bad = {'stag': ('bride', 'She '), 'hen': ('groom', 'He\'s', 'lads'), 'sten': ()}[t]
    return [e for e in EXTRAS if not any(b in e for b in bad)]
def brief(cat=None):
    t = R.choice(['stag','stag','hen','hen','sten','birthday-style'])
    if t == 'birthday-style': t = R.choice(['stag','hen'])
    name = R.choice(MALE if t == 'stag' else FEM) if t != 'sten' else f"{R.choice(MALE)} and {R.choice(FEM)}"
    d, sc = pick_dest()
    n = R.choice([2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,18,20,22,25,30])
    nights = R.choice([1,1,2,2,2,3,3,4,5])
    mo = R.choice(MONTHS)
    bud = R.choice([60,80,100,120,150,180,200,250,300,350,400,450,500,600,700,800,1000,1200,1500,2000,2500,'none'])
    acts = R.sample(ACTS, R.choice([0,1,1,2,2,3,4,5,6]))
    night = R.choice(NIGHT + ['', '', ''])
    if cat == 'night': night = R.choice(NIGHT); acts = R.sample(ACTS, R.choice([0,1,2,3]))
    if cat == 'repeat': nights = R.choice([3,4,5]); acts = R.sample(ACTS, R.choice([0,1,2]))
    if cat == 'budget': bud = R.choice([700,800,1000,1200,1500,2000,2500,3000])
    if cat == '2to3': nights = 2; bud = R.choice([800,1000,1200,1500,2000,2500])
    if cat == 'change': acts = R.sample(ACTS, R.choice([2,3,4]))
    things = acts + ([night] if night else [])
    R.shuffle(things)
    if cat == 'night' and night: things.remove(night); things.insert(0, night)
    budtxt = '' if bud == 'none' else R.choice([f'£{bud} each', f'about £{bud} a head', f'budget £{bud}pp', f'max £{bud} each', f'£{bud * n:,} for the whole group' if n > 1 else f'£{bud}'])
    fl = R.choice(['', '', ' including flights', ' not including flights', ' plus flights']) if sc == 'abroad' and budtxt else ''
    style = R.choice(['tiny','short','medium','long','chat','list'])
    if cat in ('budget', '2to3') and style == 'tiny': style = 'short'
    kind = {'stag':'Stag','hen':'Hen','sten':'Sten'}[t]
    lst = ', '.join(things[:-1]) + (' and ' + things[-1] if len(things) > 1 else (things[0] if things else ''))
    if style == 'tiny':
        s = f"{kind} {d} {mo[:3]} {nights}n {n} of us" + (f" {budtxt}" if budtxt and R.random() < .5 else '') + (f", {' and '.join(things[:2])}" if things else '')
    elif style == 'short':
        s = f"{kind} do for {name} in {d}, {n} people, {mo}, {nights} night{'s' if nights > 1 else ''}" + (f", {budtxt}{fl}" if budtxt else '') + (f". {lst[0].upper() + lst[1:]}." if lst else '.')
    elif style == 'list':
        s = f"{kind} do – {name}\nWhere: {d}\nWhen: {mo}, {nights} nights\nWho: {n}\nBudget: {budtxt + fl if budtxt else 'tbc'}\nWants:\n" + '\n'.join(f"- {x}" for x in things) if things else f"{kind} do – {name}\nWhere: {d}\nWhen: {mo}\nWho: {n}\nBudget: {budtxt or 'tbc'}"
    elif style == 'medium':
        s = f"We're planning {name}'s {t} do{'' if t == 'sten' else ''} and thinking {d} in {mo}. There'll be {n} of us for {nights} night{'s' if nights > 1 else ''}. " + (f"Budget: {budtxt}{fl}. " if budtxt else "No real budget yet. ") + (f"We'd like {lst}. " if lst else "Not sure what to do yet. ") + R.choice(ex_for(t))
    elif style == 'long':
        ex = R.sample(ex_for(t), R.choice([2,3,4]))
        s = (f"Hi! So I'm organising {name}'s {t} do and honestly I've no idea where to start. We've been going back and forth but I think we've landed on {d}, probably {mo}. "
             f"It's looking like {n} people at the moment but that could change by a few. We were thinking {nights} night{'s' if nights > 1 else ''}, maybe arriving Friday afternoon. "
             + (f"In terms of money, people have said {budtxt}{fl} is about the limit. " if budtxt else "Money-wise everyone's different so let's see. ")
             + (f"Things people have mentioned: {lst}. " if lst else "Nobody's suggested anything yet so open to ideas. ")
             + ' '.join(ex) + " Thanks!")
    else:
        ppl = R.sample(MALE + FEM, 4)
        lines = [f"{ppl[0]}: right who's in for {name}'s {t} do", f"{ppl[1]}: me!! where we thinking", f"{ppl[0]}: {d}? {mo}", f"{ppl[2]}: {nights} night{'s' if nights > 1 else ''} or is that too much", f"{ppl[3]}: {nights} is fine"]
        if budtxt: lines.append(f"{ppl[1]}: can we keep it to {budtxt}{fl}")
        for x in things: lines.append(f"{R.choice(ppl)}: {R.choice(['defo','we have to do','what about','ooh','i want'])} {x}")
        lines.append(f"{ppl[0]}: ok so {n} of us then")
        if R.random() < .5: lines.append(f"{R.choice(ppl)}: {R.choice(ex_for(t))}")
        s = '\n'.join(lines)
    return {'brief': s, 'dest': d, 'style': style, 'nights': nights}
if __name__ == '__main__':
    out = []
    for cat, pre in [('night','nx'),('repeat','rp'),('change','ch'),('budget','bu'),('2to3','tt')]:
        for i in range(1, 6):
            b = brief(cat); b.update(id=f"{pre}{i}", cat=cat); out.append(b)
    print(json.dumps(out, ensure_ascii=False, indent=1))
