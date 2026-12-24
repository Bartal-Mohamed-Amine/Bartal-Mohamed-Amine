"""The hero: the name BARTAL as six city blocks with zellige roofs, by the Atlantic."""
import random
from kit import *

LETTERS = {
    'B': ['1111.', '1...1', '1...1', '1111.', '1...1', '1...1', '1111.'],
    'A': ['.111.', '1...1', '1...1', '11111', '1...1', '1...1', '1...1'],
    'R': ['1111.', '1...1', '1...1', '1111.', '1..1.', '1...1', '1...1'],
    'T': ['11111', '..1..', '..1..', '..1..', '..1..', '..1..', '..1..'],
    'L': ['1....', '1....', '1....', '1....', '1....', '1....', '11111'],
}
COLORS = ['coral', 'saffron', 'emerald', 'cobalt', 'rose', 'sky']
W, H = 1200, 760
STEP = 6.35  # five cells and a street


def block(iso, grid, x0, height, color, pal, rng, index):
    """One letter: walls only where a cell has no neighbour, then a tiled roof."""
    rows = [r for r in grid]
    on = lambda c, r: 0 <= r < 7 and 0 <= c < 5 and rows[r][c] == '1'
    walls, roof = [], []
    cells = sorted(((c, r) for r in range(7) for c in range(5) if on(c, r)), key=lambda p: p[0] + p[1])
    plaster = pal['plaster'][0]
    for c, r in cells:
        x, y = x0 + c, r
        if not on(c, r + 1):
            walls.append(iso.front(x, y + 1, 0, 1, height, shade(plaster, pal['left'])))
            walls.append(iso.front(x, y + 1, height - .22, 1, .22, shade(color, pal['left'] + .1)))
            if rng.random() < .22:
                walls.append(iso.front(x + .3, y + 1, 0, .4, .75, shade(color, .6)))
                walls.append(iso.windows(x, y + 1, 1, height - .25, pal, rng, z0=1.1))
            else:
                walls.append(iso.windows(x, y + 1, 1, height - .25, pal, rng))
        if not on(c + 1, r):
            walls.append(iso.side(x + 1, y, 0, 1, height, shade(plaster, pal['right'])))
            walls.append(iso.side(x + 1, y, height - .22, 1, .22, shade(color, pal['right'] + .06)))
            walls.append(iso.windows(x + 1, y, 1, height - .25, pal, rng, facing='side'))
        roof.append(iso.top(x, y, height, 1.02, 1.02, color))
        delay = (x + r) * .11
        roof.append(iso.star(x + .5, y + .5, height, .44, shade(color, 1.62), f'class="s" style="animation-delay:{delay - 5.2:.2f}s"'))
        roof.append(iso.star(x + .5, y + .5, height, .2, shade(color, .55)))
    body = ''.join(walls) + ''.join(roof)
    return f'<g class="d" style="animation-delay:{index * .13:.2f}s">{body}</g>'


def skyline(pal):
    """Casablanca on the horizon: the Hassan II minaret, the Twin Center and the El Hank lighthouse."""
    y, c, out = 238, pal['far'], []
    rng = random.Random(4)
    for x in range(560, 1200, 17):
        h = rng.randint(8, 34)
        out.append(f'<rect x="{x}" y="{y - h}" width="18" height="{h + 2}" fill="{c}"/>')
    out.append(f'<path fill="{c}" d="M742 {y}V104h30V{y}ZM749 104V84h16v20ZM753 84l4-14 4 14Z"/>')
    out.append(f'<path fill="{c}" d="M880 {y}V142l13-12 13 12V{y}ZM918 {y}V142l13-12 13 12V{y}Z"/>')
    out.append(f'<path fill="{c}" d="M1096 {y}l5-104h12l5 104ZM1098 134v-6h18v6ZM1102 128v-10h10v10Z"/>')
    if pal['name'] == 'night':
        for bx, by, bh in [(752, 128, 5), (762, 128, 5), (752, 158, 5), (762, 158, 5), (887, 160, 4), (897, 176, 4), (925, 156, 4), (935, 190, 4)]:
            out.append(f'<rect class="w" x="{bx - 3}" y="{by}" width="5" height="{bh * 2}" fill="{pal["lit"]}"/>')
        out.append('<path d="M757 70L560 -20" stroke="#7dffcf" stroke-width="2.5" class="p"/>')
        out.append('<g><path d="M1107 122L700 70L700 130Z" fill="url(#beam)"/><animateTransform attributeName="transform" type="rotate" '
                   'values="-14 1107 122;10 1107 122;-14 1107 122" dur="11s" repeatCount="indefinite"/></g>')
        out.append('<circle cx="1107" cy="123" r="5" fill="#fff3c4"/>')
    return ''.join(out)


def sky(pal):
    rng, out = random.Random(9), []
    if pal['name'] == 'night':
        for _ in range(120):
            x, y, r = rng.uniform(0, W), rng.uniform(0, 190), rng.choice([.8, 1, 1.4, 2])
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" opacity="{rng.uniform(.3, .95):.2f}" {'class="w"' if rng.random() < .15 else ""}/>')
        out.append('<circle cx="1010" cy="82" r="80" fill="#ffe9b8" opacity=".12"/><circle cx="1010" cy="82" r="42" fill="#ffefc9"/>'
                   '<circle cx="996" cy="72" r="8" fill="#ecd6a4"/><circle cx="1022" cy="94" r="11" fill="#ecd6a4"/><circle cx="1026" cy="66" r="5" fill="#ecd6a4"/>')
        out.append('<g><path d="M0 0l-90 0" stroke="url(#trail)" stroke-width="3"/><circle r="2.6" fill="#fff"/>'
                   '<animateMotion path="M1250 20L380 190" dur="9s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.13;1" calcMode="linear" rotate="auto"/></g>')
    else:
        out.append('<circle cx="1010" cy="86" r="120" fill="#fff6cf" opacity=".5"/><circle cx="1010" cy="86" r="50" fill="#ffd24a"/>')
        for x, y, s, dur in [(120, 70, 1.1, 90), (520, 44, .8, 120), (860, 120, .6, 100)]:
            out.append(f'<g opacity=".92"><path transform="translate({x} {y}) scale({s})" d="M0 40a22 22 0 0 1 6-43 34 34 0 0 1 64-8 26 26 0 0 1 42 18 18 18 0 0 1-2 33Z" fill="#fff"/>'
                       f'<animateTransform attributeName="transform" type="translate" values="-60 0;70 0;-60 0" dur="{dur}s" repeatCount="indefinite"/></g>')
        for i in range(5):
            out.append(f'<g transform="translate({430 + i * 34} {150 - (i % 3) * 16})"><path d="M0 0q7-9 14 0q7-9 14 0" fill="none" stroke="#2b4a63" stroke-width="2.6" class="f"/></g>')
    return ''.join(out)


def palm(iso, x, y, pal):
    px, py = iso.at(x, y)
    leaf = shade(TILES['emerald'], .8 if pal['name'] == 'night' else 1)
    fronds = ''.join(f'<path d="M0 0Q{dx * .6} {dy - 9} {dx} {dy}Q{dx * .5} {dy - 3} 0 0" fill="{leaf}"/>' for dx, dy in [(-19, 5), (-15, -6), (-5, -12), (7, -12), (16, -5), (19, 6)])
    return f'<g transform="translate({px:.1f} {py:.1f})"><path d="M-2 0Q1-16 0-32L3-32Q4-14 2 0Z" fill="{shade("#8a5a34", pal["left"] + .2)}"/><g transform="translate(1.5 -32)">{fronds}</g></g>'


def hero(pal):
    rng = random.Random(21)
    iso = Iso(258, 222, 25.2)
    a, b, c, d = pal['sky']
    defs = (f'<linearGradient id="sky" x2="0" y2="1"><stop stop-color="{a}"/><stop offset=".45" stop-color="{b}"/><stop offset=".8" stop-color="{c}"/><stop offset="1" stop-color="{d}"/></linearGradient>'
            f'<linearGradient id="sea" x2="0" y2="1"><stop stop-color="{shade(pal["shine"], .8)}"/><stop offset=".1" stop-color="{pal["sea"]}"/><stop offset="1" stop-color="{shade(pal["sea"], .55)}"/></linearGradient>'
            '<linearGradient id="beam"><stop stop-color="#fff3c4" stop-opacity="0"/><stop offset="1" stop-color="#fff3c4" stop-opacity=".5"/></linearGradient>'
            '<linearGradient id="trail"><stop stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>'
            f'<clipPath id="r"><rect width="{W}" height="{H}" rx="28"/></clipPath>')
    out = [f'<rect width="{W}" height="240" fill="url(#sky)"/>', sky(pal), skyline(pal), f'<rect y="238" width="{W}" height="{H - 238}" fill="url(#sea)"/>']
    for i in range(46):
        x, y = rng.uniform(0, W), 246 + rng.random() ** 1.6 * 500
        if x < 560 and y > 540:
            continue
        out.append(f'<rect class="w w{i % 5}" x="{x:.0f}" y="{y:.0f}" width="{rng.uniform(14, 60):.0f}" height="2.5" rx="1.2" fill="{pal["shine"]}" opacity=".35"/>')
    # a fishing boat
    out.append(f'<g><g class="f"><path d="M0 0h54l-10 15H9Z" fill="{TILES["coral"]}"/><path d="M24-2V-34L46-6Z" fill="#fff6e6"/><path d="M21-2V-26L6-6Z" fill="{TILES["saffron"]}"/></g>'
               '<animateMotion path="M1010 296L1130 330L1010 296" dur="60s" repeatCount="indefinite"/></g>')

    # the peninsula
    X0, X1, Y0, Y1 = -2.2, 38, -2.6, 10.6
    out += [iso.front(X0, Y1, -1.1, X1 - X0, 1.1, pal['edge']), iso.side(X1, Y0, -1.1, Y1 - Y0, 1.1, shade(pal['edge'], .7)), iso.top(X0, Y0, 0, X1 - X0, Y1 - Y0, pal['ground'])]
    for x in range(-2, 38):
        for y in (7.35, 10.1):
            if x % 2 == 0:
                out.append(iso.star(x + .5, y, 0, .2, shade(pal['ground'], 1.3 if pal['name'] == 'night' else .88)))
    out.append(iso.top(X0, -1.75, 0, X1 - X0, 1.25, pal['road']))
    out.append(iso.top(X0, 7.75, 0, X1 - X0, 1.95, pal['road']))
    for x in range(-2, 38, 2):
        out.append(iso.top(x, 8.68, 0, 1, .09, pal['line']))
    for i in range(5):
        out.append(iso.top(i * STEP + 5.1, -.5, 0, 1.15, 8.3, pal['road']))

    for color, t, dl, rev in [('sky', 17, 3, 0), ('saffron', 21, 11, 0), ('rose', 19, 15, 0)]:
        out.append(iso.move(iso.car(TILES[color], pal), (X0, -1.4), (X1 - 1.4, -1.4), t, dl))

    heights = [1.95, 2.2, 1.9, 2.25, 1.95, 2.15]
    for i, ch in enumerate('BARTAL'):
        out.append(block(iso, LETTERS[ch], i * STEP, heights[i], TILES[COLORS[i]], pal, rng, i))
        if i < 5:
            out.append(iso.move(iso.car(TILES[COLORS[(i + 3) % 6]], pal, 1.1, axis='y'), (i * STEP + 5.4, -1), (i * STEP + 5.4, 7.2), 9 + i, i * 2.3))
    for x in range(-2, 36, 3):
        out.append(palm(iso, x + .5, 7.5, pal))

    for hx, hy, hw, hd, hh, col in [(36.7, .2, 1, 1.5, 1.1, 'saffron'), (36.7, 2.4, 1, 1.2, .8, 'emerald'), (36.7, 4.3, 1, 1.6, 1.3, 'coral')]:
        out.append(iso.box(hx, hy, 0, hw, hd, hh, pal['plaster'][0], pal, TILES[col]))
        out.append(iso.windows(hx, hy + hd, hw, hh, pal, rng, z0=.3) + iso.windows(hx + hw, hy, hd, hh, pal, rng, facing='side', z0=.3))

    # the red tram, then traffic the other way
    tram = ''.join(iso.box(k * 2.7, 0, .12, 2.55, .75, .95, TILES['coral'], pal, '#fff2df') +
                   ''.join(iso.front(k * 2.7 + .2 + j * .58, .75, .5, .42, .38, pal['lit'] if pal['name'] == 'night' else '#dff3ff') for j in range(4)) for k in range(3))
    out.append(iso.move(tram, (X0 - 1, 7.8), (X1 - 7.6, 7.8), 26, 9))
    for color, t, dl in [('emerald', 20, 4), ('saffron', 24, 13), ('cobalt', 18, 16)]:
        out.append(iso.move(iso.car(TILES[color], pal), (X1 - 1.4, 9), (X0, 9), t, dl))

    # name plate
    out.append(SIGN.draw('Mohamed Amine', 44, 628, 52, pal['text'] if pal['name'] == 'night' else '#ffffff'))
    line = '#ffd879' if pal['name'] == 'night' else '#fff3c9'
    out.append(BODY.draw('I build data and AI products,', 46, 673, 31, line))
    out.append(BODY.draw('and the software around them.', 46, 713, 31, line))
    css = '.d{animation:d 1.1s both cubic-bezier(.2,1.5,.4,1)}@keyframes d{from{transform:translateY(-70px)}}'
    return svg(W, H, f'<g clip-path="url(#r)">{"".join(out)}</g>', 'BARTAL written as six city blocks with Moroccan tiled roofs. Mohamed Amine: I build data and AI products, and the software around them.', css, defs)


if __name__ == '__main__':
    for pal in (NIGHT, DAY):
        (HERE.parent / 'assets' / f'city-{pal["name"]}.svg').write_text(hero(pal))
