"""One wide card per project. Each scene shows what the project does, with its own measured numbers."""
import json
import random
from kit import *

W, H = 840, 330


def card(pal, color, title, lines, figure, caption, scene, label, css='', defs=''):
    night = pal['name'] == 'night'
    base = shade(color, .2) if night else shade(color, 1.82)
    glow = shade(color, .5) if night else shade(color, 1.5)
    text, soft = ('#fff8ea', '#e2e0f0') if night else ('#121a3a', '#333c61')
    accent = shade(color, 1.35) if night else shade(color, .62)
    defs = f'<radialGradient id="g" cx=".74" cy=".52" r=".62"><stop stop-color="{glow}"/><stop offset="1" stop-color="{base}"/></radialGradient><clipPath id="r"><rect width="{W}" height="{H}" rx="24"/></clipPath>' + defs
    words = SIGN.draw(title, 36, 66, 36, text)
    words += ''.join(BODY.draw(l, 37, 105 + i * 29, 21.5, soft) for i, l in enumerate(lines))
    words += SIGN.draw(figure, 35, 262, 56, accent)
    words += ''.join(BODY.draw(l, 37, 291 + i * 24, 19, soft) for i, l in enumerate([caption]))
    return svg(W, H, f'<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="url(#g)"/>{scene}{words}</g>', label, css, defs)


def paper(iso, x, y, z, pal, mark=None):
    sheet = iso.top(x, y, z, .9, 1.2, '#ffffff')
    sheet += ''.join(iso.top(x + .14, y + .2 + i * .2, z, .62 if i % 2 else .45, .07, '#9aa3c4') for i in range(3))
    if mark:
        sheet += iso.top(x + .45, y + .82, z, .32, .26, mark)
    return sheet


def smartcompta(pal):
    """Invoices enter white, pass the scanner, and leave approved or refused."""
    iso = Iso(535, 124, 28)
    belt, out = shade('#3b4168', 1 if pal['name'] == 'night' else 1.5), []
    out.append(iso.box(-2.4, 1.2, 0, 13.6, 2, .5, belt, pal))
    for i in range(27):
        out.append(iso.top(-2.4 + i * .5, 1.2, .5, .05, 2, shade(belt, .75)))
    seconds, papers = 14, 7
    for i in range(papers):
        mark = TILES['coral'] if i in (2, 5) else TILES['emerald']
        a, b = iso.at(-2.4, 0), iso.at(10.3, 0)
        before, after = paper(iso, 0, 1.6, .56, pal), paper(iso, 0, 1.6, .56, pal, mark)
        o = iso.at(0, 0)
        out.append(f'<g>{before}<g opacity="0">{after}<animate attributeName="opacity" values="0;0;1;1" keyTimes="0;.5;.5;1" calcMode="discrete" dur="{seconds}s" begin="-{i * seconds / papers:.1f}s" repeatCount="indefinite"/></g>'
                   f'<animateTransform attributeName="transform" type="translate" from="{a[0] - o[0]:.1f} {a[1] - o[1]:.1f}" to="{b[0] - o[0]:.1f} {b[1] - o[1]:.1f}" dur="{seconds}s" begin="-{i * seconds / papers:.1f}s" repeatCount="indefinite"/></g>')
    c = TILES['emerald']
    out.append(iso.box(2.1, 3.25, 0, 2.6, .45, 2.5, c, pal))
    out.append(iso.box(2.1, .7, 2.5, 2.6, 3, .8, c, pal, shade(c, 1.25)))
    for i in range(3):
        out.append(iso.star(2.65 + i * .78, 2.2, 3.3, .33, shade(c, 1.65), f'class="s" style="animation-delay:{i * .4}s"'))
    out.append(iso.front(2.45, 3.7, 1.0, 1.9, .9, '#0b1c22') + iso.front(2.6, 3.7, 1.35, 1.6, .14, '#7dffcf', 'class="p"'))
    return card(pal, TILES['emerald'], 'SmartCompta AI', ['Reads invoices, checks the maths,', 'matches payments, and refuses', 'when it is not sure.'], '17 / 24',
                'cases right, 10 / 24 for Gemini alone', ''.join(out), 'SmartCompta AI: 17 of 24 cases right from start to finish, against 10 of 24 for Gemini alone')


def wikimedia(pal):
    """Real data: one column per hour, one row per day, 17 to 23 November 2026."""
    hours = [int(v) for v in (HERE / 'wikimedia_hours.csv').read_text().split(',')]
    low, high, out = min(hours), max(hours), []
    iso = Iso(498, 124, 13.6)
    c = TILES['saffron']
    out.append(iso.box(-.6, -.6, -.5, 25.2, 15.2, .5, shade(c, .55 if pal['name'] == 'night' else .8), pal))
    for day in range(7):
        for hour in range(24):
            t = (hours[day * 24 + hour] - low) / (high - low)
            tall = .5 + t * 5.2
            col = [TILES['sky'], TILES['cobalt'], TILES['rose'], TILES['coral'], TILES['saffron']][min(4, int(t * 5))]
            out.append(f'<g class="b" style="animation-delay:{(hour + day * 2) * .09 - 4:.2f}s">{iso.box(hour, day * 2, 0, .8, 1.3, tall, col, pal, shade(col, 1.3))}</g>')
    css = '.b{animation:b 4s infinite ease-in-out}@keyframes b{0%,70%,100%{transform:none}85%{transform:translateY(-5px)}}'
    return card(pal, c, 'Wikipedia Radar', ['Spots what the world is suddenly', 'reading. Each bar is one real hour', 'of Wikipedia traffic.'], '883 M',
                'log lines processed over 7 days', ''.join(out), 'Wikipedia Radar: 883 million log lines over 7 days, ranked in Redis', css)


def solar(pal):
    """Planets at their computed positions on 24 December 2026."""
    import json, subprocess
    out, cx, cy = [], 602, 166
    rng = random.Random(2)
    if pal['name'] == 'night':
        out += [f'<circle cx="{rng.uniform(380, 840):.0f}" cy="{rng.uniform(0, 330):.0f}" r="{rng.choice([.8, 1.2, 1.8])}" fill="#fff" opacity="{rng.uniform(.3, .9):.2f}"/>' for _ in range(70)]
    planets = json.loads((HERE / 'planets.json').read_text())
    look = dict(mercury=('#c9b49c', 5), venus=('#f3c15f', 8), earth=('#3f8cff', 9), mars=('#ff6a3d', 7), jupiter=('#e8a86b', 17), saturn=('#f1d48c', 14), uranus=('#8fe6ea', 11), neptune=('#4c6dff', 11))
    ring = '#ffffff' if pal['name'] == 'night' else '#1b2f6b'
    for i, (name, turn) in enumerate(planets.items()):
        rx = 44 + i * 23.5
        ry = rx * .56
        out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry:.1f}" fill="none" stroke="{ring}" stroke-opacity=".32" stroke-width="1.3"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="44" fill="#ffb21e" opacity=".3" class="p"/><circle cx="{cx}" cy="{cy}" r="25" fill="#ffc53d"/><circle cx="{cx - 6}" cy="{cy - 7}" r="12" fill="#ffe28a"/>')
    for i, (name, turn) in enumerate(planets.items()):
        rx, (col, r) = 44 + i * 23.5, look[name]
        ry = rx * .56
        n = 48
        pts = [(cx + rx * math.cos(-turn - 2 * math.pi * k / n), cy + ry * math.sin(-turn - 2 * math.pi * k / n)) for k in range(n + 1)]
        path = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
        body = f'<circle r="{r}" fill="{col}"/><circle cx="{-r * .3:.1f}" cy="{-r * .3:.1f}" r="{r * .5:.1f}" fill="{shade(col, 1.4)}" opacity=".7"/>'
        if name == 'saturn':
            body = f'<path d="M-25 6A25 8 -14 0 1 24 -6" fill="none" stroke="#f7e6b5" stroke-width="4"/>{body}<path d="M-25 6A25 8 -14 0 0 24 -6" fill="none" stroke="#f7e6b5" stroke-width="4"/>'
        out.append(f'<g>{body}<animateMotion path="{path}" dur="{[7, 11, 16, 24, 48, 76, 110, 150][i]}s" repeatCount="indefinite"/></g>')
    return card(pal, TILES['cobalt'], 'Solar System', ['Every planet where it really is,', 'on any date from 1800 to 2050.', 'Built on NASA orbital data.'], '0.2°',
                'or better against Astropy, 24 checks', ''.join(out), 'Solar System: planet positions within 0.2 degrees of Astropy')


def pharmacy(pal):
    """A route finds the nearest pharmacy that has the medicine."""
    iso, rng, out = Iso(566, 80, 29), random.Random(12), []
    c = TILES['coral']
    out.append(iso.box(-1.2, -1, -.5, 9.6, 8.6, .5, pal['ground'], pal))
    for k in (1.4, 4.4):
        out.append(iso.top(-1.2, k, 0, 9.6, .8, pal['road']) + iso.top(k + .3, -1, 0, .8, 8.6, pal['road']))
    route = [iso.at(-1, 4.8), iso.at(2.1, 4.8), iso.at(2.1, 1.8), iso.at(5.1, 1.8), iso.at(5.1, 1.2)]
    d = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in route)
    shops = {(1, 0): True, (0, 1): False, (2, 1): False}
    for r in range(3):
        for k in range(3):
            x, y = [-.8, 2.7, 5.7][k], [-.7, 2.4, 5.4][r]
            w = [2.2, 1.7, 2.3][k]
            shop = shops.get((k, r))
            tall = .8 if shop is not None else rng.choice([.6, .8, 1.0])
            out.append(iso.box(x, y, 0, w, 1.75, tall, pal['plaster'][0], pal, TILES['emerald'] if shop is not None else shade(pal['plaster'][0], .8)))
            out.append(iso.windows(x, y + 1.75, w, tall + .1, pal, rng, z0=.25) + iso.windows(x + w, y, 1.75, tall + .1, pal, rng, facing='side', z0=.25))
            if shop is not None:
                px, py = iso.at(x + w / 2, y + .9, tall)
                on = '#7dffb8' if shop else '#93a3a0'
                out.append(f'<g transform="translate({px:.1f} {py - 20:.1f})"><path d="M-1 20V6h2v14Z" fill="#fff"/><path {"class=" + chr(34) + "p" + chr(34) if shop else ""} d="M-5-15H5V-5H15V5H5V15H-5V5H-15V-5H-5Z" fill="{on}" stroke="#0c3b2c" stroke-width="2"/></g>')
        if r == 0:
            out.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{c}" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="10 8"><animate attributeName="stroke-dashoffset" from="36" to="0" dur="1.4s" repeatCount="indefinite"/></path>')
    out.append(f'<g><g class="f"><path d="M0 0C-16-20-14-38 0-38S16-20 0 0Z" fill="{c}" stroke="#fff" stroke-width="2.5"/><circle cy="-24" r="5" fill="#fff"/></g><animateMotion path="{d}" dur="7s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.75;1" calcMode="linear"/></g>')
    return card(pal, c, 'Pharmacy Finder', ['Photograph a prescription, see', 'which pharmacies nearby have', 'the medicine, nearest first.'], '5',
                'Azure services working together', ''.join(out), 'Smart Pharmacy Finder: prescription to nearest pharmacy, on five Azure services')


def unimaster(pal):
    """A campus: courses and quizzes behind a gate that checks who you are."""
    iso, rng, out = Iso(500, 112, 27), random.Random(3), []
    c = TILES['rose']
    out.append(iso.box(-1, -1, -.5, 12.2, 8.4, .5, pal['ground'], pal))
    out.append(iso.top(4.6, 3.6, 0, 1.3, 3.8, pal['road']))
    out.append(iso.box(.2, -.2, 0, 10, 2.2, 2, pal['plaster'][0], pal, c))
    out.append(iso.windows(.2, 2, 10, 2.1, pal, rng, z0=.5, step=.7, size=(.3, .42)))
    out.append(iso.windows(10.2, -.2, 2.2, 2.1, pal, rng, facing='side', z0=.5, step=.7, size=(.3, .42)))
    for i in range(9):
        out.append(iso.star(.9 + i * 1.08, .9, 2, .45, shade(c, 1.6), f'class="s" style="animation-delay:{i * .2}s"'))
    out.append(iso.box(4, .2, 2, 2.4, 1.8, 1.5, pal['plaster'][0], pal, shade(c, .8)))
    clock = iso.at(5.2, 2, 2.75)
    out.append(f'<circle cx="{clock[0]:.0f}" cy="{clock[1]:.0f}" r="13" fill="#fff" stroke="{shade(c, .6)}" stroke-width="3"/><path d="M{clock[0]:.0f} {clock[1]:.0f}v-9" stroke="#222" stroke-width="2.5"><animateTransform attributeName="transform" type="rotate" from="0 {clock[0]:.0f} {clock[1]:.0f}" to="360 {clock[0]:.0f} {clock[1]:.0f}" dur="12s" repeatCount="indefinite"/></path>')
    out.append(iso.front(4.55, 2, 0, 1.4, 1.35, shade(c, .5)))
    for i, col in enumerate(['cobalt', 'emerald', 'saffron', 'sky']):
        a, b = iso.at(5.2, 7), iso.at(5.2, 2.3)
        out.append(f'<g><ellipse rx="6" ry="3" fill="#000" opacity=".25"/><path d="M-6 0Q-7-17 0-17T6 0Z" fill="{TILES[col]}"/><circle cy="-21" r="5" fill="#e9b48c"/><animateMotion path="M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}" dur="8s" begin="-{i * 2}s" repeatCount="indefinite"/></g>')
    for sx in (3.4, 6.2):
        out.append(iso.box(sx, 5.2, 0, .8, .8, 1.5, c, pal, shade(c, 1.4)))
    return card(pal, c, 'UniMaster', ['Teachers publish, students learn.', 'Try it live as either one, with', 'no account needed.'], '22',
                'API tests, plus a full browser run', ''.join(out), 'UniMaster: a university platform with 22 API tests and a full browser test')


def maalem(pal):
    """A carpet weaving itself in a souk, next to stacked pots."""
    iso, out = Iso(560, 84, 24.5), []
    c = TILES['saffron']
    out.append(iso.box(-.8, -.8, -.4, 11.6, 9.8, .4, pal['ground'], pal))
    cols = ['coral', 'cobalt', 'emerald', 'saffron', 'rose']
    rows, across = 14, 10
    for r in range(rows):
        cells = []
        for k in range(across):
            dx, dy = abs(k - 4.5), abs(r - 6.5)
            ring = int(dx + dy)
            col = TILES[cols[ring % 5]] if 0 < k < across - 1 and 0 < r < rows - 1 else shade(TILES['coral'], .6)
            cells.append(iso.top(1.1 + k * .62, .2 + r * .56, .06, .63, .57, col))
            if ring % 3 == 1 and 0 < k < across - 1:
                cells.append(iso.star(1.41 + k * .62, .48 + r * .56, .06, .2, shade(col, 1.6)))
        t = r / rows * .62
        out.append(f'<g>{"".join(cells)}<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{t:.3f};{t + .02:.3f};.96;1" dur="13s" begin="-9s" repeatCount="indefinite"/></g>')
    for x, y, r, col in [(9, 1, 17, 'coral'), (9.3, 3.1, 13, 'cobalt'), (8.9, 5, 19, 'emerald'), (9.4, 7.2, 14, 'saffron')]:
        px, py = iso.at(x, y)
        base = TILES[col]
        out.append(f'<g transform="translate({px:.0f} {py:.0f})"><ellipse rx="{r}" ry="{r * .4:.1f}" fill="#000" opacity=".22"/>'
                   f'<path d="M{-r * .5:.1f} 0C{-r * 1.35:.1f} {-r:.1f} {-r:.1f} {-r * 1.9:.1f} {-r * .4:.1f} {-r * 2.1:.1f}V{-r * 2.6:.1f}H{r * .4:.1f}V{-r * 2.1:.1f}C{r:.1f} {-r * 1.9:.1f} {r * 1.35:.1f} {-r:.1f} {r * .5:.1f} 0Z" fill="{base}"/>'
                   f'<path d="M{-r * .97:.1f} {-r * 1.15:.1f}Q0 {-r * .75:.1f} {r * .97:.1f} {-r * 1.15:.1f}" stroke="{shade(base, 1.6)}" stroke-width="3" fill="none" stroke-dasharray="4 3"/>'
                   f'<ellipse cy="{-r * 2.6:.1f}" rx="{r * .52:.1f}" ry="{r * .2:.1f}" fill="{shade(base, .45)}"/></g>')
    return card(pal, c, 'Maâlem', ['A complete shop for Moroccan', 'crafts: cash or card, delivery', 'tracking and loyalty points.'], '82',
                'automated checks, no NuGet packages', ''.join(out), 'Maalem: a complete shop for Moroccan crafts with 82 automated checks')


def battery(pal):
    """A battery that fills at night and feeds the houses in the evening."""
    iso, rng, out = Iso(560, 96, 25), random.Random(5), []
    c = TILES['emerald']
    out.append(iso.box(-.8, -.8, -.5, 11.4, 9.6, .5, pal['ground'], pal))
    for x, y, t in [(-.2, -.2, 1.9), (2.1, -.2, 1.3), (-.2, 2.1, 1.2), (2.1, 2.1, 1.7)]:
        roof = TILES[rng.choice(['coral', 'saffron', 'cobalt', 'rose'])]
        out.append(iso.box(x, y, 0, 1.8, 1.8, t, pal['plaster'][0], pal, roof))
        out.append(iso.windows(x, y + 1.8, 1.8, t + .1, pal, rng, z0=.3) + iso.windows(x + 1.8, y, 1.8, t + .1, pal, rng, facing='side', z0=.3))
    # The cable, with energy flowing towards the houses
    a, b, d = iso.at(6.4, 7.6), iso.at(3, 7.6), iso.at(3, 4)
    wire = f'M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}L{d[0]:.0f} {d[1]:.0f}'
    out.append(f'<path d="{wire}" fill="none" stroke="{pal["line"]}" stroke-width="7" stroke-linejoin="round"/><path d="{wire}" fill="none" stroke="{TILES["saffron"]}" stroke-width="4" stroke-dasharray="6 12" stroke-linecap="round"><animate attributeName="stroke-dashoffset" from="36" to="0" dur="1.1s" repeatCount="indefinite"/></path>')
    case = '#39426b' if pal['name'] == 'night' else '#4a5685'
    for k, x in enumerate((6.4, 8.3)):
        out.append(iso.box(x, 4.4, 0, 1.4, 4, 3, case, pal, shade(case, 1.3)))
        out.append(iso.box(x + .4, 5.8, 3, .6, 1, .35, shade(case, 1.6), pal))
        for i in range(5):
            cell = iso.front(x + .15, 8.4, .25 + i * .53, 1.1, .4, shade(c, 1.3))
            on = (.08 + i * .08, .92 - i * .08)
            out.append(iso.front(x + .15, 8.4, .25 + i * .53, 1.1, .4, '#141a33') + f'<g>{cell}<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;{on[0]:.2f};{on[1]:.2f};1" calcMode="discrete" dur="9s" begin="-{3.2 + k * .4:.1f}s" repeatCount="indefinite"/></g>')
    return card(pal, c, 'Tetouan Battery', ['Should a city buy a battery?', 'A forecast, an optimiser, and', 'an answer in dirhams.'], '28 M',
                'dirhams saved a year, on real demand', ''.join(out), 'Tetouan Battery: a year of real demand, and a battery that pays for itself in about 6 years')


def dams(pal):
    """The real shape of the Al Massira lake, filling from its lowest to its highest level under a satellite."""
    iso, out = Iso(556, 112, 27), []
    c, night = TILES['sky'], pal['name'] == 'night'
    land = '#6b4a35' if night else '#d3a87c'
    out.append(iso.box(-.5, -.5, -.6, 10.4, 7, .6, land, pal))
    levels = json.loads((HERE / 'al_massira.json').read_text())

    def flat(rings):
        points = lambda ring: 'L'.join('{:.1f} {:.1f}'.format(*iso.at(.1 + 9.2 * x, .3 + 9.2 * y)) for x, y in ring)
        return ''.join(f'M{points(ring)}Z' for ring in rings)

    out.append(f'<path d="{flat(levels[-1]["rings"])}" fill="{"#b39a78" if night else "#f3e4c6"}" fill-rule="evenodd"/>')
    n = len(levels)
    for k in reversed(range(n)):
        # Each ring gets wet a little later than the one below it, and dries a little sooner
        on, off = .04 + .42 * k / n, .96 - .30 * k / n
        blink = '' if k == 0 else f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{on:.3f};{on + .05:.3f};{off - .05:.3f};{off:.3f};1" dur="14s" begin="-6s" repeatCount="indefinite"/>'
        blue = shade('#0f6f8c', (.7, .78, .86, .94, 1.08, 1.2, 1.34)[k])
        out.append(f'<path d="{flat(levels[k]["rings"])}" fill="{blue}" fill-rule="evenodd">{blink}</path>')
    # The satellite, and the strip of ground that it sees
    a, b = iso.at(3, 6.2), iso.at(6.4, -.2)
    out.append(f'<g><path d="M640 62L{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}Z" fill="{"#8fe6ff" if night else "#ffffff"}" opacity=".2"/>'
               f'<g transform="translate(640 48) rotate(-14)"><path d="M-62-13H-20V13H-62ZM20-13H62V13H20Z" fill="#2b4fc4"/><path d="M-48-13V13M-34-13V13M34-13V13M48-13V13M-62 0H-20M20 0H62" stroke="#a9c4ff" stroke-width="2"/><path d="M-20 0H20" stroke="#8a93b5" stroke-width="5"/>'
               f'<rect x="-14" y="-18" width="28" height="34" rx="5" fill="{TILES["saffron"]}"/><path d="M-9 16H9L6 26H-6Z" fill="#39426b"/></g>'
               '<animateTransform attributeName="transform" type="translate" values="-50 -8;70 14;-50 -8" dur="14s" repeatCount="indefinite"/></g>')
    return card(pal, c, 'Dams from Space', ['The water behind ten dams,', 'measured every week from', 'free satellite images.'], '6,600',
                'satellite views over nine years', ''.join(out), 'Dams from Space: the water behind ten Moroccan dams, measured every week from free satellite images, since 2017')


def cards(pal):
    """A payment terminal reads cards one after the other. Most receipts are green, one is refused."""
    iso, out = Iso(566, 118, 30), []
    c, night = TILES['rose'], pal['name'] == 'night'
    out.append(iso.box(-.6, -.6, -.5, 9, 7, .5, pal['ground'], pal))
    # The terminal: keys in front, screen behind, and the slot for the receipt
    body = '#39426b' if night else '#4a5685'
    out.append(iso.box(1, .4, 0, 3.4, 5.4, 1.1, body, pal, shade(body, 1.25)))
    out.append(iso.top(1.35, 1.2, 1.1, 2.7, 1.3, '#0d1533'))
    for k, (ok, text) in enumerate([(True, 'YES'), (True, 'YES'), (False, 'NO'), (True, 'YES')]):
        on = [k / 4, (k + 1) / 4]
        x, y = iso.at(2.7, 1.98, 1.1)
        word = f'<g transform="matrix(.92 .30 -.75 .50 {x:.0f} {y:.0f})">' + SIGN.draw(text, 0, 9, 26, '#6dffb0' if ok else '#ff6b5c', 'middle') + '</g>'
        # Visible only during its own quarter of the loop
        values, times = ('1;0', f'0;{on[1]}') if k == 0 else ('0;1;0', f'0;{on[0]};{on[1]}') if k < 3 else ('0;1', f'0;{on[0]}')
        out.append(f'<g opacity="{1 if k == 0 else 0}">{word}<animate attributeName="opacity" values="{values}" keyTimes="{times}" calcMode="discrete" dur="8s" repeatCount="indefinite"/></g>')
    for i in range(3):
        for j in range(4):
            key = [TILES['coral'], TILES['saffron'], TILES['emerald']][i] if j == 3 else '#dfe4f7'
            out.append(iso.box(1.4 + i * .9, 2.85 + j * .7, 1.1, .68, .45, .13, key, pal))
    out.append(iso.box(1.3, .5, 1.1, 2.8, .3, .25, shade(body, .7), pal))
    # Cards come from the right, touch the terminal, and leave
    a, b = iso.at(7.6, 3.2, 1.5), iso.at(4.9, 3.2, 1.5)
    for k, color in enumerate((TILES['saffron'], TILES['emerald'], '#1b2447', TILES['sky'])):
        flat = Iso(0, 0, 30)
        card_ = flat.box(0, 0, 0, 2.3, 1.45, .08, color, pal, shade(color, 1.12)) + flat.top(.3, .3, .08, .45, .35, '#ffe08a') + flat.top(.3, .95, .08, 1.5, .14, '#ffffff', 'opacity=".75"')
        start, half, end = k / 4, k / 4 + .1, k / 4 + .24
        times = f'0;{max(start, .001):.3f};{half:.3f};{half + .06:.3f};{end:.3f};1'
        away, near = f'{a[0]:.0f} {a[1]:.0f}', f'{b[0]:.0f} {b[1]:.0f}'
        out.append(f'<g opacity="0">{card_}<animateTransform attributeName="transform" type="translate" values="{away};{away};{near};{near};{away};{away}" keyTimes="{times}" dur="8s" repeatCount="indefinite"/>'
                   f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{times}" dur="8s" repeatCount="indefinite"/></g>')
    return card(pal, c, 'Accept or Refuse', ['Judges each card payment in', 'milliseconds, and says why', 'when it refuses.'], '77%',
                'of stolen money saved, in simulation', ''.join(out), 'Accept or Refuse: a payment system in Java that saves 77% of the stolen money in simulation, against 26% for hand-written rules')


def radar(pal):
    """A sensor watches a room. Someone walks past, no camera involved."""
    iso, out = Iso(560, 92, 30), []
    c = TILES['cobalt']
    wall = pal['plaster'][0]
    out.append(iso.box(-.4, -.4, -.4, 8.4, 7, .4, pal['ground'], pal))
    for i in range(8):
        for j in range(6):
            if (i + j) % 2:
                out.append(iso.top(i, j, 0, 1, 1, shade(c, .55 if pal['name'] == 'night' else 1.55)))
    out.append(iso.box(-.4, -.4, 0, 8.4, .3, 2.3, wall, pal) + iso.box(-.4, -.4, 0, .3, 2.6, 2.3, wall, pal))
    out.append(iso.box(5.4, .1, 0, 2.2, 1.3, .5, TILES['coral'], pal, shade(TILES['coral'], 1.3)) + iso.box(5.4, .1, .5, 2.2, .35, .6, TILES['coral'], pal))
    sx, sy = iso.at(1, .1, 1.7)
    for i in range(4):
        out.append(f'<ellipse cx="{sx:.0f}" cy="{sy:.0f}" fill="none" stroke="{TILES["sky"]}" stroke-width="4"><animate attributeName="rx" from="8" to="250" dur="4s" begin="-{i}s" repeatCount="indefinite"/><animate attributeName="ry" from="5" to="150" dur="4s" begin="-{i}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".9;0" dur="4s" begin="-{i}s" repeatCount="indefinite"/></ellipse>')
    out.append(iso.box(.6, -.1, 1.45, .9, .22, .6, '#1b2447', pal, '#3b4a86') + f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="4" fill="#7dffcf" class="p"/>')
    path = [iso.at(1.6, 5.2), iso.at(4.6, 3.2), iso.at(6.8, 3.4), iso.at(4.2, 5.4), iso.at(1.6, 5.2)]
    d = 'M' + 'L'.join(f'{x:.0f} {y:.0f}' for x, y in path)
    skin, top = '#e9b48c', TILES['saffron']
    out.append(f'<g><ellipse rx="13" ry="5" fill="#000" opacity=".28"/><g stroke-width="7" stroke-linecap="round" stroke="#25305f"><path d="M-3-22L-8-2"><animate attributeName="d" values="M-3-22L-8-2;M-3-22L5-2;M-3-22L-8-2" dur="1s" repeatCount="indefinite"/></path><path d="M3-22L6-2"><animate attributeName="d" values="M3-22L6-2;M3-22L-6-2;M3-22L6-2" dur="1s" repeatCount="indefinite"/></path></g><path d="M-9-22Q-10-46 0-46T9-22Z" fill="{top}"/><circle cy="-54" r="8" fill="{skin}"/><animateMotion path="{d}" dur="14s" repeatCount="indefinite"/></g>')
    return card(pal, c, 'Fall Radar', ['Knows a fall from a walk with', 'radio waves alone: no camera,', 'nothing to wear.'], '0.90',
                'macro F1 on the hackathon final test', ''.join(out), 'Fall Radar: six activities from radar without a camera, macro F1 of 0.90 on the hackathon final test')


def safar(pal):
    """A rental counter by the road: each parked car belongs to one customer at a time."""
    iso, out = Iso(566, 84, 25), []
    c = TILES['rose']
    out.append(iso.box(-.8, -.8, -.5, 11.8, 9.8, .5, pal['ground'], pal))
    out.append(iso.top(-.8, 6.2, 0, 11.8, 2, pal['road']))
    for i in range(8):
        out.append(iso.top(-.4 + i * 1.5, 7.12, 0, .8, .14, pal['line']))
    rng = random.Random(9)
    out.append(iso.box(-.2, -.2, 0, 4.2, 2.6, 2.1, pal['plaster'][0], pal, c))
    out.append(iso.windows(-.2, 2.4, 4.2, 2.1, pal, rng, z0=.5, step=.8, size=(.45, .6)))
    for i in range(4):
        out.append(iso.star(.4 + i, 1.1, 2.1, .4, shade(c, 1.6), f'class="s" style="animation-delay:{i * .3}s"'))
    for i, col in enumerate(['cobalt', 'saffron', 'emerald', 'coral']):
        x = 5 + i * 1.45
        out.append(iso.top(x - .12, .1, 0, .06, 3, pal['line']))
        out.append(f'<g transform="translate({iso.at(x + .3, .9)[0] - iso.ox:.1f} {iso.at(x + .3, .9)[1] - iso.oy:.1f})">{iso.car(TILES[col], pal, 1.5, axis="y")}</g>')
        px, py = iso.at(x + .6, .5, 1.5)
        states = ['#35e08c', '#ff4b3a'] if i % 2 else ['#ff4b3a', '#35e08c']
        out.append(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="6.5" stroke="#fff" stroke-width="2" fill="{states[0]}"><animate attributeName="fill" values="{states[0]};{states[1]}" calcMode="discrete" dur="{6 + i}s" repeatCount="indefinite"/></circle>')
    for i, col in enumerate(['rose', 'sky', 'saffron']):
        out.append(iso.move(iso.car(TILES[col], pal, 1.6), (-.8, 6.35 + (i % 2) * .9), (9.6, 6.35 + (i % 2) * .9), 8 + i * 2, i * 3))
    return card(pal, c, 'Safar', ['A car rental agency, from', 'booking to invoice. Two people', 'can never book the same car.'], '48',
                'automated tests, late returns predicted', ''.join(out), 'Safar: a car rental agency in Java with 48 automated tests')


def educonnect(pal):
    """Campuses around the world, and students travelling between them."""
    iso, rng, out = Iso(596, 74, 22), random.Random(4), []
    c = TILES['sky']
    spots = [(0, 0, 'coral'), (6, -1.2, 'emerald'), (-1.2, 6, 'saffron'), (5.4, 5.4, 'cobalt'), (11, 3.6, 'rose')]
    mid = [iso.at(x + 1.2, y + 1.2, .3) for x, y, _ in spots]
    links = [(0, 1), (0, 2), (0, 3), (1, 3), (2, 3), (3, 4), (1, 4)]
    curve = lambda a, b: f'M{a[0]:.0f} {a[1]:.0f}Q{(a[0] + b[0]) / 2:.0f} {(a[1] + b[1]) / 2 - 46:.0f} {b[0]:.0f} {b[1]:.0f}'
    for x, y, col in spots:
        out.append(iso.box(x, y, 0, 3, 3, .35, pal['ground'], pal))
        out.append(iso.box(x + .4, y + .4, .35, 2.1, 1.3, 1.5, pal['plaster'][0], pal, TILES[col]))
        out.append(iso.windows(x + .4, y + 1.7, 2.1, 1.6, pal, rng, z0=.7, step=.55, size=(.26, .4)))
    for k, (i, j) in enumerate(links):
        p = curve(mid[i], mid[j])
        out.append(f'<path d="{p}" fill="none" stroke="{pal["line"]}" stroke-width="2.5" stroke-dasharray="3 7" stroke-linecap="round"/>')
        out.append(f'<g><path d="M-15-2L0-9 15-2 0 5Z" fill="#1a2350" stroke="#fff" stroke-width="1.6"/><path d="M-8 1V8Q0 13 8 8V1L0 5Z" fill="{TILES[spots[j][2]]}"/><path d="M11-1V8" stroke="{TILES["saffron"]}" stroke-width="2.4"/><animateMotion path="{p}" dur="{6 + k % 3}s" begin="-{k * 1.3:.1f}s" repeatCount="indefinite"/></g>')
    return card(pal, c, 'EduConnect', ['Study without going broke:', 'scholarships, free courses and', 'visa rules, on web and phone.'], '18',
                'country guides, in five languages', ''.join(out), 'EduConnect: 18 country guides in five languages, for the web and phones')


def urbaiq(pal):
    """Crossroads that pass traffic to each other. Work in progress, so there is a crane."""
    iso, out = Iso(572, 98, 21.5), []
    c = TILES['sky']
    out.append(iso.box(-.6, -.6, -.5, 12.4, 12, .5, pal['ground'], pal))
    lanes = [1.2, 5.2, 9.2]
    for k in lanes:
        out.append(iso.top(-.6, k, 0, 12.4, 1.1, pal['road']) + iso.top(k, -.6, 0, 1.1, 12, pal['road']))
    for i, k in enumerate(lanes):
        out.append(iso.move(iso.car(TILES[['coral', 'saffron', 'rose'][i]], pal, 1.1), (-.6, k + .3), (10.6, k + .3), 7 + i * 2, i))
        out.append(iso.move(iso.car(TILES[['cobalt', 'emerald', 'saffron'][i]], pal, 1.1, axis='y'), (k + .3, -.6), (k + .3, 10.2), 9 + i, i * 3))
    for i, x in enumerate(lanes):
        for j, y in enumerate(lanes):
            px, py = iso.at(x + 1.3, y + 1.3)
            out.append(f'<path d="M{px:.0f} {py:.0f}v-24" stroke="{pal["line"]}" stroke-width="3"/><circle cx="{px:.0f}" cy="{py - 26:.0f}" r="5.5" fill="#35e08c"><animate attributeName="fill" values="#35e08c;#35e08c;#ff4b3a;#ff4b3a" keyTimes="0;.5;.5;1" calcMode="discrete" dur="6s" begin="-{(i + j) * 1.1:.1f}s" repeatCount="indefinite"/></circle>')
    bx, by = iso.at(3.7, 3.9)
    mast = shade(TILES['saffron'], 1)
    out.append(f'<g transform="translate({bx:.0f} {by:.0f})" stroke="{mast}" stroke-width="4" fill="none"><path d="M-6 0V-88M6 0V-88M-6-8L6-24-6-40 6-56-6-72 6-84"  stroke-width="3"/><g><path d="M-38-90H96M0-112L96-90M0-112L-38-90M0-88V-112" stroke-width="3.4"/><path d="M78-90V-54" stroke-width="2"/><rect x="66" y="-54" width="24" height="16" fill="{TILES["coral"]}" stroke="none"/><rect x="-42" y="-92" width="16" height="14" fill="#6b7296" stroke="none"/></g></g>')
    return card(pal, c, 'UrbaIQ', ['Traffic lights that learn alone', 'and talk to their neighbours.', 'Does it help? Testing now.'], '16',
                'intersections in the first test city', ''.join(out), 'UrbaIQ: traffic lights that learn alone and talk to their neighbours, in progress')


LINES = [
    ('Data engineering', 'rose', [('Spark', 'Dams'), ('Dagster', 'Dams'), ('DuckDB', 'Battery'), ('Kafka', 'Card fraud'), ('Docker', 'EliteRentals'), ('GitHub CI', '9 projects')]),
    ('Machine learning', 'coral', [('Python', 'Dams'), ('LightGBM', 'Fall Radar'), ('scikit-learn', 'Credit risk'), ('Optimisation', 'Battery'), ('Gemini', 'SmartCompta'), ('PyTorch', 'UrbaIQ')]),
    ('Databases', 'saffron', [('PostgreSQL', 'UniMaster'), ('MySQL', 'SEMS'), ('Redis', 'Card fraud'), ('Cassandra', 'Labs'), ('MongoDB', 'Labs'), ('Neo4j', 'Labs')]),
    ('Back end', 'emerald', [('Node.js', 'UniMaster'), ('Spring Boot', 'Card fraud'), ('Struts 2', 'Safar'), ('ASP.NET', 'Maâlem'), ('Django', 'LibraX'), ('FastAPI', 'Wikipedia')]),
    ('Web, mobile, cloud', 'cobalt', [('React', 'CampusNexus'), ('TypeScript', 'EduConnect'), ('Expo', 'EduConnect'), ('three.js', 'Maâlem'), ('Canvas', 'Solar System'), ('Azure', 'Pharmacy')]),
]


def metro(pal):
    """Skills as a tram network. Under each stop, a project that uses it."""
    W2, H2 = 840, 740
    night = pal['name'] == 'night'
    bg, text, soft = ('#0d1533', '#fff8ea', '#b9c2e8') if night else ('#fff6e4', '#121a3a', '#4b557d')
    out = [f'<rect width="{W2}" height="{H2}" rx="24" fill="{bg}"/>', SIGN.draw('Tram map', 36, 66, 36, text), BODY.draw('Under each stop, a project that uses it', 37, 98, 20, soft)]
    xs = [88 + 133 * i for i in range(6)]
    for i, (name, color, stops) in enumerate(LINES):
        y = 172 + 118 * i
        col = TILES[color]
        path = f'M-20 {y - 24}H8Q26 {y - 24} 34 {y - 12}T60 {y}H776Q792 {y} 800 {y + 12}T826 {y + 24}H870'
        out.append(f'<path d="{path}" fill="none" stroke="{col}" stroke-width="13"/>')
        back = ' keyPoints="1;0" keyTimes="0;1" calcMode="linear"' if i % 2 else ''
        body = '#fff' if night else '#121a3a'
        out.append(f'<g><rect x="-26" y="-8.5" width="52" height="17" rx="6" fill="{body}"/>' + ''.join(f'<rect x="{x}" y="-4.5" width="9" height="8" rx="2" fill="{col}"/>' for x in (-19, -5, 9))
                   + f'<animateMotion path="{path}" dur="{13 + i * 3}s" begin="-{i * 4 + 5}s" repeatCount="indefinite" rotate="auto"{back}/></g>')
        for x, (stop, project) in zip(xs, stops):
            out.append(f'<circle cx="{x}" cy="{y}" r="11.5" fill="{bg}" stroke="{text}" stroke-width="5"/>')
            out.append(BODY.draw(stop, x, y + 38, 20, text, 'middle') + BODY.draw(project, x, y + 60, 17, soft, 'middle'))
        wide = BODY.width(name, 17) + 24
        out.append(f'<rect x="{804 - wide:.0f}" y="{y - 47}" width="{wide:.0f}" height="28" rx="14" fill="{col}"/>')
        out.append(BODY.draw(name, 792, y - 27, 17, '#ffffff' if color == 'cobalt' else '#1a1206', 'end'))
    return svg(W2, H2, f'<g clip-path="url(#r)">{"".join(out)}</g>', legend(), defs=f'<clipPath id="r"><rect width="{W2}" height="{H2}" rx="24"/></clipPath>')


def legend():
    return 'Tram map of skills, with a project for each. ' + '. '.join(f'{n}: ' + ', '.join(f'{s} ({p})' for s, p in stops) for n, _, stops in LINES)


if __name__ == '__main__':
    for pal in (NIGHT, DAY):
        for draw in (dams, cards, battery, radar, safar, educonnect, smartcompta, wikimedia, solar, pharmacy, unimaster, maalem, urbaiq, metro):
            (HERE.parent / 'assets' / f'{draw.__name__}-{pal["name"]}.svg').write_text(draw(pal))
