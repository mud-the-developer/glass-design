#!/usr/bin/env python3
"""Matter Design surfaces as plain SVG (standard library only).

Each material is a stack of ordinary paths, gradients and blurs, so the output
stays editable and renders the same in browsers, librsvg and vector editors.
The atmosphere is a few broad radial gradients: no noise, no image.
Text, icons, marks and connectors are drawn by the caller, outside every surface.
"""
import math
import re
from xml.sax.saxutils import escape

# Neutral tokens (light). Atmosphere: highlight, base, haze, depth. See references/palettes.md.
ATMO_HI, ATMO_BASE, ATMO_HAZE, ATMO_DEPTH = '#FAFBFC', '#F0F2F5', '#E4E8ED', '#D7DDE4'
SURFACE, SURFACE_2, HAIR, EDGE, MUTED, INK = '#FFFFFF', '#F3F4F6', '#C3C8CF', '#707780', '#454A52', '#17191C'
# Canvas themes. Material faces stay light in both, so ink on a surface is always INK;
# only text, connectors and plates that sit directly on the canvas follow the theme.
LIGHT = {'hi': ATMO_HI, 'base': ATMO_BASE, 'haze': ATMO_HAZE, 'depth': ATMO_DEPTH, 'studio': ATMO_HI, 'ink': INK, 'muted': MUTED,
         'plate': SURFACE_2, 'hair': HAIR}
DARK = {'hi': '#30353C', 'base': '#1D2024', 'haze': '#191B1F', 'depth': '#111316', 'studio': '#1D2024', 'ink': '#F3F4F6', 'muted': '#B9BFC7',
        'plate': '#2A2E34', 'hair': '#4A515A'}
# Information contrast, independent of material, background and lighting.
MODES = {
    'soft':     {'parent_w': 1.0, 'flat_stroke': EDGE,  'flat_w': 1.5,  'conn_w': 1.75, 'edge_k': .85},
    'balanced': {'parent_w': 1.2, 'flat_stroke': EDGE,  'flat_w': 1.75, 'conn_w': 2.0,  'edge_k': 1.0},
    'sharp':    {'parent_w': 1.4, 'flat_stroke': MUTED, 'flat_w': 2.0,  'conn_w': 2.25, 'edge_k': 1.15},
}
BACKGROUNDS = ('haze', 'silk', 'studio')
FAMILIES = {
    'matte': ('soft-clay', 'matte-ceramic', 'satin-metal'),
    'polished': ('soft-polished-metal', 'liquid-chrome', 'glossy-enamel'),
    'glassy': ('silver-glass', 'frosted-glass', 'liquid-glass'),
}
# Default corner radius as a fraction of the shorter side.
RADIUS = {'flat': .14, 'soft-clay': .36, 'matte-ceramic': .22, 'satin-metal': .16, 'soft-polished-metal': .24, 'mirror-chrome': .24,
          'liquid-chrome': .30, 'glossy-enamel': .24, 'silver-glass': .18, 'frosted-glass': .22, 'liquid-glass': .26}

# Signature tints. A family's colour comes from its light, not its paint: recipes are neutral grey, and
# only colours marked `~` (reflected light, edge highlights, optical edges, thick regions) take the
# family's temperature, given as RGB gains at full strength. Matte has none. Never accents.
TINTS = {'polished': (1.0, .94, .83), 'glassy': (.60, .86, 1.0)}  # champagne light, ice-blue optics
TINT_STRENGTH = .5  # 0 is the monochrome fallback (publication, print, brand palettes); 1 is the strongest allowed
FAMILY = {m: fam for fam, mats in FAMILIES.items() for m in mats} | {'mirror-chrome': 'polished'}


def tinted(color, family, strength):
    """A neutral `#RRGGBB` shifted toward its family's temperature at the same lightness."""
    gain = TINTS.get(family)
    if not gain or not strength:
        return color
    rgb = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    luma = lambda c: .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
    k = min(luma(rgb) / luma(gain), 255 / max(gain))  # never clip a channel: that would shift the hue
    return '#' + ''.join(f'{round(c + strength * (k * g - c)):02X}' for c, g in zip(rgb, gain))

# Broad light (hi) and shade (depth) fields as fractions of the canvas: cx, cy, rx, ry, rotation, tone, opacity.
# Stronger near the edges and corners, quiet in the middle where information usually sits.
FIELDS = {
    'haze': ((.06, .00, .70, .54, -8, 'hi', 1), (.98, 1.0, .74, .60, 14, 'depth', 1),
             (.94, .12, .46, .44, 24, 'haze', 1), (.00, .98, .50, .32, -10, 'haze', 1)),
    'silk': ((.30, .08, 1.05, .30, -14, 'hi', 1), (.70, .96, 1.05, .30, -14, 'depth', .55),
             (.62, .46, .90, .14, -14, 'hi', .35)),
    'studio': (),
}


def f(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.')


class Shape:
    """A rounded box; an organic blob inscribed in the same box when `blob` > 0; or, with `axo`, a rounded
    square plate seen from above and in front (a subtle axonometric), inscribed in the same box."""

    def __init__(self, x, y, w, h, r=None, blob=0, seed=1, axo=False):
        self.x, self.y, self.w, self.h, self.blob, self.seed, self.axo = x, y, w, h, blob, seed, axo
        self.s = min(w, h)
        self.r = r

    def moved(self, dx, dy):
        return Shape(self.x + dx, self.y + dy, self.w, self.h, self.r, self.blob, self.seed, self.axo)

    def _axo(self, r, inset):
        W, H = self.w / 2, self.h / 2
        cx, cy, diag = self.x + W, self.y + H, math.hypot(W, H)
        rho = max(.05, min(.9, (r - inset) * 2.83 / self.w))  # corner radius in plan units
        W, H = W - inset * diag / H, H - inset * diag / W  # offset the slanted edges by `inset`
        def p(u, v):
            return f'{f(cx + (u - v) / 2 * W)} {f(cy + (u + v) / 2 * H)}'
        c, d = rho * .4477, ''
        for i in range(4):  # one side and its corner, then turn the plan a quarter
            rot = (lambda u, v, i=i: [(u, v), (-v, u), (-u, -v), (v, -u)][i])
            a, b, e, g = rot(1 - rho, -1), rot(1 - c, -1), rot(1, -1 + c), rot(1, -1 + rho)
            d += ('M' if not i else 'L') + p(*rot(-1 + rho, -1)) + 'L' + p(*a) + 'C' + ' '.join(p(*q) for q in (b, e, g))
        return d + 'Z'

    def radius(self, material):
        return self.r if self.r is not None else RADIUS[material] * self.s

    def d(self, r, inset=0):
        x, y, w, h = self.x + inset, self.y + inset, self.w - 2 * inset, self.h - 2 * inset
        if self.axo:
            return self._axo(r, inset)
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
    def __init__(self, width, height, title, desc, contrast='balanced', background='haze', intensity=1.0, dark=False,
                 tint_strength=TINT_STRENGTH):
        if background not in BACKGROUNDS:
            raise ValueError(f'unknown background: {background}')
        self.contrast, self.mode = contrast, MODES[contrast]
        self.background, self.intensity, self.dark = background, intensity, dark
        self.tone = DARK if dark else LIGHT
        self.intensity = max(0.0, min(1.0, intensity))
        self.tint_strength, self.family = max(0.0, min(1.0, tint_strength)), None  # family: set while a material is drawn
        self.ink, self.muted = self.tone['ink'], self.tone['muted']
        self.w, self.h, self.title, self.desc = width, height, title, desc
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
        stops = [' '.join([o, self.paint(c), *a]) for o, c, *a in map(str.split, stops)]
        def make(i):
            out = f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
            for stop in stops:
                o, c, *a = stop.split()
                out += f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a[0]}"' if a else '') + '/>'
            return out + '</linearGradient>'
        return self._def(('grad', tuple(stops), x1, y1, x2, y2), make)

    def paint(self, markup):
        """Resolve every `#RRGGBB~` in `markup`: the localized tint of the material being drawn."""
        return re.sub('(#[0-9A-F]{6})~', lambda m: tinted(m[1], self.family, self.tint_strength), markup)

    def field(self, cx, cy, rx, ry, rot, color, opacity):
        """A broad elliptical pool of light or shade whose edge cannot be seen: eased falloff, no filter."""
        ease = ((0, 1), (.22, .86), (.45, .56), (.68, .24), (.86, .06), (1, 0))
        def make(i):
            stops = ''.join(f'<stop offset="{o}" stop-color="{color}" stop-opacity="{f(opacity * a)}"/>' for o, a in ease)
            return (f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" '
                    f'gradientTransform="translate({f(cx)} {f(cy)}) rotate({rot}) scale({f(rx)} {f(ry)})">{stops}</radialGradient>')
        return self._def(('field', cx, cy, rx, ry, rot, color, round(opacity, 3)), make)

    def clip(self, d):
        return self._def(('clip', d), lambda i: f'<clipPath id="{i}"><path d="{d}" clip-rule="evenodd"/></clipPath>')

    def brush(self):
        # Fine horizontal metallic streaks: a material texture, never used on the background.
        return self._def('brush', lambda i: f'<filter id="{i}" x="0" y="0" width="100%" height="100%">'
                         '<feTurbulence type="fractalNoise" baseFrequency="0.002 1.4" numOctaves="2" seed="7"/>'
                         '<feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  1.0 0 0 0 -0.45"/>'
                         '<feComposite in2="SourceGraphic" operator="in"/></filter>')

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}" data-contrast="{self.contrast}" data-background="{self.background}" data-tint="{f(self.tint_strength)}"'
                f'{" data-theme=" + chr(34) + "dark" + chr(34) if self.dark else ""} role="img" aria-labelledby="title desc">\n'
                f'<title id="title">{escape(self.title)}</title>\n<desc id="desc">{escape(self.desc)}</desc>\n'
                f'<defs>\n' + '\n'.join(self.defs) + '\n</defs>\n' + '\n'.join(self.body) + '\n</svg>\n')


def atmosphere(doc):
    """The background: a base tone plus two to four broad, overlapping light and shade fields."""
    t, w, h = doc.tone, doc.w, doc.h
    if doc.background == 'studio':
        return f'<rect width="{w}" height="{h}" fill="{t["studio"]}"/>'
    out = f'<rect width="{w}" height="{h}" fill="{t["base"]}"/>'
    for cx, cy, rx, ry, rot, tone, op in FIELDS[doc.background]:
        gid = doc.field(cx * w, cy * h, rx * w, ry * h, rot, t[tone], min(1, op * doc.intensity))
        out += f'<rect width="{w}" height="{h}" fill="url(#{gid})"/>'
    return out


def _shadow(doc, d, dy, sd, opacity, dx=0, color='#1F1F1F'):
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
    doc.family = FAMILY.get(material)
    x, y, w, h = shape.x, shape.y, shape.w, shape.h
    out = [f'<g data-material="{material}">']
    add = out.append

    P = lambda u, v: f'{f(x + w * u)} {f(y + h * v)}'  # a point in the shape's box
    if material == 'flat':
        add(f'<path data-silhouette="1" d="{d}" fill="{tint or SURFACE}" stroke="{doc.mode["flat_stroke"]}" stroke-width="{f(doc.mode["flat_w"])}"/>')

    elif material == 'matte-ceramic':
        # Dense white body: a nearly flat face, restrained shade on the far edges, and a precise chamfer
        # that is lit toward the light and shaded away from it. No bright rim: that would read as glass.
        clip = doc.clip(d)
        if shadow:
            add(_shadow(doc, d, s * .07, s * .07, .14 * k, dx=s * .015))
            add(_shadow(doc, d, s * .012, s * .012, .18 * k))
        face = doc.grad(['0 #FFFFFF', '.6 #FBFBFB', '1 #F1F1F1'], x2=.55, y2=1)
        add(f'<path data-silhouette="1" d="{d}" fill="{tint or f"url(#{face})"}"/>')
        add(_inner(doc, d, clip, '#868686', s * .05, s * .028, .24, dx=-s * .014, dy=-s * .02))
        chamfer = doc.grad(['0 #FFFFFF .9', '.45 #FFFFFF 0', '.6 #7E7E7E 0', '1 #7E7E7E .3'], x2=1, y2=1)
        add(f'<path d="{shape.d(r, .9)}" fill="none" stroke="url(#{chamfer})" stroke-width="1.2"/>')
        add(f'<path d="{d}" fill="none" stroke="#8E8E8E" stroke-opacity="{f(.6 * k)}" stroke-width=".8"/>')

    elif material == 'soft-clay':
        # Pressed pad: a short white lift toward the light, a soft cast away from it, cushioned edges
        # inside a silhouette that stays defined all the way round.
        clip = doc.clip(d)
        if shadow:
            add(_shadow(doc, d, -s * .02, s * .028, .55, dx=-s * .018, color='#FFFFFF'))
            add(_shadow(doc, d, s * .06, s * .055, .18 * k, dx=s * .03))
            add(_shadow(doc, d, s * .012, s * .012, .15 * k))
        face = doc.grad(['0 #F7F7F7', '.55 #EEEEEE', '1 #E0E0E0'], x2=1, y2=1)
        add(f'<path data-silhouette="1" d="{d}" fill="{tint or f"url(#{face})"}"/>')
        add(_inner(doc, d, clip, '#FFFFFF', s * .08, s * .03, .88, dx=s * .018, dy=s * .025))
        add(_inner(doc, d, clip, '#888888', s * .07, s * .034, .32, dx=-s * .018, dy=-s * .025))
        add(f'<path d="{d}" fill="none" stroke="#9A9A9A" stroke-opacity="{f(.6 * k)}" stroke-width=".8"/>')

    elif material == 'satin-metal':
        clip = doc.clip(d)
        if shadow:
            add(_shadow(doc, d, s * .045, s * .045, .18 * k, dx=s * .01))
            add(_shadow(doc, d, s * .01, s * .01, .24 * k))
        face = doc.grad(['0 #E2E2E2', '.24 #EDEDED', '.56 #D2D2D2', '.84 #C0C0C0', '1 #D2D2D2'])
        add(f'<path data-silhouette="1" d="{d}" fill="url(#{face})"/>')
        if s >= 48:
            add(f'<g clip-path="url(#{clip})"><rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" '
                f'fill="#FFFFFF" opacity=".18" filter="url(#{doc.brush()})"/></g>')
        edge = doc.grad(['0 #FFFFFF .95', '.3 #FFFFFF .2', '.75 #6B6B6B .2', '1 #6B6B6B .7'])
        add(f'<path d="{shape.d(r, .6)}" fill="none" stroke="url(#{edge})" stroke-width="1.2"/>')
        add(f'<path d="{d}" fill="none" stroke="#858585" stroke-opacity=".7" stroke-width=".75"/>')

    elif material == 'soft-polished-metal':
        # Polished metal under a large soft light: a broad pale reflection, one medium-tone sweep that
        # drifts across the diagonal, thin highlights. No black band: nothing on the face is darker than mid grey.
        clip = doc.clip(d)
        if shadow:
            add(_shadow(doc, d, s * .055, s * .05, .2 * k, dx=s * .01))
            add(_shadow(doc, d, s * .01, s * .012, .2 * k))
        base = doc.grad(['0 #F4F4F4', '.32 #E7E7E7', '.62 #C8C8C8', '1 #EEEEEE'], x2=.45, y2=1)
        add(f'<path data-silhouette="1" d="{d}" fill="url(#{base})"/>')
        add(f'<g clip-path="url(#{clip})">'
            f'<path d="M{f(x - w * .1)} {f(y + h * .78)}C{f(x + w * .30)} {f(y + h * .70)} {f(x + w * .55)} {f(y + h * .50)} {f(x + w * 1.1)} {f(y + h * .30)}'
            f'V{f(y + h * .58)}C{f(x + w * .62)} {f(y + h * .74)} {f(x + w * .35)} {f(y + h * .94)} {f(x - w * .1)} {f(y + h * 1.04)}Z" '
            f'fill="#A1A1A1" opacity=".62" filter="url(#{doc.blur(s * .055)})"/>'
            f'<path d="M{f(x - w * .1)} {f(y + h * .50)}C{f(x + w * .28)} {f(y + h * .46)} {f(x + w * .55)} {f(y + h * .26)} {f(x + w * 1.1)} {f(y + h * .04)}" '
            f'fill="none" stroke="#FFFFFF~" stroke-width="{f(s * .2)}" opacity=".85" filter="url(#{doc.blur(s * .05)})"/>'
            # Localized specular: the crisp lower edge of the light, and one small glint near the source.
            f'<path d="M{P(-.1, .61)}C{P(.28, .57)} {P(.55, .37)} {P(1.1, .15)}" fill="none" stroke="#FFFFFF~" '
            f'stroke-width="{f(max(.8, s * .012))}" opacity=".8" filter="url(#{doc.blur(s * .004)})"/>'
            f'<ellipse cx="{f(x + w * .25)}" cy="{f(y + h * .2)}" rx="{f(w * .075)}" ry="{f(h * .022)}" fill="#FFFFFF" '
            f'transform="rotate(-22 {P(.25, .2)})" filter="url(#{doc.blur(s * .007)})"/></g>')
        add(_inner(doc, d, clip, '#767676', s * .04, s * .014, .4))
        edge = doc.grad(['0 #FFFFFF~ .95', '.3 #FFFFFF .5', '.55 #FFFFFF .12', '.8 #FFFFFF .5', '1 #FFFFFF~ .9'], x2=1, y2=1)
        add(f'<path d="{shape.d(r, .8)}" fill="none" stroke="url(#{edge})" stroke-width="1.5"/>')
        add(f'<path d="{d}" fill="none" stroke="#818181" stroke-opacity=".7" stroke-width=".75"/>')

    elif material == 'mirror-chrome':
        # Opt-in, high drama: a calm studio reflected in a still, gently convex face. One dark sweep that
        # drifts across the middle, a broad light above it, a floor bounce below.
        clip = doc.clip(d)
        if shadow:
            add(_shadow(doc, d, s * .06, s * .045, .28 * k))
        base = doc.grad(['0 #FFFFFF', '.34 #D9D9D9', '.62 #919191', '1 #EBEBEB'], x2=.35, y2=1)
        add(f'<path data-silhouette="1" d="{d}" fill="url(#{base})"/>')
        add(f'<g clip-path="url(#{clip})">'
            f'<path d="M{f(x - w * .1)} {f(y + h * .57)}C{f(x + w * .30)} {f(y + h * .45)} {f(x + w * .62)} {f(y + h * .68)} {f(x + w * 1.1)} {f(y + h * .50)}'
            f'V{f(y + h * .68)}C{f(x + w * .62)} {f(y + h * .90)} {f(x + w * .30)} {f(y + h * .66)} {f(x - w * .1)} {f(y + h * .80)}Z" '
            f'fill="#1A1A1A" opacity=".9" filter="url(#{doc.blur(s * .02)})"/>'
            f'<path d="M{f(x - w * .1)} {f(y + h * .22)}C{f(x + w * .30)} {f(y + h * .12)} {f(x + w * .62)} {f(y + h * .30)} {f(x + w * 1.1)} {f(y + h * .16)}" '
            f'fill="none" stroke="#FFFFFF" stroke-width="{f(s * .17)}" opacity=".95" filter="url(#{doc.blur(s * .035)})"/>'
            f'<path d="M{f(x)} {f(y + h * .97)}C{f(x + w * .35)} {f(y + h * .88)} {f(x + w * .65)} {f(y + h * 1.0)} {f(x + w)} {f(y + h * .90)}" '
            f'fill="none" stroke="#F6F6F6~" stroke-width="{f(s * .09)}" opacity=".9" filter="url(#{doc.blur(s * .028)})"/>'
            # Fine structure a real mirror shows: a thin far-wall line, a crisp glint under the sweep, one hot spot.
            f'<path d="M{f(x - w * .1)} {f(y + h * .41)}C{f(x + w * .30)} {f(y + h * .31)} {f(x + w * .62)} {f(y + h * .50)} {f(x + w * 1.1)} {f(y + h * .35)}" '
            f'fill="none" stroke="#2F2F2F" stroke-width="{f(max(.8, s * .014))}" opacity=".45" filter="url(#{doc.blur(s * .005)})"/>'
            f'<path d="M{f(x - w * .1)} {f(y + h * .845)}C{f(x + w * .30)} {f(y + h * .70)} {f(x + w * .62)} {f(y + h * .94)} {f(x + w * 1.1)} {f(y + h * .72)}" '
            f'fill="none" stroke="#FFFFFF" stroke-width="{f(max(.8, s * .012))}" opacity=".9" filter="url(#{doc.blur(s * .004)})"/>'
            f'<ellipse cx="{f(x + w * .27)}" cy="{f(y + h * .17)}" rx="{f(w * .08)}" ry="{f(h * .028)}" fill="#FFFFFF" '
            f'transform="rotate(-8 {f(x + w * .27)} {f(y + h * .17)})" filter="url(#{doc.blur(s * .006)})"/></g>')
        add(_inner(doc, d, clip, '#111111', s * .05, s * .015, .5))
        edge = doc.grad(['0 #FFFFFF .92', '.5 #FFFFFF .12', '1 #FFFFFF .78'], x2=1, y2=1)
        add(f'<path d="{shape.d(r, .7)}" fill="none" stroke="url(#{edge})" stroke-width="1.35"/>')
        add(f'<path d="{d}" fill="none" stroke="#5D5D5D" stroke-opacity=".65" stroke-width=".75"/>')

    elif material == 'liquid-chrome':
        blob = shape if shape.blob or shape.r is not None else Shape(x, y, w, h, blob=.16, seed=shape.seed)
        d = blob.d(r)
        clip = doc.clip(d)
        if shadow:
            add(_shadow(doc, d, s * .06, s * .045, .30 * k))
            add(_shadow(doc, d, s * .01, s * .012, .2 * k))
        base = doc.grad(['0 #FFFFFF', '.30 #D7D7D7', '.62 #9E9E9E', '1 #E7E7E7'], x2=.6, y2=1)
        add(f'<path data-silhouette="1" d="{d}" fill="url(#{base})"/>')
        add(f'<g clip-path="url(#{clip})">'
            # One curvature: the light, the fold and the glint under it follow the same wave.
            f'<path d="M{P(-.1, .64)}C{P(.25, .32)} {P(.45, .88)} {P(1.1, .42)}V{f(y + h * .60)}'
            f'C{P(.45, 1.06)} {P(.25, .50)} {P(-.1, .82)}Z" fill="#727272" opacity=".72" filter="url(#{doc.blur(s * .018)})"/>'
            f'<path d="M{P(-.1, .32)}C{P(.25, .0)} {P(.45, .56)} {P(1.1, .10)}" '
            f'fill="none" stroke="#FFFFFF~" stroke-width="{f(s * .16)}" opacity=".95" filter="url(#{doc.blur(s * .022)})"/>'
            f'<path d="M{P(-.1, .875)}C{P(.25, .555)} {P(.45, 1.115)} {P(1.1, .655)}" fill="none" stroke="#FFFFFF" '
            f'stroke-width="{f(max(.8, s * .012))}" opacity=".85" filter="url(#{doc.blur(s * .004)})"/>'
            f'<path d="M{f(x + w * .05)} {f(y + h * .98)}C{f(x + w * .35)} {f(y + h * .78)} {f(x + w * .65)} {f(y + h * 1.02)} {f(x + w * .95)} {f(y + h * .80)}" '
            f'fill="none" stroke="#F6F6F6~" stroke-width="{f(s * .09)}" opacity=".9" filter="url(#{doc.blur(s * .028)})"/>'
            f'<ellipse cx="{f(x + w * .30)}" cy="{f(y + h * .22)}" rx="{f(w * .09)}" ry="{f(h * .035)}" fill="#FFFFFF" '
            f'transform="rotate(-18 {f(x + w * .30)} {f(y + h * .22)})" filter="url(#{doc.blur(s * .008)})"/></g>')
        add(_inner(doc, d, clip, '#404040', s * .05, s * .015, .4))
        edge = doc.grad(['0 #FFFFFF .92', '.5 #FFFFFF .12', '1 #FFFFFF .78'], x2=1, y2=1)
        add(f'<path d="{blob.d(r, .7)}" fill="none" stroke="url(#{edge})" stroke-width="1.35"/>')
        add(f'<path d="{d}" fill="none" stroke="#5D5D5D" stroke-opacity=".65" stroke-width=".75"/>')

    elif material == 'glossy-enamel':
        # Opaque lacquer: a white diffuse body under a clear coat. The coat shows one small softbox near
        # the light, a thin lit top edge and a soft bounce on the lower edge; the rest stays body.
        clip = doc.clip(d)
        if shadow:
            add(_shadow(doc, d, s * .055, s * .05, .18 * k, dx=s * .01))
            add(_shadow(doc, d, s * .01, s * .012, .20 * k))
        if tint:
            add(f'<path data-silhouette="1" d="{d}" fill="{tint}"/>')
            body = doc.grad(['0 #FFFFFF .18', '.5 #FFFFFF 0', '1 #151515 .18'])
            add(f'<path d="{d}" fill="url(#{body})"/>')
        else:
            body = doc.grad(['0 #F6F6F6', '.55 #EFEFEF', '1 #DCDCDC'])
            add(f'<path data-silhouette="1" d="{d}" fill="url(#{body})"/>')
        add(_inner(doc, d, clip, '#6F6F6F', s * .06, s * .03, .2, dx=-s * .012, dy=-s * .018))
        add(_inner(doc, d, clip, '#FFFFFF', s * .03, s * .01, .85, dy=s * .014))
        box = Shape(x + w * .13, y + h * .10, w * .40, h * .12, r=h * .05)
        sheen = doc.grad(['0 #FFFFFF 1', '1 #FFFFFF .6'])
        bounce = doc.grad(['0 #FFFFFF~ 0', '1 #FFFFFF~ .45'])
        add(f'<g clip-path="url(#{clip})"><path d="{box.d(box.r)}" fill="url(#{sheen})" filter="url(#{doc.blur(s * .008)})"/>'
            f'<rect x="{f(x)}" y="{f(y + h * .78)}" width="{f(w)}" height="{f(h * .22)}" fill="url(#{bounce})" filter="url(#{doc.blur(s * .03)})"/></g>')
        add(f'<path d="{d}" fill="none" stroke="#878787" stroke-opacity=".6" stroke-width=".8"/>')

    elif material == 'silver-glass':
        # Signature: a controlled silver face; softly shaded lateral rims where the pane is seen through
        # its thickness; a rim band dark on the sides with crisp light on the upper and lower edges; one
        # thin functional outline. No cast shadow: it is a pane, not an object on paper.
        face = doc.grad(['0 #F7F7F7', '.38 #EFEFEF', '.80 #DEDEDE', '1 #E9E9E9'])
        a = min(.45, s * .13 / w)  # the lateral shade keeps its width on wide panes
        side = doc.grad(['0 #6F6F6F~ .34', f'{a * .4:.4f} #6F6F6F~ .12', f'{a:.4f} #6F6F6F~ 0', f'{1 - a:.4f} #6F6F6F~ 0',
                         f'{1 - a * .4:.4f} #6F6F6F~ .12', '1 #6F6F6F~ .34'], x2=1, y2=0)
        rim = doc.grad(['0 #FFFFFF', '.10 #F6F6F6', '.30 #6A6A6A~', '.70 #6A6A6A~', '.90 #EFEFEF', '1 #FFFFFF'])
        glint = doc.grad(['0 #FFFFFF .95', '.14 #FFFFFF 0', '.86 #FFFFFF 0', '1 #FFFFFF .85'])
        add(f'<path data-silhouette="1" d="{d}" fill="url(#{face})" stroke="#676767" stroke-width="1.15"/>')
        add(f'<path d="{d}" fill="url(#{side})"/>')
        add(_inner(doc, d, doc.clip(d), '#8A8A8A~', s * .07, s * .035, .3))  # internal shade where the pane thickens
        add(f'<path d="{shape.d(r, 1.7)}" fill="none" stroke="url(#{rim})" stroke-width="2.4"/>')
        add(f'<path d="{shape.d(r, 3.5)}" fill="none" stroke="url(#{glint})" stroke-width="1.1"/>')

    elif material == 'frosted-glass':
        # A sheet with thickness that scatters: the scene behind arrives softened and lifted; the lip is
        # denser, lit toward the light and cool where it is thick.
        clip = doc.clip(d)
        lip = max(3, s * .045)
        if shadow:
            add(_shadow(doc, d, s * .045, s * .05, .12 * k, dx=s * .01))
            add(_shadow(doc, d, s * .01, s * .012, .1 * k))
        if backdrop:
            add(f'<g clip-path="url(#{clip})"><use href="#{backdrop}" xlink:href="#{backdrop}" filter="url(#{doc.blur(max(3, s * .045))})"/></g>')
        veil = doc.grad(['0 #FFFFFF .46', '.6 #FFFFFF .24', '1 #F6F6F6 .3'] if backdrop else ['0 #FFFFFF', '1 #F3F3F3'])
        add(f'<path data-silhouette="1" d="{d}" fill="url(#{veil})"/>')
        band = doc.grad(['0 #FFFFFF .6', '.45 #FFFFFF .15', '1 #808080~ .3'], x2=1, y2=1)
        seam = doc.grad(['0 #FFFFFF .8', '.5 #FFFFFF .1', '1 #707070~ .4'], x2=1, y2=1)
        add(f'<path d="{d}{shape.d(r, lip)}" fill-rule="evenodd" fill="url(#{band})"/>')
        add(f'<path d="{shape.d(r, lip)}" fill="none" stroke="url(#{seam})" stroke-width=".9"/>')
        add(_inner(doc, d, clip, '#929292~', s * .08, s * .035, .45))
        edge = doc.grad(['0 #FFFFFF 1', '.18 #FFFFFF .55', '.5 #959595~ .6', '.82 #FFFFFF .5', '1 #FFFFFF .95'])
        add(f'<path d="{shape.d(r, .9)}" fill="none" stroke="url(#{edge})" stroke-width="1.6"/>')
        add(f'<path d="{d}" fill="none" stroke="#777777" stroke-opacity="{f(.5 * k)}" stroke-width=".8"/>')

    elif material == 'liquid-glass':
        # A clear, thick slab with a rounded lip. Seen from above and in front, the flat centre shifts the
        # scene and the lip compresses it, so a line bends through the lip and is displaced inside. The
        # lip is lit toward the light, shaded away from it, and throws a caustic onto the far inner edge.
        clip = doc.clip(d)
        cx, cy = x + w / 2, y + h / 2
        lip = max(5, s * .09)
        inn = shape.d(r, lip)
        ring, centre = doc.clip(d + inn), doc.clip(inn)
        if shadow:
            add(_shadow(doc, d, s * .06, s * .05, .14 * k, dx=s * .01))
            add(_shadow(doc, d, s * .01, s * .012, .12 * k))
        if backdrop:
            def sample(scale, clip_id, shift=0, sd=0):
                flt = f' filter="url(#{doc.blur(sd)})"' if sd else ''
                return (f'<g clip-path="url(#{clip_id})"><use href="#{backdrop}" xlink:href="#{backdrop}" '
                        f'transform="translate({f(cx)} {f(cy - shift)}) scale({scale}) translate({f(-cx)} {f(-cy)})"{flt}/></g>')
            add(sample(1.05, clip, lip * .45))
            add(sample(.82, ring, lip * .15, .5))
        add(f'<path data-silhouette="1" d="{d}" fill="#FFFFFF" fill-opacity="{.06 if backdrop else 1}"/>')
        lipfill = doc.grad(['0 #FFFFFF .32', '.5 #FFFFFF 0', '1 #BFBFBF~ .2'], x2=1, y2=1)
        add(f'<path d="{d}{inn}" fill-rule="evenodd" fill="url(#{lipfill})"/>')
        add(_inner(doc, d, ring, '#FFFFFF', lip * .9, lip * .22, .95, dx=lip * .3, dy=lip * .4))
        add(_inner(doc, d, ring, '#4E4E4E~', lip * .9, lip * .28, .4, dx=-lip * .3, dy=-lip * .4))
        add(_inner(doc, inn, centre, '#FFFFFF', lip * .7, lip * .3, .75, dx=-lip * .2, dy=-lip * .28))
        seam = doc.grad(['0 #5E5E5E~ .5', '.5 #5E5E5E~ .1', '1 #FFFFFF .75'], x2=1, y2=1)
        add(f'<path d="{inn}" fill="none" stroke="url(#{seam})" stroke-width="1"/>')
        edge = doc.grad(['0 #FFFFFF 1', '.4 #888888~ .45', '.6 #888888~ .4', '1 #FFFFFF .95'], x2=1, y2=1)
        add(f'<path d="{shape.d(r, .9)}" fill="none" stroke="url(#{edge})" stroke-width="1.6"/>')
        add(f'<path d="{d}" fill="none" stroke="#606060" stroke-opacity="{f(.5 * k)}" stroke-width=".8"/>')

    out.append('</g>')
    doc.add(doc.paint(''.join(out)))
    doc.family = None


def stack(doc, material, shape, layers=2, dx=0, dy=0, *, backdrop=None):
    """Minimal 2.5D object: `layers` copies of one surface, each offset by (dx, dy) behind the front one.
    Slabs (dy > 0, a chip or module), fanned cards (dx > 0, dy < 0, frames or packages), platters (storage).
    Each upper glass layer samples the scene plus the layers already drawn beneath it."""
    doc.n += 1
    below, k = backdrop, doc.n  # surface() advances doc.n, so fix this object's number first
    for n, i in enumerate(reversed(range(layers))):
        ident = f'stack{k}-{n}'
        doc.add(f'<g id="{ident}">')
        surface(doc, material, shape.moved(dx * i, dy * i), backdrop=below, shadow=n == 0 or dy <= 0)
        doc.add('</g>')
        if backdrop and n < layers - 1:
            doc.defs.append(f'<g id="{ident}-under"><use href="#{below}" xlink:href="#{below}"/>'
                            f'<use href="#{ident}" xlink:href="#{ident}"/></g>')
            below = f'{ident}-under'

# The turned edge of a plate, per material: left-to-right tones, and the contour colour if it has one.
_METAL = ['0 #202020', '.18 #969696', '.42 #F7F7F7', '.6 #626262', '.82 #ECECEC', '1 #202020']
_SOFT = ['0 #9A9A9A', '.22 #CFCFCF', '.44 #C4C4C4', '.5 #FFFFFF~', '.56 #B9B9B9', '.85 #E8E8E8', '1 #9A9A9A']
WALL = {
    'flat': (['0 #F4F4F4', '1 #F4F4F4'], EDGE),
    'soft-clay': (['0 #E4E4E4', '.4 #DEDEDE', '.6 #CECECE', '1 #C2C2C2'], None),  # diffuse: lit left, shaded right
    'matte-ceramic': (['0 #EFEFEF', '.4 #E9E9E9', '.6 #D9D9D9', '1 #CDCDCD'], None),
    'satin-metal': (['0 #8D8D8D', '.3 #DDDDDD', '.7 #B8B8B8', '1 #818181'], '#858585'),
    'soft-polished-metal': (_SOFT, '#818181'),
    'mirror-chrome': (_METAL, '#555555'),
    'liquid-chrome': (_SOFT, '#818181'),
    'glossy-enamel': (['0 #B0B0B0', '.35 #E6E6E6~', '1 #A4A4A4'], '#878787'),
    'silver-glass': (['0 #8E8E8E~', '.3 #EFEFEF', '.7 #F7F7F7', '1 #8E8E8E~'], '#676767'),
    'frosted-glass': (['0 #FFFFFF .55', '.5 #FFFFFF .3', '1 #CFCFCF~ .6'], '#959595'),
    'liquid-glass': (['0 #8A8A8A~ .5', '.22 #FFFFFF .3', '.5 #FFFFFF .12', '.78 #FFFFFF .28', '1 #8A8A8A~ .55'], '#797979'),
}


def plate(doc, material, shape, t, *, backdrop=None, shadow=True):
    """A surface with visible thickness `t`: its turned edge below, the face on top."""
    r = shape.radius(material)
    low = shape.moved(0, t)
    half = shape.w / 2
    if shape.axo:  # the rounded tips stop short of the box
        half *= 1 - .2929 * max(.05, min(.9, r * 2.83 / shape.w))
    cx, cy = shape.x + shape.w / 2, shape.y + shape.h / 2
    sweep = shape.d(r) + low.d(r) + f'M{f(cx - half)} {f(cy)}H{f(cx + half)}v{f(t)}H{f(cx - half)}Z'
    stops, line = WALL[material]
    doc.family = FAMILY.get(material)
    out = f'<g data-material="{material}">'
    if shadow:
        k = doc.mode['edge_k']
        out += _shadow(doc, low.d(r), shape.s * .10, shape.s * .09, .2 * k) + _shadow(doc, low.d(r), shape.s * .02, shape.s * .02, .18 * k)
    out += f'<path d="{sweep}" fill="url(#{doc.grad(stops, x2=1, y2=0)})"/>'
    if line:  # the lower contour only: stroking the whole sweep would draw construction lines inside a glass edge
        out += f'<path d="{low.d(r)}" fill="none" stroke="{line}" stroke-width=".9" stroke-opacity=".7"/>'
    out += '</g>'
    doc.add(doc.paint(out))
    surface(doc, material, shape, backdrop=backdrop, shadow=False)


def slabs(doc, material, cx, cy, w, *, backdrop=None):
    """Focal 2.5D object: two square plates seen from above and in front, the upper floating over the lower.
    (cx, cy) is the centre of the upper face. Glass shows the lower plate through the upper one."""
    h, t, pitch = w * .52, w * .055, w * .2
    up = Shape(cx - w / 2, cy - h / 2, w, h, r=w * .12, axo=True)
    doc.n += 1
    low, under = f'slab{doc.n}', backdrop
    doc.add(f'<g id="{low}">')
    plate(doc, material, up.moved(0, pitch), t, backdrop=backdrop)
    doc.add('</g>')
    if backdrop:
        under = f'{low}-under'
        doc.defs.append(f'<g id="{under}"><use href="#{backdrop}" xlink:href="#{backdrop}"/>'
                        f'<use href="#{low}" xlink:href="#{low}"/></g>')
    plate(doc, material, up, t, backdrop=under, shadow=False)


def on_slab(cx, cy, markup):
    """Lay flat artwork drawn around (0, 0) onto the upper face of `slabs`."""
    return f'<g transform="translate({f(cx)} {f(cy)}) scale(1 .52) rotate(45)">{markup}</g>'


def text(x, y, s, size, *, weight=400, fill=INK, anchor='start'):
    s = str(s).replace('&', '&amp;').replace('<', '&lt;')
    return f'<text x="{f(x)}" y="{f(y)}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>'


FONT = 'Inter, "Noto Sans", "Helvetica Neue", Arial, sans-serif'
ACCENT, ACCENT_INK = '#80C5FF', '#1C4B70'
# Per scene and family: (dominant, complement). Text, icons, charts and connectors stay flat.
ASSIGN = {
    'architecture': {'matte': ('matte-ceramic', 'soft-clay'), 'polished': ('glossy-enamel', 'soft-polished-metal'),
                     'glassy': ('silver-glass', 'frosted-glass')},
    'slide': {'matte': ('matte-ceramic', 'soft-clay'), 'polished': ('soft-polished-metal', 'glossy-enamel'),
              'glassy': ('liquid-glass', 'silver-glass')},
}


def backdrop(doc, traces='', under='', ident='scene'):
    """The clean scene that Frosted and Liquid Glass sample by id: atmosphere, parents (`under`) and
    optional purposeful traces. Nothing that is information goes in here."""
    doc.add(f'<g id="{ident}"><g data-background="{doc.background}">{atmosphere(doc)}</g>{under}'
            + (f'<path d="{traces}" stroke="#66737F" stroke-width="4" stroke-linecap="round" fill="none"/>' if traces else '')
            + '</g>')
    return ident


def arrow_marker(doc):
    doc.defs.append('<marker id="arrow" viewBox="0 0 10 10" markerWidth="10" markerHeight="10" refX="9.5" refY="5" orient="auto" '
                    f'markerUnits="userSpaceOnUse"><path d="M0 0 10 5 0 10Z" fill="{doc.ink}"/></marker>')


def atlas(contrast='balanced', background='haze', intensity=1.0, tint_strength=TINT_STRENGTH):
    """Controlled test: every preset on the same ground over the same trace."""
    doc = Doc(1536, 1000, 'Matter Design material atlas',
              'Nine material presets in three families, plus Flat. The same short trace runs under every tile.',
              contrast=contrast, background=background, intensity=intensity, tint_strength=tint_strength)
    tiles = [(40 + col * 496 + 36, 160 + row * 250) for col in range(3) for row in range(3)]
    scene = backdrop(doc, ''.join(f'M{x - 30} {y + 150}L{x + 230} {y + 70}' for x, y in tiles))
    for col, (family, mats) in enumerate(FAMILIES.items()):
        px = 40 + col * 496
        for row, m in enumerate(mats):
            surface(doc, m, Shape(px + 36, 160 + row * 250, 200, 200), backdrop=scene)
    surface(doc, 'flat', Shape(1536 - 40 - 150, 40, 110, 110))
    doc.add(f"<g font-family='{FONT}'>")
    for col, (family, mats) in enumerate(FAMILIES.items()):
        px = 40 + col * 496
        doc.add(text(px + 36, 104, family.upper(), 44, weight=700, fill=doc.ink))
        for row, m in enumerate(mats):
            for i, word in enumerate(m.replace('-', ' ').title().split()):
                doc.add(text(px + 270, 160 + row * 250 + 92 + i * 34, word, 28, fill=doc.ink))
    doc.add(text(1536 - 40 - 165, 104, 'Flat', 28, anchor='end', fill=doc.ink), '</g>')
    return doc.svg()


def _icon(kind, cx, cy, ink=INK):
    """Pictures First: crisp 28 x 28 line icons in ink, drawn above every material."""
    x, y = cx - 14, cy - 14
    s = f'stroke="{ink}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    if kind == 'imu':
        return (f'<g {s}><path d="M{f(cx)} {f(y + 3)}V{f(y + 15)}M{f(cx)} {f(y + 15)}L{f(x + 4)} {f(y + 23)}M{f(cx)} {f(y + 15)}L{f(x + 24)} {f(y + 23)}"/>'
                f'<circle cx="{f(cx)}" cy="{f(y + 15)}" r="2.2" fill="{ink}" stroke="none"/>'
                f'<path d="M{f(cx - 3)} {f(y + 6)}L{f(cx)} {f(y + 3)}L{f(cx + 3)} {f(y + 6)}"/></g>')
    if kind in ('sync', 'clock'):
        return (f'<g {s}><circle cx="{f(cx)}" cy="{f(cy)}" r="10.5"/>'
                f'<path d="M{f(cx)} {f(y + 8)}V{f(cy)}L{f(cx + 5)} {f(cy + 3)}"/></g>')
    if kind == 'actuator':
        return (f'<g {s}><circle cx="{f(cx)}" cy="{f(cy)}" r="4.5"/>'
                f'<path d="M{f(cx)} {f(y + 3)}V{f(y + 6)}M{f(cx)} {f(y + 22)}V{f(y + 25)}M{f(x + 3)} {f(cy)}H{f(x + 6)}M{f(x + 22)} {f(cy)}H{f(x + 25)}"/>'
                f'<path d="M{f(x + 6)} {f(y + 6)}L{f(x + 8.5)} {f(y + 8.5)}M{f(x + 19.5)} {f(y + 19.5)}L{f(x + 22)} {f(y + 22)}'
                f'M{f(x + 22)} {f(y + 6)}L{f(x + 19.5)} {f(y + 8.5)}M{f(x + 8.5)} {f(y + 19.5)}L{f(x + 6)} {f(y + 22)}"/></g>')
    if kind == 'encoder':
        return (f'<g {s}><path d="M{f(x + 3)} {f(y + 5)}L{f(x + 15)} {f(y + 9)}V{f(y + 19)}L{f(x + 3)} {f(y + 23)}Z"/>'
                f'<path d="M{f(x + 19)} {f(y + 9)}H{f(x + 25)}M{f(x + 19)} {f(y + 14)}H{f(x + 25)}M{f(x + 19)} {f(y + 19)}H{f(x + 25)}"/></g>')
    if kind == 'planner':
        return (f'<g {s}><circle cx="{f(x + 5)}" cy="{f(cy)}" r="2.5"/><circle cx="{f(x + 22)}" cy="{f(y + 7)}" r="2.5"/>'
                f'<circle cx="{f(x + 22)}" cy="{f(y + 21)}" r="2.5"/>'
                f'<path d="M{f(x + 7.5)} {f(cy)}H{f(x + 13)}V{f(y + 7)}H{f(x + 19.5)}M{f(x + 13)} {f(cy)}V{f(y + 21)}H{f(x + 19.5)}"/></g>')
    if kind == 'wave':
        return f'<g {s}><path d="M{f(x + 2)} {f(cy)}Q{f(x + 6)} {f(y + 4)} {f(x + 10)} {f(cy)}T{f(x + 18)} {f(cy)}T{f(x + 26)} {f(cy)}"/></g>'
    if kind == 'bolt':
        return f'<g {s}><path d="M{f(x + 16)} {f(y + 2)}L{f(x + 6)} {f(y + 16)}H{f(x + 14)}L{f(x + 12)} {f(y + 26)}L{f(x + 22)} {f(y + 12)}H{f(x + 14)}Z"/></g>'
    if kind == 'target':
        return (f'<g {s}><path d="M{f(x + 2)} {f(y + 8)}V{f(y + 2)}H{f(x + 8)}M{f(x + 20)} {f(y + 2)}H{f(x + 26)}V{f(y + 8)}'
                f'M{f(x + 26)} {f(y + 20)}V{f(y + 26)}H{f(x + 20)}M{f(x + 8)} {f(y + 26)}H{f(x + 2)}V{f(y + 20)}"/>'
                f'<rect x="{f(cx - 5)}" y="{f(cy - 5)}" width="10" height="10" rx="1.5" fill="{ink}" stroke="none"/></g>')
    raise ValueError(kind)


def die(cx, cy, size, accent=True):
    """A processor die: an ink plate with a 3 x 3 grid of cores. Information, not material."""
    g, r = size / 4, size * .05
    dots = ''.join(f'<circle cx="{f(cx + (i - 1) * g)}" cy="{f(cy + (j - 1) * g)}" r="{f(r)}" '
                   f'fill="{ACCENT if accent and i == j == 1 else "#F6F7F8"}"/>' for i in range(3) for j in range(3))
    return f'<rect x="{f(cx - size / 2)}" y="{f(cy - size / 2)}" width="{f(size)}" height="{f(size)}" rx="{f(size * .17)}" fill="{INK}"/>{dots}'


def lens(cx, cy, rad):
    """Camera optics: dark glass in a ring with one glint. Information, not material."""
    return (f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(rad)}" fill="#1B1F24"/>'
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(rad * .62)}" fill="#2C333C" stroke="#4A535E" stroke-width="1"/>'
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(rad * .28)}" fill="#11141A"/>'
            f'<circle cx="{f(cx - rad * .3)}" cy="{f(cy - rad * .32)}" r="{f(rad * .13)}" fill="#FFFFFF" fill-opacity=".85"/>')


# Illustrative content, not a real system. Geometry is shared by every family.
ARCH_GROUPS = (('device', 'Device', 24, 24, 424, 572), ('edge', 'Edge node', 500, 24, 512, 572), ('cloud', 'Cloud', 1064, 24, 372, 572))
ARCH_NODES = (  # id, kind, label lines, object box x, y, w, h, focal, model artifact
    ('camera', 'camera', ('Camera',), 72, 128, 108, 72, False, False),
    ('imu', 'imu', ('IMU',), 90, 290, 72, 72, False, False),
    ('sync', 'sync', ('Sync',), 304, 205, 72, 72, False, False),
    ('actuator', 'actuator', ('Actuator',), 190, 442, 72, 72, False, False),
    ('encoder', 'encoder', ('Encoder',), 552, 205, 72, 72, False, False),
    ('model', 'slabs', ('Model', '8 ms per frame'), 744, 195, 160, 124, True, True),
    ('planner', 'planner', ('Planner',), 788, 442, 72, 72, False, False),
    ('registry', 'cards', ('Model registry',), 1132, 182, 128, 94, False, True),
    ('telemetry', 'discs', ('Telemetry store',), 1144, 430, 104, 86, False, False),
)
ARCH_EDGES = (  # id, path, label, label x, label y, anchor, dashed
    ('camera-sync', 'M180 164H240V229H304', '', 0, 0, '', False),
    ('imu-sync', 'M162 326H240V253H304', '', 0, 0, '', False),
    ('sync-encoder', 'M376 241H552', '30 Hz', 464, 229, 'middle', False),
    ('encoder-model', 'M624 241H744', 'features', 684, 229, 'middle', False),
    ('model-planner', 'M824 319V442', 'detections', 838, 390, 'start', False),
    ('planner-actuator', 'M788 478H262', 'commands', 525, 466, 'middle', False),
    ('planner-telemetry', 'M860 478H1144', 'logs', 1002, 466, 'middle', False),
    ('registry-model', 'M1132 241H904', 'weights', 1018, 229, 'middle', True),
)


def _object(doc, kind, material, x, y, w, h, scene):
    """Draw one semantic object in a material; return the ink that sits on it."""
    if kind == 'camera':
        surface(doc, material, Shape(x, y, w, h, r=h * .3), backdrop=scene)
        surface(doc, material, Shape(x + w / 2 - 25, y + h / 2 - 25, 50, 50, r=25), backdrop=scene, shadow=False)
        return lens(x + w / 2, y + h / 2, 19)
    if kind == 'slabs':  # the module: two floating plates, the die on the upper face
        slabs(doc, material, x + w / 2, y + w * .26, w, backdrop=scene)
        return on_slab(x + w / 2, y + w * .26, die(0, 0, w * .28))
    if kind == 'cards':  # three fanned packages
        stack(doc, material, Shape(x, y + 24, w - 32, h - 24, r=12), 3, 16, -12, backdrop=scene)
        return ''
    if kind == 'discs':  # storage platters
        stack(doc, material, Shape(x, y, w, 26, r=13), 3, 0, 30, backdrop=scene)
        return ''.join(f'<circle cx="{f(x + 18)}" cy="{f(y + 13 + i * 30)}" r="3" fill="{INK}"/>' for i in range(3))
    surface(doc, material, Shape(x, y, w, h, r=h * .28), backdrop=scene)
    return _icon(kind, x + w / 2, y + h / 2)


def architecture(family, contrast='sharp', background='haze', intensity=1.0, tint_strength=TINT_STRENGTH):
    dominant, complement = ASSIGN['architecture'][family]
    doc = Doc(1460, 620, 'Streaming inference path',
              'Camera and IMU feed Sync on the device. Sync sends 30 Hz input to the Encoder on the edge node; features go to the '
              'Model, detections to the Planner, commands back to the Actuator and logs to the Telemetry store. '
              'The Model registry sends weights to the Model on the dashed path. Illustrative system.',
              contrast=contrast, background=background, intensity=intensity, tint_strength=tint_strength)
    arrow_marker(doc)
    # Parents: quiet secondary-surface plates with a hairline; they recede behind every object.
    pw = f(doc.mode['parent_w'])
    parents = ''.join(f'<path d="{Shape(x, y, w, h).d(24)}" fill="{doc.tone["plate"]}" fill-opacity=".6" stroke="{doc.tone["hair"]}" stroke-width="{pw}"/>'
                      for _, _, x, y, w, h in ARCH_GROUPS)
    scene = backdrop(doc, under=parents)
    inks = {}
    for ident, kind, _, x, y, w, h, focal, _ in ARCH_NODES:
        doc.add(f'<g id="surface-{ident}">')
        inks[ident] = _object(doc, kind, complement if focal else dominant, x, y, w, h, scene)
        doc.add('</g>')
    doc.add(f'<g fill="none" stroke="{doc.ink}" stroke-width="{f(doc.mode["conn_w"])}" marker-end="url(#arrow)">')
    for ident, d, *_, dashed in ARCH_EDGES:
        doc.add(f'<path id="edge-{ident}" d="{d}"' + (' stroke-dasharray="7 5"' if dashed else '') + '/>')
    doc.add('</g>', f"<g font-family='{FONT}'>")
    for _, label, x, y, *_ in ARCH_GROUPS:
        doc.add(text(x + 24, y + 44, label, 22, weight=700, fill=doc.ink))
    for ident, kind, lines, x, y, w, h, focal, artifact in ARCH_NODES:
        if focal:  # label above the module: the arrow below leaves from its centre
            label = (text(x + w / 2, y - 40, lines[0], 22, weight=600, anchor='middle', fill=doc.ink)
                     + text(x + w / 2, y - 14, lines[1], 18, fill=doc.muted, anchor='middle'))
        else:
            label = text(x + w / 2, y + h + 30, lines[0], 22, weight=500, anchor='middle', fill=doc.ink)
        bx, by = (x + w * .8, y + w * .26) if focal else (x + w - 44, y + 42)
        badge = f'<circle cx="{f(bx)}" cy="{f(by)}" r="6" fill="{ACCENT}" stroke="{ACCENT_INK}" stroke-width="1.5"/>' if artifact else ''
        doc.add(f'<g id="node-{ident}" data-box="{x} {y} {w} {h}"><g>{inks[ident]}{badge}</g>{label}</g>')
    for _, _, label, lx, ly, anchor, _ in ARCH_EDGES:
        if label:
            doc.add(text(lx, ly, label, 18, anchor=anchor, fill=doc.ink))
    doc.add(f'<circle cx="{1088 + 10}" cy="112" r="6" fill="{ACCENT}" stroke="{ACCENT_INK}" stroke-width="1.5"/>',
            text(1114, 118, 'model artifact', 18, fill=doc.ink), '</g>')
    return doc.svg()


SLIDE_KPIS = (('clock', '8 ms', 'per frame'), ('wave', '30 Hz', 'input rate'), ('bolt', '4 W', 'power budget'))
SLIDE_BARS = (('Cloud round trip', 42), ('Edge CPU', 21), ('Edge NPU', 8))  # milliseconds per frame


def slide(family, contrast='balanced', background='haze', intensity=1.0, tint_strength=TINT_STRENGTH):
    dominant, complement = ASSIGN['slide'][family]
    doc = Doc(1600, 900, 'Edge inference in 8 ms',
              'An inference module beside three figures: 8 ms per frame, 30 Hz input rate, 4 W power budget. A bar chart of '
              'latency per frame in milliseconds: cloud round trip 42, edge CPU 21, edge NPU 8. Illustrative numbers.',
              contrast=contrast, background=background, intensity=intensity, tint_strength=tint_strength)
    # Connectors plug into the lower plate and end at its outline (the x per row). They stay out of the
    # scene glass samples, so no refracted copy of a connector can be mistaken for a second one.
    scene = backdrop(doc)
    doc.add('<g id="traces">' + ''.join(
        f'<path d="M{72 if left else 592} {y}H{x if left else 664 - x}" stroke="#66737F" stroke-width="4"/>'
        f'<circle cx="{72 if left else 592}" cy="{y}" r="9" fill="#66737F"/>'
        for left in (True, False) for y, x in ((516, 156), (548, 134), (580, 148))) + '</g>')
    slabs(doc, dominant, 332, 450, 440, backdrop=scene)
    doc.add(f'<g id="die">{on_slab(332, 450, die(0, 0, 124))}</g>')
    for i, (icon, *_) in enumerate(SLIDE_KPIS):
        surface(doc, complement, Shape(676 + i * 296, 232, 72, 72, r=20), backdrop=scene)
    fw = f(doc.mode['flat_w'])
    doc.add(f'<g id="chart"><rect x="664" y="372" width="864" height="456" rx="28" fill="{SURFACE}" stroke="{HAIR}" stroke-width="{fw}"/>')
    for i, (_, ms) in enumerate(SLIDE_BARS):  # flat bars; only the pale accent needs an outline to reach 3:1 on white
        last = i == len(SLIDE_BARS) - 1
        doc.add(f'<rect x="950" y="{480 + i * 112}" width="{f(ms * 11)}" height="52" '
                + (f'fill="{ACCENT}" stroke="{ACCENT_INK}" stroke-width="1.5"/>' if last else 'fill="#8A929B"/>'))
    doc.add(f'<path d="M950 462V774" stroke="{INK}" stroke-width="{f(doc.mode["conn_w"])}"/></g>')
    doc.add('<g id="kpi-icons">' + ''.join(_icon(icon, 712 + i * 296, 268) for i, (icon, *_) in enumerate(SLIDE_KPIS)) + '</g>')
    doc.add(f"<g font-family='{FONT}'>",
            text(72, 132, 'Edge inference in 8 ms', 56, weight=700, fill=doc.ink),
            text(72, 180, 'One module replaces the cloud round trip. Illustrative numbers.', 26, fill=doc.muted),
            text(332, 752, 'Inference module', 26, anchor='middle', fill=doc.ink),
            text(692, 428, 'Latency per frame, ms', 26, weight=600))
    for i, (_, value, label) in enumerate(SLIDE_KPIS):
        doc.add(text(764 + i * 296, 266, value, 56, weight=700, fill=doc.ink), text(764 + i * 296, 304, label, 26, fill=doc.muted))
    for i, (label, ms) in enumerate(SLIDE_BARS):
        doc.add(text(692, 515 + i * 112, label, 26), text(950 + ms * 11 + 14, 515 + i * 112, ms, 26, weight=600))
    doc.add('</g>')
    return doc.svg()


BOARD = (  # id, label, value; illustrative
    ('sensor', 'Camera', '30 Hz input'), ('inference', 'Edge NPU', '8 ms per frame'), ('output', 'Detections', '12 per frame'))


def board(background='haze', dark=False, contrast='balanced', intensity=1.0, tint_strength=TINT_STRENGTH):
    """Identity composition: one pipeline told with three semantic objects, one per family. A porcelain
    camera, a Soft Polished Metal module and Silver Glass cards; the data path and numbers stay flat."""
    doc = Doc(1600, 900, 'From camera to detections in 8 ms',
              'A camera sends 30 Hz input to an edge NPU module, which returns 12 detections per frame in 8 ms. Illustrative numbers.',
              contrast=contrast, background=background, intensity=intensity, dark=dark, tint_strength=tint_strength)
    arrow_marker(doc)
    scene = backdrop(doc)
    doc.add('<g id="surface-sensor">')
    surface(doc, 'matte-ceramic', Shape(150, 408, 260, 176, r=48), backdrop=scene)
    surface(doc, 'matte-ceramic', Shape(222, 438, 116, 116, r=58), backdrop=scene, shadow=False)
    doc.add('</g><g id="surface-inference">')
    slabs(doc, 'soft-polished-metal', 800, 410, 380, backdrop=scene)
    doc.add('</g><g id="surface-output">')
    stack(doc, 'silver-glass', Shape(1182, 432, 220, 160, r=32), 3, 34, -30, backdrop=scene)
    doc.add('</g>')
    doc.add(f'<g id="objects-ink">{lens(280, 496, 44)}{on_slab(800, 410, die(0, 0, 106))}'
            f'<g transform="translate(1292 512) scale(2.2) translate(-14 -14)">{_icon("target", 14, 14)}</g></g>')
    doc.add(f'<g fill="none" stroke="{doc.ink}" stroke-width="{f(doc.mode["conn_w"])}" marker-end="url(#arrow)">'
            '<path id="edge-sensor-inference" d="M436 496H606"/><path id="edge-inference-output" d="M994 496H1160"/></g>')
    doc.add(f"<g font-family='{FONT}'>",
            text(96, 140, 'From camera to detections in 8 ms', 56, weight=700, fill=doc.ink),
            text(96, 190, 'One edge module replaces the cloud round trip. Illustrative numbers.', 26, fill=doc.muted))
    for (ident, label, value), cx in zip(BOARD, (280, 800, 1310)):
        doc.add(text(cx, 712, label, 26, weight=700, anchor='middle', fill=doc.ink),
                text(cx, 750, value, 26, anchor='middle', fill=doc.muted))
    doc.add('</g>')
    return doc.svg()


def render_all(contrast=None, background=None, intensity=1.0, tint_strength=TINT_STRENGTH):
    """Every regression render as {file stem: svg}."""
    bg = background or 'haze'
    out = {'atlas': atlas(contrast or 'balanced', bg, intensity, tint_strength)}
    for family in FAMILIES:
        out[f'architecture-{family}'] = architecture(family, contrast or 'sharp', bg, intensity, tint_strength)
        out[f'slide-{family}'] = slide(family, contrast or 'balanced', bg, intensity, tint_strength)
    for mode in BACKGROUNDS:
        out[f'board-{mode}'] = board(mode, False, contrast or 'balanced', intensity, tint_strength)
    out['board-haze-dark'] = board('haze', True, contrast or 'balanced', intensity, tint_strength)
    return out


if __name__ == '__main__':
    import argparse
    import pathlib
    import subprocess
    parser = argparse.ArgumentParser(description='Write the Matter Design atlas and regression scenes.')
    parser.add_argument('--output-dir', type=pathlib.Path, required=True)
    parser.add_argument('--png', action='store_true', help='also rasterize with rsvg-convert')
    parser.add_argument('--contrast', choices=MODES, help='override information contrast without changing the finish')
    parser.add_argument('--background', choices=BACKGROUNDS, help='override the background mode of the atlas and scenes')
    parser.add_argument('--intensity', type=float, default=1.0, help='atmosphere strength, 0 to 1')
    parser.add_argument('--tint-strength', type=float, default=TINT_STRENGTH,
                        help='signature material tint, 0 (monochrome) to 1; default %(default)s')
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for stem, svg in render_all(args.contrast, args.background, args.intensity, args.tint_strength).items():
        path = args.output_dir / f'{stem}.svg'
        path.write_text(svg, encoding='utf-8')
        if args.png:
            subprocess.run(['rsvg-convert', path, '-o', path.with_suffix('.png')], check=True)
