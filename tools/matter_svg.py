#!/usr/bin/env python3
"""Matter Design surfaces as plain SVG (standard library only).

Each material is a stack of ordinary paths, gradients and blurs, so the output
stays editable and renders the same in browsers, librsvg and vector editors.
Text, icons, marks and connectors are drawn by the caller, outside every surface.
"""
import math
from xml.sax.saxutils import escape

INK, MUTED, CANVAS, PARENT, HAIR, SURFACE, EDGE = '#17191C', '#454A52', '#E3E6EA', '#F7F8FA', '#C3C8CF', '#FFFFFF', '#707780'
SUBDUED = '#EFF2F5'
# Information & structural contrast modes: independent of material family.
# Never force uniform thick dark outlines onto sculpted material surfaces.
MODES = {
    'soft':     {'parent_stroke': '#D2D7DE', 'parent_w': 1.0,  'flat_stroke': EDGE,  'flat_w': 1.5,  'conn_w': 1.75, 'edge_k': 0.85},
    'balanced': {'parent_stroke': HAIR,      'parent_w': 1.15, 'flat_stroke': EDGE,  'flat_w': 1.75, 'conn_w': 2.0,  'edge_k': 1.0},
    'sharp':    {'parent_stroke': '#B2BAC4', 'parent_w': 1.35, 'flat_stroke': MUTED, 'flat_w': 2.0,  'conn_w': 2.25, 'edge_k': 1.15},
}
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
        self.contrast = contrast
        self.mode = MODES[contrast]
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
        # Fine horizontal metallic streaks (light polarity, matching matter.css).
        return self._def('brush', lambda i: f'<filter id="{i}" x="0" y="0" width="100%" height="100%">'
                         '<feTurbulence type="fractalNoise" baseFrequency="0.002 1.4" numOctaves="2" seed="7"/>'
                         '<feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  1.0 0 0 0 -0.45"/>'
                         '<feComposite in2="SourceGraphic" operator="in"/></filter>')

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}" data-contrast="{self.contrast}" role="img" aria-labelledby="title desc">\n'
                f'<title id="title">{escape(self.title)}</title>\n<desc id="desc">{escape(self.desc)}</desc>\n'
                f'<defs>\n' + '\n'.join(self.defs) + '\n</defs>\n' + '\n'.join(self.body) + '\n</svg>\n')


def _shadow(doc, d, dy, sd, opacity, dx=0, color='#16202B'):
    return (f'<path d="{d}" transform="translate({f(dx)} {f(dy)})" fill="{color}" opacity="{f(opacity)}" '
            f'filter="url(#{doc.blur(sd)})"/>')


def _inner(doc, d, clip, color, width, sd, opacity, dx=0, dy=0):
    """A blurred stroke clipped to the shape: light or shade that hugs the inside edge."""
    return (f'<g clip-path="url(#{clip})"><path d="{d}" transform="translate({f(dx)} {f(dy)})" fill="none" stroke="{color}" '
            f'stroke-width="{f(width)}" opacity="{f(opacity)}" filter="url(#{doc.blur(sd)})"/></g>')


def surface(doc, material, shape, *, backdrop=None, tint=None, shadow=True):
    """Append one material surface. `backdrop` is the id of a clean scene group for Frosted and Liquid Glass."""
    if material not in RADIUS:
        raise ValueError(f'unknown material: {material}')
    s, r = shape.s, shape.radius(material)
    d = shape.d(r)
    k = doc.mode['edge_k']
    out = [f'<g data-material="{material}">']
    add = out.append

    if material == 'flat':
        add(f'<path data-silhouette="1" d="{d}" fill="{tint or SURFACE}" stroke="{doc.mode["flat_stroke"]}" stroke-width="{f(doc.mode["flat_w"])}"/>')

    elif material == 'matte-ceramic':
        if shadow:
            add(_shadow(doc, d, s * .045, s * .05, .11 * k))
            add(_shadow(doc, d, 1.6, 1.3, .17 * k))
        face = doc.grad(['0 #FFFFFF', '.48 #FAFBFD', '1 #ECEFF3'])
        add(f'<path data-silhouette="1" d="{d}" fill="{tint or f"url(#{face})"}"/>')
        edge = doc.grad(['0 #FFFFFF', '.45 #E6E9EE', '1 #C4CAD2'])
        add(f'<path d="{shape.d(r, .6)}" fill="none" stroke="url(#{edge})" stroke-width="1.2"/>')
        rim_c = '#9EA6B0' if doc.contrast == 'sharp' else '#BCC2CB'
        add(f'<path d="{d}" fill="none" stroke="{rim_c}" stroke-opacity=".85" stroke-width=".85"/>')

    elif material == 'soft-clay':
        clip = doc.clip(d)
        if shadow:
            add(_shadow(doc, d, -s * .04, s * .055, .85, dx=-s * .035, color='#FFFFFF'))
            add(_shadow(doc, d, s * .075, s * .07, .19 * k, dx=s * .04))
            add(_shadow(doc, d, s * .018, s * .018, .12 * k))
        face = doc.grad(['0 #F8F9FB', '.52 #EAECEF', '1 #D5D9DF'], x2=1, y2=1)
        add(f'<path data-silhouette="1" d="{d}" fill="{tint or f"url(#{face})"}"/>')
        add(_inner(doc, d, clip, '#FFFFFF', s * .12, s * .05, .88, dx=s * .025, dy=s * .035))
        add(_inner(doc, d, clip, '#7E8996', s * .11, s * .055, .32, dx=-s * .025, dy=-s * .035))
        add(f'<path d="{d}" fill="none" stroke="#B6BDC6" stroke-opacity="{f(.48 * k)}" stroke-width=".65"/>')

    elif material == 'satin-metal':
        clip = doc.clip(d)
        if shadow:
            add(_shadow(doc, d, s * .04, s * .04, .18 * k))
            add(_shadow(doc, d, 1.6, 1.3, .24 * k))
        face = doc.grad(['0 #D8DCE0', '.18 #F2F4F6', '.48 #C8CDD3', '.78 #B2B8C0', '1 #D2D6DB'])
        add(f'<path data-silhouette="1" d="{d}" fill="url(#{face})"/>')
        if s >= 48:
            add(f'<g clip-path="url(#{clip})"><rect x="{f(shape.x)}" y="{f(shape.y)}" width="{f(shape.w)}" height="{f(shape.h)}" '
                f'fill="#FFFFFF" opacity=".24" filter="url(#{doc.brush()})"/></g>')
        edge = doc.grad(['0 #FFFFFF .95', '.25 #FFFFFF .25', '.75 #646C76 .25', '1 #646C76 .80'])
        add(f'<path d="{shape.d(r, .7)}" fill="none" stroke="url(#{edge})" stroke-width="1.35"/>')
        add(f'<path d="{d}" fill="none" stroke="#7E8690" stroke-opacity=".85" stroke-width=".85"/>')

    elif material == 'mirror-chrome':
        b = max(2.4, s * .042)  # machined bevel width
        x, y, w, h = shape.x, shape.y, shape.w, shape.h
        if shadow:
            add(_shadow(doc, d, s * .045, s * .035, .32 * k))
        rim = doc.grad(['0 #FFFFFF', '.14 #C0C7CF', '.42 #24292F', '.60 #3B424A', '.86 #C6CCD3', '1 #FFFFFF'])
        add(f'<path data-silhouette="1" d="{d}" fill="url(#{rim})"/>')
        inner = shape.d(r, b)
        clip = doc.clip(inner)
        # Coherent specular environment: bright studio sky above a sharp dark-room horizon and floor bounce.
        room = doc.grad(['0 #9AA2AB', '.30 #363C44', '.72 #14181C', '.84 #4B535C', '.94 #C4CAD0', '1 #F4F6F7'])
        sky = doc.grad(['0 #F2F4F6', '.25 #FFFFFF', '1 #D5DBE1'])
        l0, l1, r0, r1 = x + b + s * .012, x + b + s * .072, x + w - b - s * .012, x + w - b - s * .072
        yh, kw = y + h * .73, s * .12
        window = (f'M{f(l0)} {f(y - 4)}C{f(l0)} {f(y + h * .3)} {f(l1)} {f(y + h * .38)} {f(l1)} {f(yh - kw)}'
                  f'Q{f(l1)} {f(yh)} {f(l1 + kw)} {f(yh + s * .015)}Q{f(x + w / 2)} {f(yh + s * .065)} {f(r1 - kw)} {f(yh + s * .015)}'
                  f'Q{f(r1)} {f(yh)} {f(r1)} {f(yh - kw)}C{f(r1)} {f(y + h * .38)} {f(r0)} {f(y + h * .3)} {f(r0)} {f(y - 4)}Z')
        add(f'<path d="{inner}" fill="url(#{room})"/>')
        add(f'<g clip-path="url(#{clip})"><path d="{window}" fill="url(#{sky})"/>'
            f'<path d="M{f(x + w * .2)} {f(y + h * .40)}V{f(y + h * .24)}Q{f(x + w * .2)} {f(y + h * .13)} {f(x + w * .2 + s * .11)} {f(y + h * .13)}h{f(s * .14)}" '
            f'fill="none" stroke="#FFFFFF" stroke-width="{f(max(1.5, s * .028))}" stroke-linecap="round"/></g>')
        add(f'<path d="{inner}" fill="none" stroke="#14181C" stroke-opacity=".5" stroke-width=".8"/>')
        add(f'<path d="{d}" fill="none" stroke="#565E68" stroke-opacity=".85" stroke-width=".85"/>')

    elif material == 'liquid-chrome':
        blob = shape if shape.blob or shape.r is not None else Shape(shape.x, shape.y, shape.w, shape.h, blob=.16, seed=shape.seed)
        d = blob.d(r)
        clip = doc.clip(d)
        x, y, w, h = shape.x, shape.y, shape.w, shape.h
        if shadow:
            add(_shadow(doc, d, s * .06, s * .045, .30 * k))
        base = doc.grad(['0 #FFFFFF', '.30 #C9CFD6', '.62 #78808A', '1 #E4E7EA'], x2=.6, y2=1)
        add(f'<path data-silhouette="1" d="{d}" fill="url(#{base})"/>')
        add(f'<g clip-path="url(#{clip})">'
            f'<path d="M{f(x - w * .1)} {f(y + h * .62)}C{f(x + w * .25)} {f(y + h * .30)} {f(x + w * .45)} {f(y + h * .86)} {f(x + w * 1.1)} {f(y + h * .40)}'
            f'V{f(y + h * .62)}C{f(x + w * .55)} {f(y + h * 1.08)} {f(x + w * .30)} {f(y + h * .52)} {f(x - w * .1)} {f(y + h * .86)}Z" '
            f'fill="#161A1F" opacity=".92" filter="url(#{doc.blur(s * .032)})"/>'
            f'<path d="M{f(x - w * .1)} {f(y + h * .30)}C{f(x + w * .30)} {f(y + h * .02)} {f(x + w * .55)} {f(y + h * .50)} {f(x + w * 1.1)} {f(y + h * .12)}" '
            f'fill="none" stroke="#FFFFFF" stroke-width="{f(s * .16)}" opacity=".95" filter="url(#{doc.blur(s * .038)})"/>'
            f'<path d="M{f(x + w * .05)} {f(y + h * .98)}C{f(x + w * .35)} {f(y + h * .78)} {f(x + w * .65)} {f(y + h * 1.02)} {f(x + w * .95)} {f(y + h * .80)}" '
            f'fill="none" stroke="#F4F6F8" stroke-width="{f(s * .09)}" opacity=".9" filter="url(#{doc.blur(s * .028)})"/>'
            f'<ellipse cx="{f(x + w * .30)}" cy="{f(y + h * .22)}" rx="{f(w * .09)}" ry="{f(h * .035)}" fill="#FFFFFF" '
            f'transform="rotate(-18 {f(x + w * .30)} {f(y + h * .22)})" filter="url(#{doc.blur(s * .008)})"/></g>')
        add(_inner(doc, d, clip, '#0E1216', s * .05, s * .015, .52))
        edge = doc.grad(['0 #FFFFFF .92', '.5 #FFFFFF .12', '1 #FFFFFF .78'], x2=1, y2=1)
        add(f'<path d="{blob.d(r, .7)}" fill="none" stroke="url(#{edge})" stroke-width="1.35"/>')
        add(f'<path d="{d}" fill="none" stroke="#565E68" stroke-opacity=".65" stroke-width=".75"/>')

    elif material == 'glossy-enamel':
        clip = doc.clip(d)
        x, y, w, h = shape.x, shape.y, shape.w, shape.h
        if shadow:
            add(_shadow(doc, d, s * .055, s * .05, .18 * k))
            add(_shadow(doc, d, 1.6, 1.3, .20 * k))
        if tint:
            add(f'<path data-silhouette="1" d="{d}" fill="{tint}"/>')
            body = doc.grad(['0 #FFFFFF .26', '.55 #FFFFFF 0', '1 #10161D .14'])
            add(f'<path d="{d}" fill="url(#{body})"/>')
        else:
            body = doc.grad(['0 #F5F7FA', '.48 #E3E7ED', '.86 #C9D0D9', '1 #D9DEE5'])
            add(f'<path data-silhouette="1" d="{d}" fill="url(#{body})"/>')
        sheen = doc.grad(['0 #FFFFFF .96', '.65 #FFFFFF .72', '1 #FFFFFF .26'])
        # Crisp curved studio-window reflection: unmistakable clear-coat specular meniscus.
        add(f'<g clip-path="url(#{clip})"><path d="M{f(x)} {f(y)}H{f(x + w)}V{f(y + h * .34)}Q{f(x + w / 2)} {f(y + h * .54)} {f(x)} {f(y + h * .34)}Z" '
            f'fill="url(#{sheen})"/></g>')
        rim = doc.grad(['0 #FFFFFF .95', '.35 #FFFFFF .05', '.82 #FFFFFF .05', '1 #FFFFFF .70'])
        add(f'<path d="{shape.d(r, .7)}" fill="none" stroke="url(#{rim})" stroke-width="1.2"/>')
        add(f'<path d="{d}" fill="none" stroke="#8C95A0" stroke-opacity=".85" stroke-width=".9"/>')

    elif material == 'silver-glass':
        # Signature: bright upper & lower rims, darker lateral rims, one controlled silver face.
        face = doc.grad(['0 #F8F9FA', '.36 #EFEFF1', '.78 #DCDFE3', '1 #EAECED'])
        rim = doc.grad(['0 #FFFFFF', '.14 #F6F7F8', '.34 #9BA2AB', '.66 #9BA2AB', '.86 #EFEFF2', '1 #FFFFFF'])
        if shadow:
            add(_shadow(doc, d, s * .03, s * .035, .12 * k))
        out_c = '#676767' if doc.contrast == 'sharp' else '#858D96'
        add(f'<path data-silhouette="1" d="{d}" fill="url(#{face})" stroke="{out_c}" stroke-width="{f(1.05 * k)}"/>')
        add(f'<path d="{shape.d(r, 1.6)}" fill="none" stroke="url(#{rim})" stroke-width="1.9"/>')

    elif material == 'frosted-glass':
        clip = doc.clip(d)
        if shadow:
            add(_shadow(doc, d, s * .04, s * .05, .14 * k))
        if backdrop:
            add(f'<g clip-path="url(#{clip})"><use href="#{backdrop}" xlink:href="#{backdrop}" filter="url(#{doc.blur(max(4, s * .055))})"/></g>')
        veil = doc.grad(['0 #FFFFFF .56', '1 #EFF2F5 .34'] if backdrop else ['0 #FFFFFF', '1 #F2F4F7'])
        add(f'<path data-silhouette="1" d="{d}" fill="url(#{veil})"/>')
        # Optical thickness: crisp upper & lower highlights with darker lateral rims.
        edge = doc.grad(['0 #FFFFFF .96', '.16 #F4F6F8 .62', '.45 #87919D .48', '.84 #F4F6F8 .60', '1 #FFFFFF .92'])
        add(f'<path d="{shape.d(r, .9)}" fill="none" stroke="url(#{edge})" stroke-width="1.6"/>')
        add(f'<path d="{d}" fill="none" stroke="#6E7884" stroke-opacity="{f(.50 * k)}" stroke-width=".85"/>')

    elif material == 'liquid-glass':
        clip = doc.clip(d)
        cx, cy = shape.x + shape.w / 2, shape.y + shape.h / 2
        lip = s * .11
        ring = doc.clip(d + shape.d(r, lip))
        if shadow:
            add(_shadow(doc, d, s * .06, s * .05, .16 * k))
        if backdrop:
            def sample(scale, clip_id, sd=0):
                flt = f' filter="url(#{doc.blur(sd)})"' if sd else ''
                return (f'<g clip-path="url(#{clip_id})"><use href="#{backdrop}" xlink:href="#{backdrop}" '
                        f'transform="translate({f(cx)} {f(cy)}) scale({scale}) translate({f(-cx)} {f(-cy)})"{flt}/></g>')
            add(sample(1.05, clip))        # thick centre magnifies slightly
            add(sample(.80, ring, .6))     # curved lip compresses the scene, bending lines at the rim
        add(f'<path data-silhouette="1" d="{d}" fill="#FFFFFF" fill-opacity="{.10 if backdrop else 1}"/>')
        add(_inner(doc, d, clip, '#0B1620', s * .07, s * .035, .24, dx=-s * .012, dy=-s * .02))
        add(_inner(doc, d, clip, '#FFFFFF', s * .05, s * .02, .60, dx=s * .012, dy=s * .02))
        edge = doc.grad(['0 #FFFFFF 1', '.35 #7E8996 .32', '.65 #7E8996 .30', '1 #FFFFFF .92'], x2=1, y2=1)
        add(f'<path d="{shape.d(r, .9)}" fill="none" stroke="url(#{edge})" stroke-width="1.75"/>')
        add(f'<path d="{d}" fill="none" stroke="#5A6572" stroke-opacity="{f(.45 * k)}" stroke-width=".8"/>')
        if not shape.blob:
            x, y, w, h, q = shape.x, shape.y, shape.w, shape.h, max(r, s * .2)
            i = s * .07
            add(f'<path d="M{f(x + i)} {f(y + q * 1.25)}V{f(y + q)}Q{f(x + i)} {f(y + i)} {f(x + q)} {f(y + i)}H{f(x + q * 1.9)}" fill="none" stroke="#FFFFFF" '
                f'stroke-opacity=".92" stroke-width="{f(max(1.2, s * .022))}" stroke-linecap="round" filter="url(#{doc.blur(.5)})"/>')

    out.append('</g>')
    doc.add(''.join(out))


def text(x, y, s, size, *, weight=400, fill=INK, anchor='start'):
    s = str(s).replace('&', '&amp;').replace('<', '&lt;')
    return f'<text x="{f(x)}" y="{f(y)}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>'


FONT = 'Inter, "Noto Sans", "Helvetica Neue", Arial, sans-serif'

CHROME = ('mirror-chrome', 'liquid-chrome')
ACCENT, ACCENT_INK = '#80C5FF', '#1C4B70'
# Per scene and family: (dominant, complement). Parents, charts, text, icons and connectors stay flat.
ASSIGN = {
    'architecture': {'matte': ('matte-ceramic', 'soft-clay'), 'polished': ('glossy-enamel', 'mirror-chrome'),
                     'glassy': ('silver-glass', 'frosted-glass')},
    'slide': {'matte': ('matte-ceramic', 'satin-metal'), 'polished': ('glossy-enamel', 'liquid-chrome'),
              'glassy': ('silver-glass', 'liquid-glass')},
}


def backdrop(doc, traces='', under='', ident='scene'):
    """The clean scene that Frosted and Liquid Glass sample by id: solid quiet matte canvas, subdued parents
    (`under`), and optional purposeful local traces. No global diagonal shading."""
    w, h = doc.w, doc.h
    doc.add(f'<g id="{ident}"><rect width="{w}" height="{h}" fill="{doc.canvas}"/>{under}'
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
    """A surface that may carry a label: chrome gets a clean inset matte plate, keeping reflections bold around it."""
    surface(doc, material, shape, backdrop=scene)
    if material in CHROME:
        i = 10
        doc.add(f'<path d="{shape.d(shape.radius(material), i)}" fill="{PARENT}" stroke="#4C545D" stroke-opacity=".55" stroke-width=".85"/>')


def _icon(kind, cx, cy):
    """Pictures First: crisp 28x28 vector device, sensor, model, processor and storage icons in sharp ink."""
    x, y = cx - 14, cy - 14
    s = f'stroke="{INK}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    if kind == 'camera':
        return (f'<g {s}><rect x="{f(x + 2)}" y="{f(y + 6)}" width="24" height="17" rx="3.5"/>'
                f'<path d="M{f(x + 9)} {f(y + 6)}L{f(x + 11)} {f(y + 3)}H{f(x + 17)}L{f(x + 19)} {f(y + 6)}"/>'
                f'<circle cx="{f(cx)}" cy="{f(y + 14.5)}" r="4.5"/>'
                f'<circle cx="{f(cx + 1.5)}" cy="{f(y + 13)}" r="1" fill="{INK}" stroke="none"/></g>')
    if kind == 'imu':
        return (f'<g {s}><path d="M{f(cx)} {f(y + 3)}V{f(y + 15)}M{f(cx)} {f(y + 15)}L{f(x + 4)} {f(y + 23)}M{f(cx)} {f(y + 15)}L{f(x + 24)} {f(y + 23)}"/>'
                f'<circle cx="{f(cx)}" cy="{f(y + 15)}" r="2.2" fill="{INK}" stroke="none"/>'
                f'<path d="M{f(cx - 3)} {f(y + 6)}L{f(cx)} {f(y + 3)}L{f(cx + 3)} {f(y + 6)}"/></g>')
    if kind == 'sync':
        return (f'<g {s}><circle cx="{f(cx)}" cy="{f(cy)}" r="10.5"/>'
                f'<path d="M{f(cx)} {f(y + 8)}V{f(cy)}L{f(cx + 5)} {f(cy + 3)}"/>'
                f'<circle cx="{f(cx)}" cy="{f(cy)}" r="1.4" fill="{INK}" stroke="none"/></g>')
    if kind == 'actuator':
        return (f'<g {s}><circle cx="{f(cx)}" cy="{f(cy)}" r="4.5"/>'
                f'<path d="M{f(cx)} {f(y + 3)}V{f(y + 6)}M{f(cx)} {f(y + 22)}V{f(y + 25)}M{f(x + 3)} {f(cy)}H{f(x + 6)}M{f(x + 22)} {f(cy)}H{f(x + 25)}"/>'
                f'<path d="M{f(x + 6)} {f(y + 6)}L{f(x + 8.5)} {f(y + 8.5)}M{f(x + 19.5)} {f(y + 19.5)}L{f(x + 22)} {f(y + 22)}'
                f'M{f(x + 22)} {f(y + 6)}L{f(x + 19.5)} {f(y + 8.5)}M{f(x + 8.5)} {f(y + 19.5)}L{f(x + 6)} {f(y + 22)}"/></g>')
    if kind == 'encoder':
        return (f'<g {s}><path d="M{f(x + 3)} {f(y + 5)}L{f(x + 15)} {f(y + 9)}V{f(y + 19)}L{f(x + 3)} {f(y + 23)}Z"/>'
                f'<path d="M{f(x + 19)} {f(y + 9)}H{f(x + 25)}M{f(x + 19)} {f(y + 14)}H{f(x + 25)}M{f(x + 19)} {f(y + 19)}H{f(x + 25)}"/></g>')
    if kind == 'model':
        # Processor / NPU neural-core die emblem (40x40 centered at cx, cy).
        bx, by = cx - 18, cy - 18
        pins = ''.join(f'M{f(bx - 5)} {f(by + p)}H{f(bx)}M{f(bx + 36)} {f(by + p)}H{f(bx + 41)}' for p in (10, 18, 26))
        pins += ''.join(f'M{f(bx + p)} {f(by - 5)}V{f(by)}M{f(bx + p)} {f(by + 36)}V{f(by + 41)}' for p in (10, 18, 26))
        dots = ''.join(
            f'<circle cx="{f(bx + 9 + i * 9)}" cy="{f(by + 9 + j * 9)}" r="2.5" fill="{ACCENT if i == j == 1 else SURFACE}"/>'
            for i in range(3) for j in range(3)
        )
        return (f'<g><path d="{pins}" stroke="{MUTED}" stroke-width="1.6" stroke-linecap="round"/>'
                f'<rect x="{f(bx)}" y="{f(by)}" width="36" height="36" rx="7" fill="{INK}"/>{dots}</g>')
    if kind == 'planner':
        return (f'<g {s}><circle cx="{f(x + 5)}" cy="{f(cy)}" r="2.5"/><circle cx="{f(x + 22)}" cy="{f(y + 7)}" r="2.5"/>'
                f'<circle cx="{f(x + 22)}" cy="{f(y + 21)}" r="2.5"/>'
                f'<path d="M{f(x + 7.5)} {f(cy)}H{f(x + 13)}V{f(y + 7)}H{f(x + 19.5)}M{f(x + 13)} {f(cy)}V{f(y + 21)}H{f(x + 19.5)}"/></g>')
    if kind == 'registry':
        return (f'<g {s}><path d="M{f(cx)} {f(y + 3)}L{f(x + 24)} {f(y + 8.5)}L{f(cx)} {f(y + 14)}L{f(x + 4)} {f(y + 8.5)}Z"/>'
                f'<path d="M{f(x + 4)} {f(y + 14)}L{f(cx)} {f(y + 19.5)}L{f(x + 24)} {f(y + 14)}"/>'
                f'<path d="M{f(x + 4)} {f(y + 19.5)}L{f(cx)} {f(y + 25)}L{f(x + 24)} {f(y + 19.5)}"/></g>')
    if kind == 'telemetry':
        return (f'<g {s}><ellipse cx="{f(cx)}" cy="{f(y + 7)}" rx="10" ry="3.6"/>'
                f'<path d="M{f(x + 4)} {f(y + 7)}V{f(y + 21)}A10 3.6 0 0 0 {f(x + 24)} {f(y + 21)}V{f(y + 7)}"/>'
                f'<path d="M{f(x + 4)} {f(y + 14)}A10 3.6 0 0 0 {f(x + 24)} {f(y + 14)}"/></g>')
    return ''


# Illustrative content, not a real system. Geometry is shared by every family.
ARCH_GROUPS = (('device', 'Device', 32, 32, 412, 516), ('edge', 'Edge node', 508, 32, 488, 516), ('cloud', 'Cloud', 1092, 32, 336, 516))
ARCH_NODES = (  # id, label lines, x, y, w, h, focal, model artifact
    ('camera', ('Camera',), 56, 128, 162, 74, False, False),
    ('imu', ('IMU',), 56, 228, 162, 74, False, False),
    ('sync', ('Sync',), 274, 178, 146, 74, False, False),
    ('actuator', ('Actuator',), 150, 414, 212, 74, False, False),
    ('encoder', ('Encoder',), 526, 178, 164, 74, False, False),
    ('model', ('Model', '8 ms per frame'), 782, 148, 192, 134, True, True),
    ('planner', ('Planner',), 788, 414, 180, 74, False, False),
    ('registry', ('Model registry',), 1116, 178, 288, 74, False, True),
    ('telemetry', ('Telemetry store',), 1116, 414, 288, 74, False, False),
)
ARCH_EDGES = (  # id, path, label, label x, label y, anchor, dashed
    ('camera-sync', 'M218 165H246V202H274', '', 0, 0, '', False),
    ('imu-sync', 'M218 265H246V228H274', '', 0, 0, '', False),
    ('sync-encoder', 'M420 215H526', '30 Hz', 473, 203, 'middle', False),
    ('encoder-model', 'M690 215H782', 'features', 736, 203, 'middle', False),
    ('model-planner', 'M878 282V414', 'detections', 892, 354, 'start', False),
    ('planner-actuator', 'M788 451H362', 'commands', 628, 439, 'middle', False),
    ('planner-telemetry', 'M968 451H1116', 'logs', 1044, 439, 'middle', False),
    ('registry-model', 'M1116 215H974', 'weights', 1044, 203, 'middle', True),
)


def architecture(family, contrast='sharp'):
    dominant, complement = ASSIGN['architecture'][family]
    doc = Doc(1460, 580, 'Streaming inference path',
              'Camera and IMU feed Sync on the device. Sync sends 30 Hz input to the Encoder on the edge node; features go to the '
              'Model, detections to the Planner, commands back to the Actuator and logs to the Telemetry store. '
              'The Model registry sends weights to the Model on the dashed path. Illustrative system.', contrast=contrast)
    doc.defs.append('<marker id="arrow" viewBox="0 0 10 10" markerWidth="10" markerHeight="10" refX="9.5" refY="5" orient="auto" '
                    f'markerUnits="userSpaceOnUse"><path d="M0 0 10 5 0 10Z" fill="{INK}"/></marker>')
    # Subdued parent containers + offset recessed mounting rails behind focal Model (clear of all arrows & borders).
    ps, pw = doc.mode['parent_stroke'], f(doc.mode['parent_w'])
    parents = ''.join(f'<path d="{Shape(x, y, w, h).d(22)}" fill="{SUBDUED}" stroke="{ps}" stroke-width="{pw}"/>'
                      for _, _, x, y, w, h in ARCH_GROUPS)
    rails = ('<g fill="#AEB7C2" opacity=".75">'
             '<rect x="764" y="168" width="224" height="10" rx="5"/>'
             '<rect x="764" y="252" width="224" height="10" rx="5"/>'
             '</g>')
    scene = backdrop(doc, under=parents + rails)
    for ident, label, x, y, w, h, focal, _ in ARCH_NODES:
        doc.add(f'<g id="surface-{ident}">')
        _plated(doc, complement if focal else dominant, Shape(x, y, w, h, r=18 if focal else 15), scene)
        doc.add('</g>')
    doc.add(f'<g fill="none" stroke="{INK}" stroke-width="{f(doc.mode["conn_w"])}" marker-end="url(#arrow)">')
    for ident, d, *_, dashed in ARCH_EDGES:
        doc.add(f'<path id="edge-{ident}" d="{d}"' + (' stroke-dasharray="7 5"' if dashed else '') + '/>')
    doc.add('</g>', f"<g font-family='{FONT}'>")
    for _, label, x, y, *_ in ARCH_GROUPS:
        doc.add(text(x + 24, y + 44, label, 22, weight=700))
    for ident, lines, x, y, w, h, focal, artifact in ARCH_NODES:
        if focal:
            inner = (_icon(ident, x + w / 2, y + 44)
                     + text(x + w / 2, y + 92, lines[0], 22, weight=600, anchor='middle')
                     + text(x + w / 2, y + 116, lines[1], 18, fill=MUTED, anchor='middle'))
        else:
            inner = (_icon(ident, x + 32, y + h / 2)
                     + text(x + 56, y + h / 2 + 8, lines[0], 22, weight=500, anchor='start'))
        bx, by = (x + w - 24, y + 24) if focal else (x + w - 18, y + 18)
        badge = f'<circle cx="{bx}" cy="{by}" r="6" fill="{ACCENT}" stroke="{ACCENT_INK}" stroke-width="1.5"/>' if artifact else ''
        doc.add(f'<g id="node-{ident}" data-box="{x} {y} {w} {h}">{inner}{badge}</g>')
    for _, _, label, lx, ly, anchor, _ in ARCH_EDGES:
        if label:
            doc.add(text(lx, ly, label, 18, anchor=anchor))
    doc.add(f'<circle cx="1126" cy="516" r="6" fill="{ACCENT}" stroke="{ACCENT_INK}" stroke-width="1.5"/>',
            text(1142, 522, 'model artifact', 18), '</g>')
    return doc.svg()


SLIDE_KPIS = (('8 ms', 'per frame'), ('30 Hz', 'input rate'), ('4 W', 'power budget'))
SLIDE_BARS = (('Cloud round trip', 42), ('Edge CPU', 21), ('Edge NPU', 8))  # milliseconds per frame


def slide(family, contrast='balanced'):
    dominant, complement = ASSIGN['slide'][family]
    doc = Doc(1600, 900, 'Edge inference in 8 ms',
              'An inference module beside three figures: 8 ms per frame, 30 Hz input rate, 4 W power budget. A bar chart of '
              'latency per frame in milliseconds: cloud round trip 42, edge CPU 21, edge NPU 8. Illustrative numbers.', contrast=contrast)
    pads = [(72, y, 272, y) for y in (420, 480, 540)] + [(592, y, 392, y) for y in (420, 480, 540)] \
        + [(x, 220, x, 420) for x in (272, 332, 392)] + [(x, 740, x, 540) for x in (272, 332, 392)]
    scene = backdrop(doc, ''.join(f'M{a} {b}L{c} {e}' for a, b, c, e in pads),
                     under=''.join(f'<circle cx="{a}" cy="{b}" r="9" fill="#66737F"/>' for a, b, _, _ in pads))
    surface(doc, complement, Shape(182, 330, 300, 300, r=54), backdrop=scene)
    doc.add(f'<g id="die"><rect x="272" y="420" width="120" height="120" rx="20" fill="{INK}"/>'
            + ''.join(f'<circle cx="{302 + 30 * i}" cy="{450 + 30 * j}" r="6" fill="{ACCENT if i == j == 1 else "#F6F7F8"}"/>'
                      for i in range(3) for j in range(3)) + '</g>')
    for i in range(3):
        surface(doc, dominant, Shape(664 + i * 296, 220, 272, 190, r=28), backdrop=scene)
    fs, fw = doc.mode['flat_stroke'], f(doc.mode['flat_w'])
    doc.add(f'<g id="chart"><rect x="664" y="450" width="864" height="378" rx="28" fill="{SURFACE}" stroke="{fs}" stroke-width="{fw}"/>')
    for i, (_, ms) in enumerate(SLIDE_BARS):
        last = i == len(SLIDE_BARS) - 1
        doc.add(f'<rect x="950" y="{540 + i * 90}" width="{f(ms * 11)}" height="48" fill="{ACCENT if last else "#AEB5BD"}" '
                f'stroke="{ACCENT_INK if last else "#5B6470"}" stroke-width="1.5"/>')
    doc.add(f'<path d="M950 524V796" stroke="{INK}" stroke-width="{f(doc.mode["conn_w"])}"/></g>', f"<g font-family='{FONT}'>",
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
