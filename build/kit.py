"""Small drawing kit: text as outlines, an oblique 3D projection, boxes, and two palettes."""
import math
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = Path(__file__).parent

# GitHub shows README images in a sandbox that cannot load fonts, so every
# letter is written as an outline.
class Font:
    def __init__(self, file):
        self.font = TTFont(HERE / 'fonts' / file)
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upm = self.font['head'].unitsPerEm

    def width(self, text, size, track=0):
        return sum(self.glyphs[self.cmap[ord(ch)]].width * size / self.upm + track for ch in text) - track

    def draw(self, text, x, y, size, fill, anchor='start', track=0, extra=''):
        x -= {'start': 0, 'middle': .5, 'end': 1}[anchor] * self.width(text, size, track)
        scale, out = size / self.upm, []
        for ch in text:
            glyph = self.glyphs[self.cmap[ord(ch)]]
            pen = SVGPathPen(self.glyphs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'))
            glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
            out.append(pen.getCommands())
            x += glyph.width * scale + track
        return f'<path fill="{fill}" {extra} d="{"".join(out)}"/>'


SIGN = Font('dela-gothic-one-latin-400-normal.woff')
BODY = Font('onest-latin-600-normal.woff')

TILES = {'cobalt': '#2f6bff', 'emerald': '#12a57a', 'saffron': '#ffb21e', 'coral': '#ff5a3c', 'rose': '#ff5fa2', 'sky': '#27b9e6'}

NIGHT = dict(name='night', sky=['#050b1f', '#10204d', '#7b2f5b', '#ff7a45'], ground='#101a3a', edge='#070d22', road='#1b2750',
             line='#5f74b8', sea='#122452', shine='#ff9d5c', plaster=['#d9c6b0', '#8d7f93'], left=.58, right=.36, lit='#ffd879',
             dark='#1a2147', text='#fff6e6', soft='#c3cbec', card='#0a1230', far='#1a1c48', glass='#33408a')
DAY = dict(name='day', sky=['#4fb4f0', '#9ddcf7', '#ffe9c4', '#ffd29a'], ground='#efdcbb', edge='#c79f6d', road='#d5bd96',
           line='#fff8ea', sea='#2f9fc9', shine='#ffffff', plaster=['#fff6e4', '#e6cda6'], left=.86, right=.68, lit='#4b6a86',
           dark='#5f7f98', text='#14204a', soft='#43507c', card='#fff3dc', far='#8fb7cf', glass='#7fa5bf')


def shade(color, k):
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    f = (lambda v: v * k) if k <= 1 else (lambda v: v + (255 - v) * (k - 1))
    return '#%02x%02x%02x' % tuple(int(min(255, f(v))) for v in (r, g, b))


class Iso:
    """x runs right and slightly down, y runs left and down, z is up."""
    XX, XY, YX, YY = .92, .30, -.75, .50

    def __init__(self, ox, oy, unit):
        self.ox, self.oy, self.u = ox, oy, unit

    def at(self, x, y, z=0):
        return (self.ox + (x * self.XX + y * self.YX) * self.u, self.oy + (x * self.XY + y * self.YY - z) * self.u)

    def poly(self, points, fill, extra=''):
        d = 'L'.join(f'{px:.1f} {py:.1f}' for px, py in (self.at(*p) for p in points))
        return f'<path d="M{d}Z" fill="{fill}" {extra}/>'

    def top(self, x, y, z, w, d, fill, extra=''):
        return self.poly([(x, y, z), (x + w, y, z), (x + w, y + d, z), (x, y + d, z)], fill, extra)

    def front(self, x, y, z, w, h, fill, extra=''):
        """Wall facing the viewer's left (+y side)."""
        return self.poly([(x, y, z), (x + w, y, z), (x + w, y, z + h), (x, y, z + h)], fill, extra)

    def side(self, x, y, z, d, h, fill, extra=''):
        """Wall facing the viewer's right (+x side)."""
        return self.poly([(x, y, z), (x, y + d, z), (x, y + d, z + h), (x, y, z + h)], fill, extra)

    def box(self, x, y, z, w, d, h, color, pal, roof=None):
        return (self.front(x, y + d, z, w, h, shade(color, pal['left'])) + self.side(x + w, y, z, d, h, shade(color, pal['right']))
                + self.top(x, y, z + h, w, d, roof or color))

    def star(self, x, y, z, r, fill, extra=''):
        """Khatam: the eight-pointed star of Moroccan zellige, lying flat."""
        points = []
        for i in range(16):
            a, k = math.pi / 8 * i, r if i % 2 == 0 else r * .765
            points.append((x + math.cos(a) * k, y + math.sin(a) * k, z))
        return self.poly(points, fill, extra)

    def windows(self, x, y, w, h, pal, rng, facing='front', step=.5, z0=.35, chance=.55, size=(.2, .3)):
        out, n, rows = [], max(1, round(w / step)), max(1, int((h - z0) / .6))
        for i in range(n):
            for j in range(rows):
                p, z = (i + .5) * w / n - size[0] / 2, z0 + j * .6
                on = rng.random() < chance
                cls = f'class="w w{rng.randrange(5)}"' if on and rng.random() < .35 else ''
                fill = pal['lit'] if on else pal['dark']
                out.append(self.front(x + p, y, z, size[0], size[1], fill, cls) if facing == 'front'
                           else self.side(x, y + p, z, size[0], size[1], shade(fill, .85), cls))
        return ''.join(out)

    def move(self, body, a, b, seconds, delay=0):
        """Slide a drawing made at the origin from point a to point b, forever."""
        (ax, ay), (bx, by), (zx, zy) = self.at(*a), self.at(*b), self.at(0, 0)
        return (f'<g transform="translate({ax - zx:.1f} {ay - zy:.1f})">{body}<animateTransform attributeName="transform" type="translate" '
                f'from="{ax - zx:.1f} {ay - zy:.1f}" to="{bx - zx:.1f} {by - zy:.1f}" dur="{seconds}s" begin="-{delay}s" repeatCount="indefinite"/></g>')

    def car(self, color, pal, length=1.3, tall=.32, axis='x'):
        w, d = (length, .55) if axis == 'x' else (.55, length)
        body = self.box(0, 0, .08, w, d, tall, color, pal)
        cab = self.box(w * .22, d * .22 if axis == 'y' else .05, .08 + tall, w * .5 if axis == 'x' else .45, .45 if axis == 'x' else d * .5, .24, pal['glass'], pal, shade(color, 1.25))
        return body + cab


CSS = """
.w{animation:w 7s infinite steps(1)}.w1{animation-delay:-1.3s;animation-duration:9s}.w2{animation-delay:-4s;animation-duration:11s}.w3{animation-delay:-6s;animation-duration:8s}.w4{animation-delay:-2.6s;animation-duration:13s}
@keyframes w{0%,62%{opacity:1}63%,88%{opacity:.18}89%{opacity:1}}
.s{animation:s 5.2s infinite ease-in-out}@keyframes s{0%,55%,100%{opacity:.55}20%{opacity:1}}
.p{animation:p 2.4s infinite ease-in-out}@keyframes p{50%{opacity:.25}}
.f{animation:f 5s infinite ease-in-out}@keyframes f{50%{transform:translateY(-7px)}}
"""


def svg(w, h, body, title, css='', defs=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}"><title>{title}</title>'
            f'<style>{CSS}{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style><defs>{defs}</defs>{body}</svg>')
