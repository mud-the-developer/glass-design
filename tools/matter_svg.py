#!/usr/bin/env python3
"""Matter Design surfaces as plain SVG (standard library only).

Each material is a stack of ordinary paths, gradients and blurs, so the output
stays editable and renders the same in browsers, librsvg and vector editors.
Text, marks and connectors are drawn by the caller, after and outside a surface.
"""
import math
from xml.sax.saxutils import escape

INK, MUTED, CANVAS, PARENT, HAIR, SURFACE, EDGE = '#17191C', '#454A52', '#E3E6EA', '#F7F8FA', '#C3C8CF', '#FFFFFF', '#707780'
MODES = {'soft': (EDGE, 2), 'balanced': (EDGE, 2.5), 'sharp': (MUTED, 3)}
FAMILIES = {
    'matte': ('soft-clay', 'matte-ceramic', 'satin-metal'),
    'polished': ('mirror-chrome', 'liquid-chrome', 'glossy-enamel'),
    'glassy': ('silver-glass', 'frosted-glass', 'liquid-glass'),
}
# Default corner radius as a fraction of the shorter side.
RADIUS = {'flat': .14, 'soft-clay': .30, 'matte-ceramic': .18, 'satin-metal': .14, 'mirror-chrome': .20,
          'liquid-chrome': .30, 'glossy-enamel': .22, 'silver-glass': .16, 'frosted-glass': .22, 'liquid-glass': .26}


def f(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.')


class Shape:
    """A rounded box, or an organic blob inscribed in the same box when `blob` > 0."""

    def __init__(self, x, y, w, h, r=None, blob=0, seed=1):
        self.x, self.y, self.w, self.h, self.blob, self.seed = x, y, w, h, blob, seed
        self.s = min(w, h)
        self.r = r

    def radius(self, material):
        return self.r if self.r is not None else RADIUS[material] * self.s

    def d(self, r, inset=0):
        x, y, w, h = self.x + inset, self.y + inset, self.w - 2 * inset, self.h - 2 * inset
        if self.blob:
            return self._blob(x, y, w, h)
        r = max(0, min(r - inset, w / 2, h / 2))
        k = r * .4477  # cubic control offset for a quarter circle
        return (f'M{f(x + r)} {f(y)}H{f(x + w - r)}C{f(x + w - k)} {f(y)} {f(x + w)} {f(y + k)} {f(x + w)} {f(y + r)}'
                f'V{f(y + h - r)}C{f(x + w)} {f(y + h - k)} {f(x + w - k)} {f(y + h)} {f(x + w - r)} {f(y + h)}'
                f'H{f(x + r)}C{f(x + k)} {f(y + h)} {f(x)} {f(y + h - k)} {f(x)} {f(y + h - r)}'
                f'V{f(y + r)}C{f(x)} {f(y + k)} {f(x + k)} {f(y)} {f(x + r)} {f(y)}Z')

    def _blob(self, x, y, w, h):
        cx, cy, n, pts = x + w / 2, y + h / 2, 10, []
        for i in range(n):
            a = 2 * math.pi * i / n
            # Superellipse radius, pulled in and out by two fixed harmonics.
            c, s_ = abs(math.cos(a)), abs(math.sin(a))
            rad = (c ** 3.2 + s_ ** 3.2) ** (-1 / 3.2)
            rad *= 1 - self.blob * (.5 + .5 * math.sin(3 * a + self.seed) * math.cos(2 * a + 1.7 * self.seed))
            pts.append((cx + rad * w / 2 * math.cos(a), cy + rad * h / 2 * math.sin(a)))
        d = f'M{f(pts[0][0])} {f(pts[0][1])}'
        for i in range(n):  # closed Catmull-Rom spline as cubic segments
            p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
            d += (f'C{f(p1[0] + (p2[0] - p0[0]) / 6)} {f(p1[1] + (p2[1] - p0[1]) / 6)} '
                  f'{f(p2[0] - (p3[0] - p1[0]) / 6)} {f(p2[1] - (p3[1] - p1[1]) / 6)} {f(p2[0])} {f(p2[1])}')
        return d + 'Z'


class Doc:
    def __init__(self, width, height, title, desc, canvas=CANVAS, contrast='balanced'):
        self.edge, self.line = MODES[contrast]
        self.w, self.h, self.title, self.desc, self.canvas = width, height, title, desc, canvas
        self.defs, self.body, self.cache, self.n = [], [], {}, 0

    def add(self, *parts):
        self.body.extend(parts)

    def _def(self, key, make):
        if key not in self.cache:
            self.n += 1
            self.cache[key] = f'd{self.n}'
            self.defs.append(make(self.cache[key]))
        return self.cache[key]

    def blur(self, sd):
        sd = max(.3, round(sd, 1))
        return self._def(('blur', sd), lambda i: f'<filter id="{i}" x="-60%" y="-60%" width="220%" height="220%">'
                                                 f'<feGaussianBlur stdDeviation="{sd}"/></filter>')

    def grad(self, stops, x2=0, y2=1, x1=0, y1=0):
        """Stops: 'offset color [opacity]' strings; gradient spans the shape's bounding box."""
        def make(i):
            out = f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
            for stop in stops:
                o, c, *a = stop.split()
                out += f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a[0]}"' if a else '') + '/>'
            return out + '</linearGradient>'
        return self._def(('grad', tuple(stops), x1, y1, x2, y2), make)

    def clip(self, d):
        return self._def(('clip', d), lambda i: f'<clipPath id="{i}"><path d="{d}" clip-rule="evenodd"/></clipPath>')

    def brush(self):
        # Long horizontal streaks: low frequency along x, high along y.
        return self._def('brush', lambda i: f'<filter id="{i}" x="0" y="0" width="100%" height="100%">'
                         '<feTurbulence type="fractalNoise" baseFrequency="0.002 1.4" numOctaves="2" seed="7"/>'
                         '<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.1 0 0 0 -0.4"/>'
                         '<feComposite in2="SourceGraphic" operator="in"/></filter>')

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}" role="img" aria-labelledby="title desc">\n'
                f'<title id="title">{escape(self.title)}</title>\n<desc id="desc">{escape(self.desc)}</desc>\n'
                f'<defs>\n' + '\n'.join(self.defs) + '\n</defs>\n' + '\n'.join(self.body) + '\n</svg>\n')


def _shadow(doc, d, dy, sd, opacity, dx=0, color='#16202B'):
    return (f'<path d="{d}" transform="translate({f(dx)} {f(dy)})" fill="{color}" opacity="{opacity}" '
            f'filter="url(#{doc.blur(sd)})"/>')


def _inner(doc, d, clip, color, width, sd, opacity, dx=0, dy=0):
    """A blurred stroke clipped to the shape: light or shade that hugs the inside edge."""
    return (f'<g clip-path="url(#{clip})"><path d="{d}" transform="translate({f(dx)} {f(dy)})" fill="none" stroke="{color}" '
            f'stroke-width="{f(width)}" opacity="{opacity}" filter="url(#{doc.blur(sd)})"/></g>')


def surface(doc, material, shape, *, backdrop=None, tint=None, shadow=True):
    """Append one material surface. `backdrop` is the id of a clean scene group for Frosted and Liquid Glass."""
    if material not in RADIUS:
        raise ValueError(f'unknown material: {material}')
    s, r = shape.s, shape.radius(material)
    d = shape.d(r)
    out = [f'<g data-material="{material}">']
    add = out.append

    if material == 'flat':
        add(f'<path d="{d}" fill="{tint or "#FFFFFF"}" stroke="{HAIR}"/>')

    elif material == 'matte-ceramic':
        if shadow:
            add(_shadow(doc, d, s * .05, s * .06, .10))
            add(_shadow(doc, d, 1.5, 1.4, .14))
        face = doc.grad(['0 #FEFEFD', '1 #F0F1F2'])
        add(f'<path d="{d}" fill="{tint or f"url(#{face})"}"/>')
        edge = doc.grad(['0 #FFFFFF', '.5 #E4E6E9', '1 #C5C9CE'])
        add(f'<path d="{shape.d(r, .5)}" fill="none" stroke="url(#{edge})"/>')

    elif material == 'soft-clay':
        clip = doc.clip(d)
        if shadow:
            add(_shadow(doc, d, -s * .05, s * .06, .95, dx=-s * .04, color='#FFFFFF'))
            add(_shadow(doc, d, s * .09, s * .08, .20, dx=s * .05))
        face = doc.grad(['0 #F3F4F6', '1 #DADDE2'], x2=1, y2=1)
        add(f'<path d="{d}" fill="{tint or f"url(#{face})"}"/>')
        add(_inner(doc, d, clip, '#FFFFFF', s * .12, s * .05, .85, dx=s * .03, dy=s * .04))
        add(_inner(doc, d, clip, '#7C8794', s * .12, s * .06, .38, dx=-s * .03, dy=-s * .04))

    elif material == 'satin-metal':
        clip = doc.clip(d)
        if shadow:
            add(_shadow(doc, d, s * .045, s * .045, .20))
            add(_shadow(doc, d, 1.5, 1.2, .22))
        face = doc.grad(['0 #D6D9DD', '.16 #EEF0F1', '.46 #C4C8CD', '.76 #ABB0B6', '1 #CDD0D4'])
        add(f'<path d="{d}" fill="url(#{face})"/>')
        add(f'<g clip-path="url(#{clip})"><rect x="{f(shape.x)}" y="{f(shape.y)}" width="{f(shape.w)}" height="{f(shape.h)}" '
            f'fill="#FFFFFF" opacity=".3" filter="url(#{doc.brush()})"/></g>')
        edge = doc.grad(['0 #FFFFFF .95', '.25 #FFFFFF .25', '.75 #5E666F .25', '1 #5E666F .8'])
        add(f'<path d="{shape.d(r, .7)}" fill="none" stroke="url(#{edge})" stroke-width="1.4"/>')

    elif material == 'mirror-chrome':
        b = max(2, s * .035)  # bevel width
        x, y, w, h = shape.x, shape.y, shape.w, shape.h
        if shadow:
            add(_shadow(doc, d, s * .04, s * .03, .34))
        rim = doc.grad(['0 #FFFFFF', '.14 #B9C0C8', '.42 #262B31', '.6 #3A4048', '.86 #C4CAD1', '1 #FFFFFF'])
        add(f'<path d="{d}" fill="url(#{rim})"/>')
        inner = shape.d(r, b)
        clip = doc.clip(inner)
        # The room reflects as a dark U around a bright window; hard edges are what make it a mirror.
        room = doc.grad(['0 #9AA2AB', '.3 #3A4047', '.72 #15191D', '.84 #4C545D', '.94 #C2C8CE', '1 #F4F6F7'])
        sky = doc.grad(['0 #F2F4F6', '.25 #FFFFFF', '1 #D3D9DF'])
        l0, l1, r0, r1 = x + b + s * .012, x + b + s * .075, x + w - b - s * .012, x + w - b - s * .075
        yh, k = y + h * .74, s * .12
        window = (f'M{f(l0)} {f(y - 4)}C{f(l0)} {f(y + h * .3)} {f(l1)} {f(y + h * .38)} {f(l1)} {f(yh - k)}'
                  f'Q{f(l1)} {f(yh)} {f(l1 + k)} {f(yh + s * .015)}Q{f(x + w / 2)} {f(yh + s * .07)} {f(r1 - k)} {f(yh + s * .015)}'
                  f'Q{f(r1)} {f(yh)} {f(r1)} {f(yh - k)}C{f(r1)} {f(y + h * .38)} {f(r0)} {f(y + h * .3)} {f(r0)} {f(y - 4)}Z')
        add(f'<path d="{inner}" fill="url(#{room})"/>')
        add(f'<g clip-path="url(#{clip})"><path d="{window}" fill="url(#{sky})"/>'
            f'<path d="M{f(x + w * .2)} {f(y + h * .40)}V{f(y + h * .24)}Q{f(x + w * .2)} {f(y + h * .13)} {f(x + w * .2 + s * .11)} {f(y + h * .13)}h{f(s * .14)}" '
            f'fill="none" stroke="#FFFFFF" stroke-width="{f(max(1.5, s * .03))}" stroke-linecap="round"/></g>')
        add(f'<path d="{inner}" fill="none" stroke="#14181C" stroke-opacity=".55" stroke-width=".8"/>')

    elif material == 'liquid-chrome':
        blob = shape if shape.blob or shape.r is not None else Shape(shape.x, shape.y, shape.w, shape.h, blob=.16, seed=shape.seed)
        d = blob.d(r)
        clip = doc.clip(d)
        x, y, w, h = shape.x, shape.y, shape.w, shape.h
        if shadow:
            add(_shadow(doc, d, s * .06, s * .045, .30))
        base = doc.grad(['0 #FFFFFF', '.3 #C9CFD6', '.62 #7B838D', '1 #E4E7EA'], x2=.6, y2=1)
        add(f'<path d="{d}" fill="url(#{base})"/>')
        add(f'<g clip-path="url(#{clip})">'
            # one continuous dark fold, a reflected floor and two bright sweeps
            f'<path d="M{f(x - w * .1)} {f(y + h * .62)}C{f(x + w * .25)} {f(y + h * .30)} {f(x + w * .45)} {f(y + h * .86)} {f(x + w * 1.1)} {f(y + h * .40)}'
            f'V{f(y + h * .62)}C{f(x + w * .55)} {f(y + h * 1.08)} {f(x + w * .30)} {f(y + h * .52)} {f(x - w * .1)} {f(y + h * .86)}Z" '
            f'fill="#181C21" opacity=".9" filter="url(#{doc.blur(s * .035)})"/>'
            f'<path d="M{f(x - w * .1)} {f(y + h * .30)}C{f(x + w * .30)} {f(y + h * .02)} {f(x + w * .55)} {f(y + h * .50)} {f(x + w * 1.1)} {f(y + h * .12)}" '
            f'fill="none" stroke="#FFFFFF" stroke-width="{f(s * .16)}" opacity=".95" filter="url(#{doc.blur(s * .04)})"/>'
            f'<path d="M{f(x + w * .05)} {f(y + h * .98)}C{f(x + w * .35)} {f(y + h * .78)} {f(x + w * .65)} {f(y + h * 1.02)} {f(x + w * .95)} {f(y + h * .80)}" '
            f'fill="none" stroke="#F4F6F8" stroke-width="{f(s * .09)}" opacity=".9" filter="url(#{doc.blur(s * .03)})"/>'
            f'<ellipse cx="{f(x + w * .30)}" cy="{f(y + h * .22)}" rx="{f(w * .09)}" ry="{f(h * .035)}" fill="#FFFFFF" '
            f'transform="rotate(-18 {f(x + w * .30)} {f(y + h * .22)})" filter="url(#{doc.blur(s * .008)})"/></g>')
        add(_inner(doc, d, clip, '#0E1216', s * .05, s * .015, .55))
        edge = doc.grad(['0 #FFFFFF .9', '.5 #FFFFFF .1', '1 #FFFFFF .75'], x2=1, y2=1)
        add(f'<path d="{blob.d(r, .7)}" fill="none" stroke="url(#{edge})" stroke-width="1.4"/>')

    elif material == 'glossy-enamel':
        clip = doc.clip(d)
        x, y, w, h = shape.x, shape.y, shape.w, shape.h
        if shadow:
            add(_shadow(doc, d, s * .06, s * .055, .18))
            add(_shadow(doc, d, 1.5, 1.4, .18))
        if tint:
            add(f'<path d="{d}" fill="{tint}"/>')
            body = doc.grad(['0 #FFFFFF .25', '.55 #FFFFFF 0', '1 #10161D .12'])
        else:
            body = doc.grad(['0 #F4F5F7', '.55 #E9EBEE', '1 #CDD2D8'])
        add(f'<path d="{d}" fill="url(#{body})"/>')
        sheen = doc.grad(['0 #FFFFFF .85', '1 #FFFFFF .12'])
        # One reflection with a crisp curved lower edge: the only hard line on the face.
        add(f'<g clip-path="url(#{clip})"><path d="M{f(x)} {f(y)}H{f(x + w)}V{f(y + h * .30)}Q{f(x + w / 2)} {f(y + h * .52)} {f(x)} {f(y + h * .30)}Z" '
            f'fill="url(#{sheen})"/></g>')
        add(f'<path d="{shape.d(r, .4)}" fill="none" stroke="#9BA2AA" stroke-opacity=".75" stroke-width=".8"/>')

    elif material == 'silver-glass':
        # Signature: bright upper and lower rims, darker lateral rims, one shallow silver face.
        face = doc.grad(['0 #F7F7F7', '.38 #EFEFEF', '.80 #DEDEDE', '1 #E9E9E9'])
        rim = doc.grad(['0 #FFFFFF', '.12 #F4F4F4', '.36 #A6A6A6', '.64 #A6A6A6', '.89 #EDEDED', '1 #FBFBFB'])
        if shadow:
            add(_shadow(doc, d, s * .03, s * .03, .10))
        add(f'<path d="{d}" fill="url(#{face})" stroke="#676767" stroke-width="1.15"/>')
        add(f'<path d="{shape.d(r, 1.5)}" fill="none" stroke="url(#{rim})" stroke-width="1.6"/>')

    elif material == 'frosted-glass':
        clip = doc.clip(d)
        if shadow:
            add(_shadow(doc, d, s * .04, s * .05, .13))
        if backdrop:
            add(f'<g clip-path="url(#{clip})"><use href="#{backdrop}" xlink:href="#{backdrop}" filter="url(#{doc.blur(max(3, s * .05))})"/></g>')
        veil = doc.grad(['0 #FFFFFF .58', '1 #F4F6F8 .36'] if backdrop else ['0 #FFFFFF', '1 #F7F8FA'])
        add(f'<path d="{d}" fill="url(#{veil})"/>')
        edge = doc.grad(['0 #FFFFFF .95', '.5 #FFFFFF .35', '1 #FFFFFF .6'])
        add(f'<path d="{shape.d(r, .6)}" fill="none" stroke="url(#{edge})" stroke-width="1.2"/>')
        add(f'<path d="{d}" fill="none" stroke="#5B6470" stroke-opacity=".28" stroke-width=".7"/>')

    elif material == 'liquid-glass':
        clip = doc.clip(d)
        cx, cy = shape.x + shape.w / 2, shape.y + shape.h / 2
        lip = s * .11
        ring = doc.clip(d + shape.d(r, lip))
        if shadow:
            add(_shadow(doc, d, s * .06, s * .05, .16))
        if backdrop:
            def sample(scale, clip_id, sd=0):
                flt = f' filter="url(#{doc.blur(sd)})"' if sd else ''
                return (f'<g clip-path="url(#{clip_id})"><use href="#{backdrop}" xlink:href="#{backdrop}" '
                        f'transform="translate({f(cx)} {f(cy)}) scale({scale}) translate({f(-cx)} {f(-cy)})"{flt}/></g>')
            add(sample(1.05, clip))        # the thick centre magnifies slightly
            add(sample(.80, ring, .6))     # the lip compresses the scene, so a line bends at the rim
        add(f'<path d="{d}" fill="#FFFFFF" fill-opacity="{.10 if backdrop else 1}"/>')
        add(_inner(doc, d, clip, '#0B1620', s * .07, s * .035, .22, dx=-s * .012, dy=-s * .02))
        add(_inner(doc, d, clip, '#FFFFFF', s * .05, s * .02, .55, dx=s * .012, dy=s * .02))
        edge = doc.grad(['0 #FFFFFF 1', '.45 #FFFFFF .15', '.7 #FFFFFF .1', '1 #FFFFFF .85'], x2=1, y2=1)
        add(f'<path d="{shape.d(r, .8)}" fill="none" stroke="url(#{edge})" stroke-width="1.6"/>')
        add(f'<path d="{d}" fill="none" stroke="#3B4652" stroke-opacity=".30" stroke-width=".7"/>')
        if not shape.blob:
            x, y, w, h, q = shape.x, shape.y, shape.w, shape.h, max(r, s * .2)
            i = s * .07
            add(f'<path d="M{f(x + i)} {f(y + q * 1.25)}V{f(y + q)}Q{f(x + i)} {f(y + i)} {f(x + q)} {f(y + i)}H{f(x + q * 1.9)}" fill="none" stroke="#FFFFFF" '
                f'stroke-opacity=".9" stroke-width="{f(max(1.2, s * .022))}" stroke-linecap="round" filter="url(#{doc.blur(.5)})"/>')
    add(f'<path d="{d}" fill="none" stroke="{doc.edge}" stroke-width="{doc.line}"/>')
    out.append('</g>')
    doc.add(''.join(out))


def text(x, y, s, size, *, weight=400, fill=INK, anchor='start'):
    s = str(s).replace('&', '&amp;').replace('<', '&lt;')
    return f'<text x="{f(x)}" y="{f(y)}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>'


FONT = 'Inter, "Noto Sans", "Helvetica Neue", Arial, sans-serif'


CHROME = ('mirror-chrome', 'liquid-chrome')
ACCENT, ACCENT_INK = '#80C5FF', '#1C4B70'
# Per scene and family: (dominant, complement). Parents, charts, text and connectors stay flat in all of them.
ASSIGN = {
    'architecture': {'matte': ('matte-ceramic', 'soft-clay'), 'polished': ('glossy-enamel', 'mirror-chrome'),
                     'glassy': ('silver-glass', 'frosted-glass')},
    'slide': {'matte': ('matte-ceramic', 'satin-metal'), 'polished': ('glossy-enamel', 'liquid-chrome'),
              'glassy': ('frosted-glass', 'liquid-glass')},
}


def backdrop(doc, traces='', under='', wave=(.78, .5, .9, .42), ident='scene'):
    """The clean scene that Frosted and Liquid Glass sample by id: canvas, opaque parents (`under`), one quiet
    change of light and optional thin traces. Nothing a reader must read belongs in it."""
    w, h = doc.w, doc.h
    a, b, c, e = (f(h * v) for v in wave)
    # A single matte tone step supplies a feature for the transmitting glass to sample.
    doc.add(f'<g id="{ident}"><rect width="{w}" height="{h}" fill="{doc.canvas}"/>{under}'
            f'<path d="M0 {a}C{f(w * .3)} {b} {f(w * .6)} {c} {w} {e}V{h}H0Z" fill="{HAIR}" opacity=".38"/>'
            + (f'<path d="{traces}" stroke="#66737F" stroke-width="4" stroke-linecap="round" fill="none"/>' if traces else '')
            + '</g>')
    return ident


def atlas(contrast='balanced'):
    doc = Doc(1536, 1000, 'Matter Design material atlas',
              'Nine material presets in three families, plus Flat. The same short trace runs under every tile.', contrast=contrast)
    tiles = [(40 + col * 496 + 36, 160 + row * 250) for col in range(3) for row in range(3)]
    scene = backdrop(doc, ''.join(f'M{x - 30} {y + 150}L{x + 230} {y + 70}' for x, y in tiles))
    doc.add(f"<g font-family='{FONT}'>")
    for col, (family, mats) in enumerate(FAMILIES.items()):
        px = 40 + col * 496
        doc.add(text(px + 36, 104, family.upper(), 44, weight=700))
        for row, m in enumerate(mats):
            y = 160 + row * 250
            surface(doc, m, Shape(px + 36, y, 200, 200), backdrop=scene)
            for i, word in enumerate(m.replace('-', ' ').title().split()):
                doc.add(text(px + 270, y + 92 + i * 34, word, 28))
    surface(doc, 'flat', Shape(1536 - 40 - 150, 40, 110, 110))
    doc.add(text(1536 - 40 - 165, 104, 'Flat', 28, anchor='end'))
    doc.add('</g>')
    return doc.svg()


def _plated(doc, material, shape, scene):
    """A surface that may carry a label: a mirror gets a flat plate, because type on a reflection is unreadable."""
    surface(doc, material, shape, backdrop=scene)
    if material in CHROME:
        i = 9
        doc.add(f'<path d="{shape.d(shape.radius(material), i)}" fill="#F6F7F8" stroke="#14181C" stroke-opacity=".5" stroke-width=".8"/>')


# Illustrative content, not a real system. Geometry is shared by every family.
ARCH_GROUPS = (('device', 'Device', 32, 32, 400, 488), ('edge', 'Edge node', 504, 32, 504, 488), ('cloud', 'Cloud', 1080, 32, 328, 488))
ARCH_NODES = (  # id, label lines, x, y, w, h, focal, model artifact
    ('camera', ('Camera',), 56, 130, 150, 68, False, False), ('imu', ('IMU',), 56, 222, 150, 68, False, False),
    ('sync', ('Sync',), 262, 176, 146, 68, False, False), ('actuator', ('Actuator',), 160, 400, 200, 68, False, False),
    ('encoder', ('Encoder',), 528, 176, 170, 68, False, False), ('model', ('Model', '8 ms per frame'), 800, 156, 184, 108, True, True),
    ('planner', ('Planner',), 800, 400, 184, 68, False, False),
    ('registry', ('Model registry',), 1112, 176, 264, 68, False, True), ('telemetry', ('Telemetry store',), 1112, 400, 264, 68, False, False),
)
ARCH_EDGES = (  # id, path, label, label x, label y, anchor, dashed
    ('camera-sync', 'M206 164H234V198H262', '', 0, 0, '', False), ('imu-sync', 'M206 256H234V222H262', '', 0, 0, '', False),
    ('sync-encoder', 'M408 210H528', '30 Hz', 468, 198, 'middle', False),
    ('encoder-model', 'M698 210H800', 'features', 749, 198, 'middle', False),
    ('model-planner', 'M892 264V400', 'detections', 906, 338, 'start', False),
    ('planner-actuator', 'M800 434H360', 'commands', 640, 422, 'middle', False),
    ('planner-telemetry', 'M984 434H1112', 'logs', 1044, 422, 'middle', False),
    ('registry-model', 'M1112 210H984', 'weights', 1044, 198, 'middle', True),
)


def architecture(family, contrast='sharp'):
    dominant, complement = ASSIGN['architecture'][family]
    doc = Doc(1440, 552, 'Streaming inference path',
              'Camera and IMU feed Sync on the device. Sync sends 30 Hz input to the Encoder on the edge node; features go to the '
              'Model, detections to the Planner, commands back to the Actuator and logs to the Telemetry store. '
              'The Model registry sends weights to the Model on the dashed path. Illustrative system.', contrast=contrast)
    doc.defs.append('<marker id="arrow" viewBox="0 0 10 10" markerWidth="10" markerHeight="10" refX="9.5" refY="5" orient="auto" '
                    f'markerUnits="userSpaceOnUse"><path d="M0 0 10 5 0 10Z" fill="{INK}"/></marker>')
    parents = ''.join(f'<path d="{Shape(x, y, w, h).d(24)}" fill="{PARENT}" stroke="{doc.edge}" stroke-width="{doc.line}"/>' for _, _, x, y, w, h in ARCH_GROUPS)
    scene = backdrop(doc, under=parents, wave=(.92, .55, .45, .2))
    for ident, label, x, y, w, h, focal, _ in ARCH_NODES:
        doc.add(f'<g id="surface-{ident}">')
        _plated(doc, complement if focal else dominant, Shape(x, y, w, h, r=16), scene)
        doc.add('</g>')
    doc.add(f'<g fill="none" stroke="{INK}" stroke-width="2" marker-end="url(#arrow)">')
    for ident, d, *_, dashed in ARCH_EDGES:
        doc.add(f'<path id="edge-{ident}" d="{d}"' + (' stroke-dasharray="7 5"' if dashed else '') + '/>')
    doc.add('</g>', f"<g font-family='{FONT}'>")
    for _, label, x, y, *_ in ARCH_GROUPS:
        doc.add(text(x + 24, y + 44, label, 24, weight=700))
    for ident, lines, x, y, w, h, _, artifact in ARCH_NODES:
        cy = y + h / 2 - (len(lines) - 1) * 13
        doc.add(f'<g id="node-{ident}" data-box="{x} {y} {w} {h}">' + text(x + w / 2, cy + 8.5, lines[0], 24, weight=500, anchor='middle')
                + ''.join(text(x + w / 2, cy + 36, extra, 18, fill=MUTED, anchor='middle') for extra in lines[1:])
                + (f'<circle cx="{x + 18}" cy="{y + 18}" r="6.5" fill="{ACCENT}" stroke="{ACCENT_INK}" stroke-width="1.5"/>' if artifact else '')
                + '</g>')
    for _, _, label, lx, ly, anchor, _ in ARCH_EDGES:
        if label:
            doc.add(text(lx, ly, label, 18, anchor=anchor))
    doc.add(f'<circle cx="1118" cy="490" r="6.5" fill="{ACCENT}" stroke="{ACCENT_INK}" stroke-width="1.5"/>',
            text(1134, 496, 'model artifact', 18), '</g>')
    return doc.svg()


SLIDE_KPIS = (('8 ms', 'per frame'), ('30 Hz', 'input rate'), ('4 W', 'power budget'))
SLIDE_BARS = (('Cloud round trip', 42), ('Edge CPU', 21), ('Edge NPU', 8))  # milliseconds per frame


def slide(family, contrast='balanced'):
    dominant, complement = ASSIGN['slide'][family]
    doc = Doc(1600, 900, 'Edge inference in 8 ms',
              'An inference module beside three figures: 8 ms per frame, 30 Hz input rate, 4 W power budget. A bar chart of '
              'latency per frame in milliseconds: cloud round trip 42, edge CPU 21, edge NPU 8. Illustrative numbers.', contrast=contrast)
    pads = [(72, y, 222, y) for y in (420, 480, 540)] + [(592, y, 442, y) for y in (420, 480, 540)] \
        + [(x, 220, x, 370) for x in (272, 332, 392)] + [(x, 740, x, 590) for x in (272, 332, 392)]
    scene = backdrop(doc, ''.join(f'M{a} {b}L{c} {e}' for a, b, c, e in pads), wave=(.74, .46, .62, .20),
                     under=''.join(f'<circle cx="{a}" cy="{b}" r="9" fill="#66737F"/>' for a, b, _, _ in pads))
    surface(doc, complement, Shape(182, 330, 300, 300, r=54), backdrop=scene)
    doc.add(f'<g id="die"><rect x="272" y="420" width="120" height="120" rx="20" fill="{INK}"/>'
            + ''.join(f'<circle cx="{302 + 30 * i}" cy="{450 + 30 * j}" r="6" fill="{ACCENT if i == j == 1 else "#F6F7F8"}"/>'
                      for i in range(3) for j in range(3)) + '</g>')
    for i in range(3):
        surface(doc, dominant, Shape(664 + i * 296, 220, 272, 190, r=28), backdrop=scene)
    doc.add('<g id="chart"><rect x="664" y="450" width="864" height="378" rx="28" fill="#FFFFFF" stroke="' + HAIR + '"/>')
    for i, (_, ms) in enumerate(SLIDE_BARS):
        last = i == len(SLIDE_BARS) - 1
        doc.add(f'<rect x="950" y="{540 + i * 90}" width="{f(ms * 11)}" height="48" fill="{ACCENT if last else "#AEB5BD"}" '
                f'stroke="{ACCENT_INK if last else "#5B6470"}" stroke-width="1.5"/>')
    doc.add(f'<path d="M950 524V796" stroke="{INK}" stroke-width="2"/></g>', f"<g font-family='{FONT}'>",
            text(72, 132, 'Edge inference in 8 ms', 56, weight=700),
            text(72, 180, 'One module replaces the cloud round trip. Illustrative numbers.', 26, fill=MUTED),
            text(332, 800, 'Inference module', 26, anchor='middle'),
            text(692, 502, 'Latency per frame, ms', 26, weight=600))
    for i, (value, label) in enumerate(SLIDE_KPIS):
        doc.add(text(692 + i * 296, 318, value, 56, weight=700), text(692 + i * 296, 366, label, 26, fill=MUTED))
    for i, (label, ms) in enumerate(SLIDE_BARS):
        doc.add(text(692, 573 + i * 90, label, 26), text(950 + ms * 11 + 14, 573 + i * 90, ms, 26, weight=600))
    doc.add('</g>')
    return doc.svg()


def render_all(contrast=None):
    """Every regression render as {file stem: svg}."""
    out = {'atlas': atlas(contrast or 'balanced')}
    for family in FAMILIES:
        out[f'architecture-{family}'] = architecture(family, contrast or 'sharp')
        out[f'slide-{family}'] = slide(family, contrast or 'balanced')
    return out


if __name__ == '__main__':
    import argparse
    import pathlib
    import subprocess
    parser = argparse.ArgumentParser(description='Write the Matter Design atlas and regression scenes.')
    parser.add_argument('--output-dir', type=pathlib.Path, required=True)
    parser.add_argument('--png', action='store_true', help='also rasterize with rsvg-convert')
    parser.add_argument('--contrast', choices=MODES, help='override scene contrast without changing the finish')
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for stem, svg in render_all(args.contrast).items():
        path = args.output_dir / f'{stem}.svg'
        path.write_text(svg, encoding='utf-8')
        if args.png:
            subprocess.run(['rsvg-convert', path, '-o', path.with_suffix('.png')], check=True)
