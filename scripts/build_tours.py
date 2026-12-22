#!/usr/bin/env python3
"""Builds the Pilibhit, Rajaji, Bharatpur and Dudhwa tour pages and About.html
from the head and styles of TourDetail.html (the Panna page).

Change a price, date or line below, then run:  python3 scripts/build_tours.py
Dates on the page are replaced by the live tour calendar when it loads.
"""
import html, json, os, re, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://thenaturalangle.com/'
SRC = (ROOT / 'TourDetail.html').read_text()
HEAD, REST = SRC.split('<div class="s"', 1)
TAIL = '\n<script src="app.js' + REST.split('<script src="app.js', 1)[1]
e = html.escape

I = dict(sarus='0290c5635daa5409becf1ecfa711cc9c', pili='5255c8c6a28027c744d2fd72e8d72cba', leo1='c6c58c277fbcb0efd928ff68e540caa4',
         leo2='612b58ef4ba102a8e4bfc0caf4bb9cba', dud='327cf507383c3450dbc9a18fa11126ce', jackal='aa3db2bdcefb21cf5e3fed839b1904fe',
         langur='2b226e50bcc054326690bdbfbc1be0c0', darter='9521114f31ce23138e8ea5196dd39f2f', tern='adc1d489dde3cf95ed0b33211adf814b',
         heron='ce0ebd9b5cedc2d43efa390ca8fa86b5', king='26d791c05f28471ebbb75e944de4fa5b', g1='93826c3fe975d7905c157ab31d70db48',
         g2='1b45e7829a45faa2bdcc8cf92fec74b7', g3='93f7e8e272b8d991a1f5aee3cb076411', hitesh='d7ebb67d47051c0d0103d825c476c9a0',
         panna='c5eb06561045565c75c7c9b9a3b80eb8', tal='fd9f43aa3cfe2745bc0c79902056fc7c')
WIDTH = {'pili': 1100, 'leo1': 1100, 'leo2': 1200, 'langur': 1200, 'sarus': 1280, 'darter': 1280, 'king': 1280, 'jackal': 943, 'hitesh': 1280}


def img(key, alt, pos='50% 50%', sizes='300px', eager=False, extra=''):
    h = I[key]; base = f'assets/img/{h}'
    ss = [f'{base}-{w}.webp {w}w' for w in (640, 960) if (ROOT / f'{base}-{w}.webp').exists()] + [f'{base}.webp {WIDTH.get(key, 1400)}w']
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img {load} class="pi" src="{base}.webp" srcset="{", ".join(ss)}" sizes="{sizes}" alt="{e(alt)}" style="object-position: {pos}{extra}">'


def wa(text):
    return 'https://wa.me/919899114998?text=' + urllib.parse.quote(text, safe='')


def rs(n):
    return f'₹{n:,}'


def head(file, title, desc, image, ld, preload=None):
    h = re.sub(r'<title>.*?</title>', f'<title>{e(title)}</title>', HEAD)
    h = re.sub(r'<script type="application/ld\+json">.*?</script>', '', h, flags=re.S)  # the template page's own data
    h = re.sub(r'<meta name="description"[^>]*>', f'<meta name="description" content="{e(desc)}">', h)
    h = h.replace(SITE + 'TourDetail.html', SITE + file)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1] + e(title), h)
    h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m[1] + e(desc), h)
    h = re.sub(r'(<meta property="og:image" content=")[^"]*', lambda m: m[1] + SITE + image, h)
    return h.replace('<link rel="stylesheet" href="site.css', f'<style>{CSS}</style>\n<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n<link rel="stylesheet" href="site.css', 1)


CSS = '''
.row{display:flex;gap:10px;overflow-x:auto;margin:0 -20px;padding:0 20px;scrollbar-width:none}
.two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}.col{display:flex;flex-direction:column;gap:10px}
.op .n{flex:none;width:64px;height:64px;border-radius:10px;background:#161815;display:flex;align-items:center;justify-content:center;font-family:'DM Mono',monospace;color:#C9A45C}
.vid{display:flex;gap:14px;align-items:center;padding:12px;border-radius:14px;background:#161815;color:#EDE8DF}.vid:hover{color:#EDE8DF;background:#1A1C18}
.vid .th{width:112px;height:64px;border-radius:9px;overflow:hidden;position:relative;flex:none;background:#23261F}
.q{font-family:Newsreader,Georgia,serif;font-style:italic;font-size:21px;line-height:1.4;color:#E4DED3;margin:0}
.rev{margin:0;padding:16px;border-radius:14px;background:#161815;display:flex;flex-direction:column;gap:10px}.rev p{margin:0;color:#E4DED3;line-height:1.55}
.li{display:flex;align-items:center;justify-content:space-between;gap:14px;min-height:56px;border-bottom:1px solid #1F221D;color:#EDE8DF;font-weight:600}.li:hover{color:#EDE8DF}
.tg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.tg .ph{height:130px}.tg .b{padding:12px 14px;display:flex;flex-direction:column;gap:3px}
.gal{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.gal .ph{height:210px;border-radius:12px}.gal .w{grid-column:span 2}
table.rt{width:100%;border-collapse:collapse}.rt th,.rt td{text-align:left;vertical-align:top;padding:14px 10px 14px 0;border-bottom:1px solid #1F221D;font-size:15px;line-height:1.5;color:#CFC9BD}.rt thead th{font-size:13px;color:#A9A498;font-weight:500}.rt tbody th{width:38%;color:#EDE8DF;font-weight:600}
@media(min-width:900px){.tg{grid-template-columns:repeat(3,minmax(0,1fr))}.tg .ph{height:240px}.gal{grid-template-columns:repeat(4,minmax(0,1fr))}.gal .ph{height:300px}}
'''
YES = '<svg class="ic" style="width: 16px; height: 16px; color: #6E9A7C; margin-top: 3px" viewBox="0 0 24 24"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>'
NO = '<svg class="ic" style="width: 16px; height: 16px; color: #8E8A80; margin-top: 3px" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg>'
PLUS = '<svg class="ic" style="width: 18px; height: 18px; color: #A9A498" viewBox="0 0 24 24"><path d="M12 6v12M6 12h12"/></svg>'
KIT_URL = 'https://www.amazon.in/shop/thenaturalangle?ref=ac_inf_tb_vh'


def sec(title, body, gap=''):
    return f'\n<section class="sec"{gap}>\n<h2 class="k kg">{title}</h2>\n{body}\n</section>\n'


def fact(k, v, attr=''):
    return f'<div><span class="k" style="font-size: 10px">{k}</span><b{attr}>{v}</b></div>'


def tour(t):
    msg = wa(f"Hi Hitesh, I would like to book the {t['name']} tour. Please share the next batch dates.")
    plan = wa(f"Hi Hitesh, please share the day-wise itinerary for the {t['name']} tour.")
    url = SITE + t['file']
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'TouristTrip', 'name': f"{t['name']} wildlife photography tour", 'description': t['desc'], 'url': url, 'image': SITE + t['og'],
         'touristType': 'Wildlife photographers', 'provider': {'@type': 'Organization', '@id': SITE + '#org', 'name': 'The Natural Angle', 'url': SITE},
         'offers': {'@type': 'Offer', 'price': str(t['dbl']), 'priceCurrency': 'INR', 'availability': 'https://schema.org/InStock', 'url': url}},
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Tours', 'item': SITE + 'Tours.html'},
                                                        {'@type': 'ListItem', 'position': 2, 'name': t['name'], 'item': url}]},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in t['faq']]}]}
    o = [head(t['file'], t['title'], t['desc'], t['og'], ld)]
    o.append(f'''<div class="s" style="width: 390px; gap: 36px">
<div class="ph t2 vf" style="height: 500px">{img(*t['hero'], sizes='(min-width: 900px) 1180px, 480px', eager=True)}
<div class="sc"></div>
<div style="position: absolute; left: 20px; right: 20px; top: 22px; display: flex; justify-content: space-between; z-index: 3">
<a class="ib" href="Tours.html" aria-label="Back"><svg class="ic" viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></a>
<div style="display: flex; gap: 8px">
<button class="ib" type="button" aria-label="Share"><svg class="ic" viewBox="0 0 24 24"><path d="M12 15V4M8 8l4-4 4 4M5 13v7h14v-7"/></svg></button>
<button class="ib" type="button" aria-label="Save tour"><svg class="ic" viewBox="0 0 24 24"><path d="M6.5 3.5h11v17l-5.5-4-5.5 4z"/></svg></button>
</div>
</div>
<div style="position: absolute; left: 20px; right: 20px; bottom: 8px; display: flex; flex-direction: column; gap: 10px; z-index: 3">
<span class="bd bdf" style="align-self: flex-start">{e(t['name'])}, {t['state']}</span>
<h1 class="d1">{e(t['h1'])}</h1>
<span class="m" style="color: #CFC9BD">{t['line']}</span>
</div>
</div>

<section class="sec" style="margin-top: -12px">
<div class="facts">
{fact('Price, double', rs(t['dbl']), ' style="color: #C9A45C"')}
{fact('Price, single', rs(t['sgl']))}
{fact(*t['drives'])}
{fact('Group', t['group'])}
{fact('Next batches', t['dates'], f' data-nb="{t["key"]}"')}
{fact('Level', 'All levels')}
</div>
<p class="sm mut" style="margin: 0">Prices are per person, GST extra. Dates are tentative. A batch is confirmed once 3 people sign up. For details, message us on WhatsApp or DM on Instagram. <a href="BookingPolicy.html" style="text-decoration: underline; text-underline-offset: 3px">Booking and cancellation policy</a></p>
</section>
''')
    media = ''.join(f'<div class="ph" style="width: {w}px; height: {h}px; border-radius: 12px; flex: none">{x}</div>' for x, w, h in t['media'])
    lead = t.get('lead', ('Led by Hitesh Chawla', 'With a local guide who knows the park'))
    o.append(sec('What to expect', f'''<p class="p">{t['expect']}</p>
<div class="row" role="group" aria-label="Photos">{media}</div>
<span class="m mut">{t['cap']}</span>
<div style="display: flex; gap: 12px; align-items: center; padding: 14px; border-radius: 14px; background: #161815">
<div style="width: 48px; height: 48px; border-radius: 99px; overflow: hidden; position: relative; box-shadow: inset 0 0 0 1.5px #C9A45C; flex: none">{img('hitesh', 'Hitesh Chawla', '50% 25%', '150px')}</div>
<div style="display: flex; flex-direction: column; gap: 2px"><span class="h4">{lead[0]}</span><span class="sm mut">{lead[1]}</span></div>
</div>'''))
    o.append(sec('Wildlife possibilities', '<div style="display: flex; flex-wrap: wrap; gap: 8px">' + ''.join(f'<span class="chip">{s}</span>' for s in t['wild']) +
                 '</div>\n<p class="sm mut" style="margin: 0">Wild animals, wild schedules. No sighting is ever guaranteed.</p>'))
    ops = ''
    for n, (pic, h, s) in enumerate(t['ops'], 1):
        th = f'<div class="ph t4" style="width: 64px; height: 64px; border-radius: 10px">{img(*pic, sizes="200px")}</div>' if pic else f'<div class="n" aria-hidden="true">0{n}</div>'
        ops += f'<div class="op"{" style=\"border-bottom: 0\"" if n == len(t["ops"]) else ""}>{th}<div style="display: flex; flex-direction: column; gap: 3px"><h3 class="h4">{h}</h3><span class="sm mut">{s}</span></div></div>\n'
    o.append(sec('Photography opportunities', ops, ' style="gap: 0"'))
    o.append(sec('Best time to go', f'<p class="p">{t["when"]}</p>'))
    o.append(sec('Recommended kit', '<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px">\n' + '\n'.join(
        f'<a class="card" href="{KIT_URL}" style="padding: 14px; display: flex; flex-direction: column; gap: 6px"><span class="k" style="font-size: 10px">{a}</span><span class="h4">{b}</span><span class="sm mut">{c}</span></a>' for a, b, c in t['kit']) + '\n</div>'))
    o.append(sec('Itinerary and stay', f'''<div class="card" style="padding: 16px; display: flex; flex-direction: column; gap: 12px"><span class="h4">{t['shape']}</span><span class="sm mut">The day-wise plan and the stay for your batch are shared on WhatsApp, so you always get the latest version.</span><a class="btn bs" href="{plan}">Get the itinerary</a></div>'''))
    o.append(f'''
<section class="sec">
<div class="two">
<div class="col"><h2 class="k" style="color: #8FB79B">Included</h2>{''.join(f'<div class="inl">{YES}{x}</div>' for x in t['inc'])}</div>
<div class="col"><h2 class="k">Not included</h2>{''.join(f'<div class="inl">{NO}{x}</div>' for x in ['GST'] + t['exc'])}</div>
</div>
</section>
''')
    if t.get('rev'):
        o.append(sec('From the group', '\n'.join(f'<blockquote class="rev"><p>“{q}”</p><span class="m mut">{w}</span></blockquote>' for q, w in t['rev'])))
    o.append(sec('Watch before you go', '\n'.join(
        f'<a class="vid" href="https://www.youtube.com/watch?v={v}"><span class="th"><img loading="lazy" class="pi" src="https://i.ytimg.com/vi/{v}/mqdefault.jpg" alt=""></span><span style="display: flex; flex-direction: column; gap: 3px"><span class="h4">{x}</span><span class="sm mut">Watch on YouTube</span></span></a>' for v, x in t['vids'])))
    o.append(sec('FAQ', '\n'.join(f'<details class="faq"{" open" if n == 0 else ""}><summary>{q}{PLUS}</summary><p class="sm mut" style="margin: 0 0 16px">{a}</p></details>' for n, (q, a) in enumerate(t['faq'])), ' style="gap: 0"'))
    o.append(f'''
<div class="cta">
<div style="display: flex; flex-direction: column; gap: 2px"><span class="m" style="font-size: 18px; color: #C9A45C">{rs(t['dbl'])}</span><span class="sm mut">double, + GST</span></div>
<a class="btn bp" href="{msg}" style="flex: 1">Book / Enquire</a>
</div>
</div>
''')
    (ROOT / t['file']).write_text(''.join(o) + TAIL)


GYPSY = [(img('g1', 'Guests in an open gypsy at golden hour', '40% 50%'), 240, 150), (img('g2', 'Guests photographing from the jeep', '30% 50%'), 240, 150),
         (img('g3', 'Safari jeeps lined up on a forest track'), 240, 150)]
F_BEG = ('I’m a beginner. Is this for me?', 'Yes. You’ll get your settings set up before the first drive and help in the vehicle when it matters.')
F_NON = ('Can a non-photographer come along?', 'Yes. The photography guidance is part of the trip, but you are welcome to simply watch and enjoy the safaris.')


def F_SEE(x):
    return (f'What if we don’t see a {x}?', 'No sighting is ever guaranteed. These are wild animals on their own schedule. Every drive is spent reading the forest, the alarm calls and the light, so you still come back with frames.')


KIT = [('Lens', '100–400mm or longer', 'Reach for animals at distance'), ('Support', 'Beanbag', 'Rests on the gypsy door'), ('Power', '2 spare batteries', 'No charging in the jeep')]


def story(name, alt):
    return (f'<img loading="lazy" class="pi" src="assets/tours/{name}.webp" alt="{alt}">', 180, 318)


TOURS = [
    dict(key='pilibhit', file='PilibhitTour.html', h1='Pilibhit tiger photography tour', state='Uttar Pradesh', name='Pilibhit Tiger Reserve', dbl=19900, sgl=21900, og='assets/img/pilibhit-og.jpg',
         title='Pilibhit Tiger Photography Tour | 3D/2N from Delhi',
         desc='Small-group Pilibhit Tiger Reserve photography tour, 3 days and 2 nights with Delhi pickup. Maximum 4 photographers per tour, from ₹19,900 per person.',
         line='3D/2N · DELHI PICKUP · FEB AND MAR 2027', drives=('Safaris', '4 safaris'), group='Max 4 people', dates='19 to 21 Feb 2027, 20 to 22 Mar 2027',
         hero=('pili', 'Tiger walking head-on along a road in Pilibhit', '50% 22%'),
         expect='Tigers in tall sal forest, Terai grassland and water, all in one reserve. Pilibhit won the global TX2 award for doubling its tigers. It is home to the tigers from my films, and I keep going back.',
         media=[story('pilibhit-team', 'Pilibhit tour group standing together at the camp'), story('pilibhit-6th', 'Sixth Pilibhit group, photographed after the trip')] + [(a, 240, 318) for a, _, _ in GYPSY[:2]],
         cap='OUR PILIBHIT GROUPS AND SAFARI DAYS', wild=['Bengal tiger', 'Swamp deer', 'Leopard', 'Sloth bear', 'Spotted deer', 'Crested serpent eagle'],
         ops=[(('pili', 'Tiger walking head-on', '50% 20%'), 'Head-on tigers on forest roads', 'Get low, keep the eyes sharp, leave space to walk into.'), (None, 'Sal forest light', 'Tall straight trunks and shafts of light on clear mornings.'), (None, 'Grassland and water', 'Wide frames that show the Terai, not just the tiger.')],
         when='The season opens on 1 November. Our 2027 batches run in February and March, because January fog in the Terai can hide a whole morning.',
         kit=KIT + [('Clothing', 'Warm layers', 'February drives start cold')], shape='3 days, 2 nights, 4 safaris', inc=['4 guided safaris', '2 nights stay, twin sharing', 'Meals', 'Delhi pickup', 'Photo guidance'], exc=['Travel to Delhi', 'Personal expenses'],
         vids=[('hSirzf-95UE', 'Barahi Tigress, Rocket and S3: 3 real tiger stories from Pilibhit'), ('id_IViAsJZw', 'S3 lost to S2. Now one of India’s biggest tigers')],
         faq=[F_BEG, F_SEE('tiger'), ('Why not go in January?', 'Fog. January mornings in the Terai can stay white for hours. February and March give cleaner light and better visibility.'), F_NON]),
    dict(key='rajaji', file='RajajiTour.html', h1='Rajaji leopard photography tour', state='Uttarakhand', name='Rajaji National Park', dbl=18500, sgl=21000, og='assets/img/rajaji-og.jpg',
         title='Rajaji Leopard Photography Tour | 3D/2N, Delhi or Dehradun',
         desc='Leopards and elephants in the Shivalik foothills. Rajaji photography tour, 3 days and 2 nights from Delhi or Dehradun, max 4 per tour, from ₹18,500.',
         line='3D/2N · DELHI OR DEHRADUN · FEB AND MAR 2027', drives=('Safaris', '4 safaris'), group='Max 4 people', dates='5 to 7 Feb 2027, 5 to 7 Mar 2027',
         hero=('leo1', 'Leopard standing among purple wildflowers in Rajaji', '50% 40%'),
         expect='Leopards and elephants share the same forest roads here, in the Shivalik foothills. You learn to look slowly: a tail in a tree, a shape in the leaves, an alarm call that gives it all away.',
         media=[(img('leo2', 'Leopard walking through teak forest, Rajaji', '50% 60%'), 180, 240)] + [(a, 240, 240) for a, _, _ in GYPSY], cap='RAJAJI, AND LIFE ON A NATURAL ANGLE SAFARI',
         lead=('Planned by Hitesh Chawla', 'Your batch leader is confirmed on WhatsApp'),
         wild=['Leopard', 'Asian elephant', 'Tiger', 'Sambar', 'Goral', 'Great hornbill', 'Spotted deer'],
         ops=[(('leo2', 'Leopard in teak forest', '50% 62%'), 'Leopards in the leaves', 'Spots vanish in dry leaves. Look for the shape first, then the eyes.'), (None, 'Elephants on the move', 'Go wide. Dust, family and foothills in one frame.'), (None, 'Birds of the foothills', 'Quiet hours between drives are for birds.')],
         when='The season opens on 15 November. January is cold and clear for elephants and birds. By February and March it warms up, and waterholes get busier.',
         kit=KIT + [('Clothing', 'Warm layers', 'February mornings are cold')], shape='3 days, 2 nights, 4 safaris', inc=['4 guided safaris', '2 nights stay, twin sharing', 'Meals', 'Pickup from Delhi or Dehradun', 'Photo guidance'], exc=['Travel to Delhi or Dehradun', 'Personal expenses'],
         rev=[('It was nice doing a fourth tour with you in a year. My passion is not so much photography, it is discovering new jungles of India, and I still enjoyed it. You are really a down to earth person. Every year, Rajaji is for sure with you.', 'Gautam · 4 tours in a year')],
         vids=[('NVSYdSTjrV8', 'A leopard cub alone for two days. Where did the mother go?')],
         faq=[F_BEG, F_SEE('leopard'), ('Should I start from Delhi or Dehradun?', 'Either works. Choose whichever is easier to reach, and tell us when you book.'), F_NON]),
    dict(key='bharatpur', file='BharatpurTour.html', h1='Bharatpur bird photography tour', state='Rajasthan', name='Bharatpur (Keoladeo)', dbl=14000, sgl=16000, og='assets/img/bharatpur-og.jpg',
         title='Bharatpur Bird Photography Tour | 3 Days in Keoladeo',
         desc='Three-day Bharatpur bird photography tour in Keoladeo National Park, a UNESCO wetland with 350+ species. Shoot from a cycle-rickshaw, from ₹14,000.',
         line='3 DAYS · RAJASTHAN · JAN TO MAR 2027', drives=('Getting around', 'Cycle-rickshaw'), group='Max 4 people', dates='15 to 17 Jan 2027, 12 to 14 Feb 2027, 12 to 14 Mar 2027',
         hero=('sarus', 'Sarus crane pair, adult and juvenile', '50% 25%'),
         expect='No jeeps inside. You move by cycle-rickshaw or on foot, and the birds let you come close. This is the best place I know to learn framing, light and action, and I have been photographing here since 2012.',
         media=[(img('darter', 'Two darters fighting over a fish'), 180, 240), (img('heron', 'Grey heron lifting off with a fish'), 300, 240), (img('jackal', 'Jackal sitting in a tunnel of arching trees, Bharatpur', '30% 60%'), 220, 240), (img('tern', 'Tern diving at a darter holding a fish'), 200, 240)],
         cap='FRAMES BY HITESH CHAWLA', wild=['Sarus crane', 'Oriental darter', 'Grey heron', 'Common kingfisher', 'Golden jackal', 'Nilgai', 'Indian rock python'],
         ops=[(('tern', 'Tern diving at a darter', '50% 45%'), 'Action over water', 'Darters, herons and terns. 1/1600s or faster.'), (('king', 'Common kingfisher on a dark perch', '50% 50%'), 'Low-key portraits', 'Small bird, dark background, last light.'), (('jackal', 'Jackal in a tunnel of trees', '30% 60%'), 'Tree-tunnel frames', 'Mist, arching trees and one animal in the gap.')],
         when='November to February is the peak, when winter migrants fill the wetland. By March they start thinning out, so January and February are the strongest batches. Winter mist is a bonus in the first 90 minutes after sunrise.',
         kit=[('Lens', '100–400mm', 'Covers large waders'), ('More reach', '500–600mm', 'For small birds in the scrub'), ('Power', '2 spare batteries', 'You will shoot a lot of bursts'), ('Clothing', 'Warm layers', 'Misty, cold mornings')],
         shape='3 days in and around Keoladeo', inc=['Stay, twin sharing', 'Meals', 'Rickshaw birding with a local guide', 'Photo guidance'], exc=['Travel to the start point', 'Personal expenses'],
         rev=[('Best birding trip for me so far. Most productive one.', 'Guest · Bharatpur trip'), ('For me too, it was the best bird photography trip. I got beautiful pics with guidance from Hitesh.', 'Guest · Bharatpur trip')],
         vids=[('2KOvLxvaNxI', 'A perfect morning, then the camera fell: Bharatpur gear lesson')],
         faq=[F_BEG, ('Do I need a very big lens?', 'No. A 100–400mm covers cranes, herons and darters well. A 500 or 600mm only helps with the smaller birds.'), ('How much walking is there?', 'You can cover most of the park by cycle-rickshaw. Short walks help you get lower and closer, and the pace is slow.'), ('Can a non-photographer come along?', 'Yes. The photography guidance is part of the trip, but you are welcome to simply watch the birds.')]),
    dict(key='dudhwa', file='DudhwaTour.html', h1='Dudhwa wildlife photography tour', state='Uttar Pradesh', name='Dudhwa + Kishanpur', dbl=30000, sgl=34000, og='assets/img/dudhwa-og.jpg',
         title='Dudhwa and Kishanpur Photography Tour | 4 Days from Delhi',
         desc='Tigers, swamp deer and one-horned rhinos. Four-day Dudhwa and Kishanpur photography tour with Delhi pickup, max 4 per tour, from ₹30,000 per person.',
         line='4 DAYS · DELHI PICKUP · FEB AND MAR 2027', drives=('Safaris', '6 safaris'), group='Max 4 people', dates='25 to 28 Feb 2027, 25 to 28 Mar 2027',
         hero=('dud', 'Tigress in the water with her cubs', '42% 50%'),
         expect='Two forests in one trip. Kishanpur for tigers and swamp deer around open water, Dudhwa for deep sal forest and one-horned rhinos, brought back here in 1984. Four days gives both places a fair chance.',
         media=GYPSY, cap='ON A NATURAL ANGLE SAFARI', wild=['Bengal tiger', 'Swamp deer', 'One-horned rhino', 'Hog deer', 'Sloth bear', 'Smooth-coated otter', 'Bengal florican'],
         ops=[(('dud', 'Tigress with cubs in the water', '45% 50%'), 'Tigers near water', 'As March heats up, water pulls everything in.'), (None, 'Swamp deer herds', 'Antlers, mist and reflections across the marsh.'), (None, 'Rhino country', 'Big animal, tall grass. Wide frames work better than tight ones.')],
         when='The season opens in mid-November. We skip January because of fog. By late February the grassland opens up, and in late March the heat brings animals to water.',
         kit=KIT + [('Second lens', '24–105mm or similar', 'For rhinos and wide habitat')], shape='4 days, 3 nights, 6 safaris: 4 in Kishanpur, 2 in Dudhwa', inc=['6 guided safaris', '3 nights stay, twin sharing', 'Meals', 'Delhi pickup', 'Photo guidance'], exc=['Travel to Delhi', 'Personal expenses'],
         rev=[('Thanks all for being the fantastic company, and a special shout out to Hitesh for the perfect Dudhwa experience. Looking forward to seeing you guys sometime soon.', 'Suyash, Pune · Dudhwa tour')],
         vids=[('jfcwc6RReLg', 'We came for rhinos and found a tiger on the road'), ('SUUfmKvdG4A', 'India traded elephants for rhinos: the Dudhwa story')],
         faq=[F_BEG, F_SEE('tiger'), ('Why Kishanpur and Dudhwa together?', 'They give you different pictures. Kishanpur is open water, marsh and tigers. Dudhwa is sal forest and rhinos.'), F_NON]),
]

ALL = [('TourDetail.html', 'panna', 'Panna', 'Tigers · Madhya Pradesh', '50% 35%'), ('PilibhitTour.html', 'pili', 'Pilibhit', 'Tigers · Uttar Pradesh', '50% 22%'),
       ('DudhwaTour.html', 'dud', 'Dudhwa + Kishanpur', 'Tigers, rhinos · Uttar Pradesh', '42% 50%'), ('RajajiTour.html', 'leo1', 'Rajaji', 'Leopards · Uttarakhand', '50% 40%'),
       ('BharatpurTour.html', 'sarus', 'Bharatpur', 'Birds · Rajasthan', '50% 25%'), ('TalChhaparTour.html', 'tal', 'Tal Chhapar + Bikaner', 'Blackbuck, raptors · Rajasthan', '50% 25%')]
SAME = ['https://www.instagram.com/thenaturalangle/', 'https://www.youtube.com/@thenaturalangle', 'https://www.instagram.com/hiteshchawla.interiors/']


def about():
    desc = 'Hitesh Chawla has photographed wildlife across 50+ Indian locations since 2012. He leads small-group photography tours, writes books and teaches fieldcraft.'
    ld = {'@context': 'https://schema.org', '@type': 'ProfilePage', 'url': SITE + 'About.html', 'mainEntity': {
        '@type': 'Person', '@id': SITE + '#hitesh', 'name': 'Hitesh Chawla', 'jobTitle': 'Wildlife photographer and photography tour leader', 'url': SITE + 'About.html',
        'image': f"{SITE}assets/img/{I['hitesh']}.webp", 'description': desc, 'worksFor': {'@type': 'Organization', '@id': SITE + '#org', 'name': 'The Natural Angle', 'url': SITE}, 'sameAs': SAME}}
    o = head('About.html', 'About Hitesh Chawla | Wildlife Photographer & Tour Leader', desc, 'assets/img/22789f77a00bc6d5113807b48600b740.jpg', ld)
    o += f'''<div class="s" style="width: 390px; gap: 40px">
<div class="ph t2" style="height: 560px">{img('hitesh', 'Hitesh Chawla in the field with his camera', '50% 30%', '(min-width: 900px) 1180px, 900px', True)}
<div class="sc"></div>
<div style="position: absolute; left: 20px; top: 22px; z-index: 3"><a class="ib" href="/" aria-label="Back"><svg class="ic" viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></a></div>
<div style="position: absolute; left: 20px; right: 20px; bottom: 6px; display: flex; flex-direction: column; gap: 12px; z-index: 3">
<span class="k kg">About</span>
<h1 class="d1">Hitesh Chawla</h1>
<span class="k" style="color: #CFC9BD; font-size: 13px">Wildlife photographer · Tour leader · Author</span>
</div>
</div>

<section class="sec">
<p class="q">“Technique gets you a correctly exposed, sharp frame. Fieldcraft gets you a frame worth taking.”</p>
<p class="p">I picked up a DSLR in 2012 and never put it down. Bharatpur was one of my first classrooms: no jeeps, no rush, just birds and light.</p>
<p class="p">Fourteen years and more than fifty Indian locations later, the lesson has not changed. The animal decides. My job is to be in the right place, in the right light, when it does.</p>
</section>

<section class="sec">
<div class="facts">
{fact('Years in the field', '14')}
{fact('Indian locations', '50+')}
{fact('Tour destinations', '11')}
{fact('Per tour, maximum', '4 people')}
</div>
</section>
'''
    o += sec('From the field', f'''<div class="gal">
<div class="ph">{img('pili', 'Tiger walking head-on in Pilibhit', '50% 20%')}</div><div class="ph">{img('leo1', 'Leopard among wildflowers in Rajaji', '50% 40%')}</div>
<div class="ph w">{img('dud', 'Tigress in the water with her cubs', '45% 50%', '600px')}</div>
<div class="ph">{img('tern', 'Tern diving at a darter holding a fish')}</div><div class="ph">{img('sarus', 'Sarus crane adult and juvenile', '50% 25%')}</div>
<div class="ph w">{img('jackal', 'Jackal in a tunnel of trees, Bharatpur', '50% 60%', '600px')}</div>
</div>
<a class="li" href="Learn.html" style="border-bottom: 0">See how these frames were made<span class="m mut">→</span></a>''')
    o += sec('How I run a tour', '\n'.join(f'<div class="op"{x}><div class="n" aria-hidden="true">{n}</div><div style="display: flex; flex-direction: column; gap: 3px"><h3 class="h4">{h}</h3><span class="sm mut">{s}</span></div></div>' for n, h, s, x in [
        ('01', 'Small groups', 'Maximum 4 photographers per tour, so everyone gets a clear angle.', ''),
        ('02', 'Settings before the first drive', 'Beginners start ready. No learning menus while a tiger walks past.', ''),
        ('03', 'Honest about sightings', 'No one can promise you a tiger. I can promise the effort, the reading of the forest and the light.', ' style="border-bottom: 0"')]), ' style="gap: 0"')
    o += sec('Guests, in their own words', '\n'.join(f'<blockquote class="rev"><p>“{q}”</p><span class="m mut">{w}</span></blockquote>' for q, w in [
        ('Each time I have accompanied him, I have come back with some great shots and valuable learning.', 'Atul, Noida · 1-on-1 bird walk'),
        ('It was nice doing a fourth tour with you in a year. … You are really a down to earth person. Every year, Rajaji is for sure with you.', 'Gautam · 4 tours in a year'),
        ('Thank you Hitesh for the arrangements you made. … I appreciate your efforts and the accountability you took of the situation.', 'Nidhi · Group tour')]))
    o += sec('Come along', '<div class="tg">' + '\n'.join(f'<a class="card" href="{f}"><div class="ph">{img(k, "", p)}</div><div class="b"><span class="h4">{n}</span><span class="sm mut">{s}</span></div></a>' for f, k, n, s, p in ALL) + '</div>\n<a class="btn bs" href="Tours.html">See all tours</a>')
    o += sec('More of my work', '''<div>
<a class="li" href="Books.html">Books by Hitesh<span class="m mut">→</span></a>
<a class="li" href="/interiors/">Hotel and interior photography<span class="m mut">→</span></a>
<a class="li" href="DawnFieldWalk.html">1-on-1 bird walk near Delhi<span class="m mut">→</span></a>
<a class="li" href="Shop.html" style="border-bottom: 0">The gear I carry<span class="m mut">→</span></a>
</div>
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px">
<a class="btn bs" href="https://www.youtube.com/@thenaturalangle">YouTube</a>
<a class="btn bs" href="https://www.instagram.com/thenaturalangle/">Instagram</a>
</div>
''' + f'<a class="btn bp" href="{wa("Hi Hitesh, I found you on your website and have a question.")}">Ask me on WhatsApp</a>')
    o += '\n<div style="height: 8px"></div>\n</div>\n'
    (ROOT / 'About.html').write_text(o + TAIL)


POLICY_TERMS = [
    ('Booking your seat', ['Message us first. A batch is confirmed once 3 people sign up, and we take a maximum of 4 people per tour.', 'We ask for payment only after your batch is confirmed.', 'Tour prices do not include GST. We share the final amount with GST before you pay.', 'Pay a 25% advance to confirm your seat. Seats are first come, first served.', 'The balance is due 30 days before the trip starts.', 'If you book within 30 days of the trip, full payment is due at booking.']),
    ('Changing or passing on your seat', ['You can give your seat to someone else up to 15 days before the trip, if park permit rules allow it. Any permit change fee is extra.', 'You can move to another batch once, up to 30 days before the trip, if seats are available. Any price difference applies.']),
    ('If we cancel', ['You choose: a full refund of what you paid us, or a seat on another batch.', 'We cannot refund flights, trains or hotels you booked yourself.']),
    ('Weather, park closures and sightings', ['If the forest department closes a gate or cancels a safari, we will try to arrange another drive. If we cannot, we refund whatever we recover for that safari.', 'No sighting is ever guaranteed, so there is no refund for not seeing an animal.']),
]
POLICY_REFUND = [('45 or more', 'Everything you paid, minus payment gateway charges and any safari permits already booked in your name'),
                 ('30 to 44', 'Everything except the 25% advance'), ('15 to 29', '50% of the trip price'), ('Less than 15, or no-show', 'No refund')]


def policy():
    title, desc = 'Booking and Cancellation Policy | The Natural Angle', 'How booking, balance payment, cancellations and refunds work on The Natural Angle wildlife photography tours.'
    o = head('BookingPolicy.html', title, desc, 'assets/img/22789f77a00bc6d5113807b48600b740.jpg', {'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'description': desc, 'url': SITE + 'BookingPolicy.html'})

    def block(h, items):
        return sec(h, '<ul style="margin: 0; padding: 0 0 0 18px; display: flex; flex-direction: column; gap: 10px">' + ''.join(f'<li class="p">{x}</li>' for x in items) + '</ul>')
    o += '''<div class="s" style="width: 390px; gap: 36px">
<header class="sec" style="padding-top: 28px">
<a class="ib" href="Tours.html" aria-label="Back to tours" style="background: #161815"><svg class="ic" viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></a>
<h1 class="d1">Booking and cancellation policy</h1>
<p class="p">For our multi-day safari tours. The 1-on-1 bird walk has its own terms on <a href="DawnFieldWalk.html">its page</a>.</p>
<span class="m mut">FOR BOOKINGS MADE FROM 22 DECEMBER 2026</span>
</header>
'''
    o += block(*POLICY_TERMS[0])
    o += sec('If you cancel', '<table class="rt"><thead><tr><th scope="col">Days before the trip</th><th scope="col">What you get back</th></tr></thead><tbody>' + ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in POLICY_REFUND) + '</tbody></table>\n<p class="p">Please send cancellations on WhatsApp. The date of your message counts. Refunds are sent within 7 working days.</p>')
    o += ''.join(block(*x) for x in POLICY_TERMS[1:])
    o += sec('Questions?', f'<a class="btn bp" href="{wa("Hi Hitesh, I have a question about the booking policy.")}">Ask on WhatsApp</a>') + '\n</div>\n'
    (ROOT / 'BookingPolicy.html').write_text(o + TAIL)


if __name__ == '__main__':
    for t in TOURS:
        tour(t)
    about()
    policy()
    print('built', ', '.join(t['file'] for t in TOURS), 'and About.html')
