#!/usr/bin/env python3
"""Matter Design surfaces and semantic objects as plain SVG (standard library only).

Each material is a short stack of ordinary paths, gradients and blurs, so the output
stays editable and renders the same in browsers, librsvg and vector editors.
The atmosphere is a few broad radial gradients: no noise, no image.
Text, icons, marks and connectors are drawn by the caller, outside every surface.
"""
import math
import re
from xml.sax.saxutils import escape

# Neutral tokens (light). Atmosphere: highlight, base, haze, depth. See references/palettes.md.
ATMO_HI, ATMO_BASE, ATMO_HAZE, ATMO_DEPTH = '#FAFBFB', '#F1F2F3', '#E6E8E9', '#DADCDE'
SURFACE, SURFACE_2, HAIR, EDGE, MUTED, INK = '#FFFFFF', '#F3F4F6', '#C3C8CF', '#707780', '#454A52', '#17191C'
# Canvas themes. Material faces stay light in both, so ink on a surface is always INK;
# only text, connectors and plates that sit directly on the canvas follow the theme.
LIGHT = {'hi': ATMO_HI, 'base': ATMO_BASE, 'haze': ATMO_HAZE, 'depth': ATMO_DEPTH, 'studio': ATMO_HI, 'ink': INK, 'muted': MUTED,
         'plate': SURFACE_2, 'hair': HAIR}
DARK = {'hi': '#333537', 'base': '#1F2021', 'haze': '#1A1B1C', 'depth': '#121314', 'studio': '#1F2021', 'ink': '#F3F4F6', 'muted': '#B9BFC7',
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
FAMILY = {m: fam for fam, mats in FAMILIES.items() for m in mats} | {'mirror-chrome': 'polished'}
RELIEFS = ('planar', 'shallow')  # Spatial is plate() and layers(), used only when depth is the information
# Default corner radius as a fraction of the shorter side.
RADIUS = {'flat': .14, 'soft-clay': .34, 'matte-ceramic': .20, 'satin-metal': .14, 'soft-polished-metal': .22, 'mirror-chrome': .24,
          'liquid-chrome': .30, 'glossy-enamel': .24, 'silver-glass': .18, 'frosted-glass': .22, 'liquid-glass': .26}

# Identity palettes: white porcelain, champagne silver, ice-blue glass. Recipes are written in these
# colours and their neighbours; where the colour sits differs per material. See references/palettes.md.
PALETTE = {
    'matte': {'highlight': '#FFFFFF', 'body': '#F7F7F5', 'shading': '#E0E2E3', 'occlusion': '#A9AEB3'},
    'polished': {'highlight': '#FFFCF4', 'warm': '#EDE3CF', 'neutral': '#C4C6C8', 'shadow': '#A8AAAE'},
    'glassy': {'highlight': '#F9FCFF', 'transmitted': '#E5EFF7', 'edge': '#B6CEDF', 'deep': '#8EA9BD', 'rim': '#5F7C91'},
}
TINT_STRENGTH = 1.0  # 1 is the identity as authored; 0 is the monochrome fallback (publication, print, brand palettes)


def toned(color, strength):
    """`#RRGGBB` moved toward the grey of the same luminance: strength 1 keeps it, 0 is monochrome."""
    rgb = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    grey = .2126 * rgb[0] + .7152 * rgb[1] + .0722 * rgb[2]
    return '#' + ''.join(f'{round(grey + strength * (c - grey)):02X}' for c in rgb)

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
        self.tint_strength = max(0.0, min(1.0, tint_strength))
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

    @staticmethod
    def _stops(stops):
        out = ''
        for stop in stops:
            o, c, *a = stop.split()
            out += f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a[0]}"' if a else '') + '/>'
        return out

    def grad(self, stops, x2=0, y2=1, x1=0, y1=0):
        """Stops: 'offset color [opacity]' strings; gradient spans the shape's bounding box."""
        stops = [' '.join([o, self.paint(c), *a]) for o, c, *a in map(str.split, stops)]
        return self._def(('grad', tuple(stops), x1, y1, x2, y2), lambda i: (
            f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{self._stops(stops)}</linearGradient>'))

    def glow(self, stops, cx=.5, cy=.5, r=.7):
        """A broad pool of light or shade inside a shape: a radial gradient over its bounding box."""
        stops = [' '.join([o, self.paint(c), *a]) for o, c, *a in map(str.split, stops)]
        return self._def(('glow', tuple(stops), cx, cy, r), lambda i: (
            f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">{self._stops(stops)}</radialGradient>'))

    def paint(self, markup):
        """Apply the tint strength to every colour of a material; at 1 the recipe is kept as authored."""
        if self.tint_strength == 1:
            return markup
        return re.sub('#[0-9A-F]{6}', lambda m: toned(m[0], self.tint_strength), markup)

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


def surface(doc, material, shape, *, backdrop=None, tint=None, shadow=True, relief='shallow'):
    """Append one material surface.

    `relief`: 'planar' is front-facing and flat (surface behaviour, edge and a tight contact shadow only);
    'shallow' adds curvature shading, edge thickness and a soft cast shadow.
    `backdrop` is the id of a clean scene group for Frosted and Liquid Glass. `tint` is a caller's body
    colour (Ceramic, Clay, Enamel); it is never shifted."""
    if material not in RADIUS:
        raise ValueError(f'unknown material: {material}')
    if relief not in RELIEFS:
        raise ValueError(f'unknown relief: {relief}')
    s, r = shape.s, shape.radius(material)
    d = shape.d(r)
    k, q = doc.mode['edge_k'], relief == 'shallow'
    x, y, w, h = shape.x, shape.y, shape.w, shape.h
    out = [f'<g data-material="{material}" data-relief="{relief}">']
    add = out.append
    hair = f(max(.75, min(1.5, s * .006)))  # contour width
    P = lambda u, v: f'{f(x + w * u)} {f(y + h * v)}'  # a point in the shape's box

    def cast(dy, sd, opacity, dx=0):  # soft shadow away from the light: shallow relief only
        if shadow and q:
            add(_shadow(doc, d, dy, sd, opacity * k, dx=dx))

    def contact(opacity):  # the tight shadow that grounds the object: both treatments
        if shadow:
            add(_shadow(doc, d, max(.6, s * .012), max(.6, s * .012), opacity * k))

    def body(fill, extra=''):
        add(f'<path data-silhouette="1" d="{d}" fill="{fill}"{extra}/>')

    def contour(color, opacity):
        add(f'<path d="{d}" fill="none" stroke="{color}" stroke-opacity="{f(opacity)}" stroke-width="{hair}"/>')

    def lune(sh, dx, dy, inset=0):
        """With fill-rule evenodd and a clip to the shape: the sliver a copy moved by (dx, dy) leaves
        uncovered. It hugs the contour on the side opposite the move and tapers with the curvature."""
        return sh.d(r, inset) + sh.moved(dx, dy).d(r, inset)

    fine = lambda v: f(max(.8, min(1.6, s * v)))  # an edge line that keeps its weight relative to the object

    if material == 'flat':
        body(tint and '@tint@' or SURFACE, f' stroke="{doc.mode["flat_stroke"]}" stroke-width="{f(doc.mode["flat_w"])}"')

    # ---- Matte: porcelain white. Light scatters; form reads from diffuse shade and a grounded shadow. ----
    elif material == 'matte-ceramic':
        # Dense fired porcelain: a white face under one broad pool of light, a narrow band of shade where
        # the far edge turns away, and a fine lit chamfer on the near edge turn only. No sheen, no grain.
        clip = doc.clip(d)
        cast(s * .06, s * .06, .14, dx=s * .02)
        contact(.22)
        body('@tint@' if tint else f"url(#{doc.grad(['0 #FDFDFC', '.5 #F9F9F8', '1 #F0F0EE'], x2=.6, y2=1)})")
        pool = doc.glow([f'0 #FFFFFF {.25 if tint else .95}', '1 #FFFFFF 0'], .3, .22, .62)
        add(f'<path d="{d}" fill="url(#{pool})"/>')
        if q:
            add(_inner(doc, d, clip, '#A9AEB3', s * .055, s * .026, .42, dx=-s * .015, dy=-s * .021))
        chamfer = doc.grad(['0 #FFFFFF 1', '.3 #FFFFFF .7', '.44 #FFFFFF 0', '.62 #A9AEB3 0', '1 #A9AEB3 .5'], x2=1, y2=1)
        add(f'<path d="{shape.d(r, .9)}" fill="none" stroke="url(#{chamfer})" stroke-width="{fine(.007)}"/>')
        contour('#8C9298', .7 * k)

    elif material == 'soft-clay':
        # Unglazed white clay: the same neutral white with a slower rolloff. Light and shade ease over a
        # wide band and no edge is crisp. It sits on its own soft shadow; it does not glow.
        clip = doc.clip(d)
        cast(s * .07, s * .07, .15, dx=s * .025)
        contact(.12)
        body('@tint@' if tint else f"url(#{doc.grad(['0 #FAFAF9', '.5 #F4F4F3', '1 #E9EAEA'], x2=1, y2=1)})")
        if q:  # the pillowed form: planar clay is body and contour only
            add(_inner(doc, d, clip, '#FFFFFF', s * .11, s * .05, .8, dx=s * .022, dy=s * .03))
            add(_inner(doc, d, clip, '#A9AEB3', s * .12, s * .055, .44, dx=-s * .022, dy=-s * .03))
        contour('#989CA0', .5 * k)

    elif material == 'satin-metal':
        # The matte metal, from the same white palette: bead-blasted and anodised. Its light is
        # directional: one broad band, tighter than ceramic's falloff, brighter toward the light and
        # fading along the grain. Brushing stays below the level of a visible pattern. No warmth.
        clip = doc.clip(d)
        cast(s * .045, s * .045, .18, dx=s * .01)
        contact(.24)
        body(f"url(#{doc.grad(['0 #ECEDED', '.14 #FBFBFA', '.3 #F0F1F1', '.6 #E6E7E8', '.86 #DBDDDF', '1 #E5E6E7'])})")
        along = doc.grad(['0 #FFFFFF .3', '.5 #FFFFFF 0', '1 #A9AEB3 .2'], x2=1, y2=0)
        add(f'<path d="{d}" fill="url(#{along})"/>')
        if s >= 48:
            add(f'<g clip-path="url(#{clip})"><rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" '
                f'fill="#FFFFFF" opacity=".1" filter="url(#{doc.brush()})"/></g>')
        edge = doc.grad(['0 #FFFFFF 1', '.28 #FFFFFF .3', '.5 #FFFFFF 0', '.72 #7B8187 .15', '1 #7B8187 .6'], x2=.5, y2=1)
        add(f'<path d="{shape.d(r, .6)}" fill="none" stroke="url(#{edge})" stroke-width="{fine(.006)}"/>')
        contour('#7F858B', .7)

    # ---- Polished: champagne silver. One painted studio: a warm lit field, a crisp edge, neutral shade. ----
    elif material == 'soft-polished-metal':
        # The standard polished metal: one continuous studio reflection that follows the form. The upper
        # face reflects a large light, silver-white with champagne gathering toward the horizon. The
        # horizon runs level across the flat of the face and turns down where the face turns away at the
        # sides; it is soft, not a cut. Below it neutral silver shade lifts to a pale floor bounce that
        # hugs the lower contour. Crisp accents are few: a specular line on part of the horizon and a
        # glint on the lit corner turn. Nothing on the face is darker than the shadow tone.
        clip = doc.clip(d)
        cast(s * .055, s * .05, .2, dx=s * .012)
        contact(.22)
        body(f"url(#{doc.grad(['0 #B4B6BA', '.5 #A8AAAE', '.66 #B7B9BC', '.84 #D0D1D2', '1 #E4E4E2'])})")
        dip, drop, hy = max(2, min(r * 1.4, w * .5)), max(1, min(r * .4, h * .12)), y + h * .5
        horizon = (f'M{f(x - 2)} {f(hy + drop)}C{f(x + dip * .12)} {f(hy + drop * .2)} {f(x + dip * .5)} {f(hy)} {f(x + dip)} {f(hy)}'
                   f'H{f(x + w - dip)}C{f(x + w - dip * .5)} {f(hy)} {f(x + w - dip * .12)} {f(hy + drop * .2)} {f(x + w + 2)} {f(hy + drop)}')
        sky = doc.grad(['0 #EDEDEB', '.28 #FFFFFF', '.68 #F8F2E6', '1 #EADFCA'], x1=.38, x2=.5)
        spec = doc.grad(['0 #FFFFFF 0', '.2 #FFFFFF 1', '.55 #FFFFFF .9', '.9 #FFFFFF 0'], x2=1, y2=0)
        glint = doc.grad(['0 #FFFFFF 1', '.11 #FFFFFF 1', '.18 #FFFFFF 0'], x2=1, y2=1)
        add(f'<g clip-path="url(#{clip})">'
            f'<path d="{lune(shape, 0, -s * .12)}" fill-rule="evenodd" fill="#ECECEA" opacity=".9" filter="url(#{doc.blur(s * .022)})"/>'
            f'<path d="{horizon}H{f(x + w * 1.1)}V{f(y - h * .1)}H{f(x - w * .1)}V{f(hy + drop)}Z" fill="url(#{sky})" '
            f'filter="url(#{doc.blur(s * .028)})"/>'
            f'<path d="{horizon}" fill="none" stroke="url(#{spec})" stroke-width="{f(max(.9, s * .012))}"/>'
            f'<path d="{shape.d(r, s * .055)}" fill="none" stroke="url(#{glint})" stroke-width="{f(max(1, s * .02))}" '
            f'filter="url(#{doc.blur(s * .004)})"/></g>')
        if q:
            add(_inner(doc, d, clip, '#7E8287', s * .035, s * .012, .4, dx=-s * .008, dy=-s * .012))
        edge = doc.grad(['0 #FFFFFF 1', '.3 #FFFFFF .6', '.5 #FFFFFF .05', '.82 #FFFCF4 .25', '1 #FFFCF4 .75'], x2=1, y2=1)
        add(f'<path d="{shape.d(r, .8)}" fill="none" stroke="url(#{edge})" stroke-width="{fine(.008)}"/>')
        contour('#777B80', .75)

    elif material == 'mirror-chrome':
        # Opt-in, high drama: a calm studio reflected in a still, gently convex face. One dark sweep that
        # drifts across the middle, a broad light above it, a floor bounce below.
        clip = doc.clip(d)
        cast(s * .06, s * .045, .28)
        base = doc.grad(['0 #FFFFFF', '.34 #D9D9D9', '.62 #919191', '1 #EBEBEB'], x2=.35, y2=1)
        body(f'url(#{base})')
        add(f'<g clip-path="url(#{clip})">'
            f'<path d="M{f(x - w * .1)} {f(y + h * .57)}C{f(x + w * .30)} {f(y + h * .45)} {f(x + w * .62)} {f(y + h * .68)} {f(x + w * 1.1)} {f(y + h * .50)}'
            f'V{f(y + h * .68)}C{f(x + w * .62)} {f(y + h * .90)} {f(x + w * .30)} {f(y + h * .66)} {f(x - w * .1)} {f(y + h * .80)}Z" '
            f'fill="#1A1A1A" opacity=".9" filter="url(#{doc.blur(s * .02)})"/>'
            f'<path d="M{f(x - w * .1)} {f(y + h * .22)}C{f(x + w * .30)} {f(y + h * .12)} {f(x + w * .62)} {f(y + h * .30)} {f(x + w * 1.1)} {f(y + h * .16)}" '
            f'fill="none" stroke="#FFFFFF" stroke-width="{f(s * .17)}" opacity=".95" filter="url(#{doc.blur(s * .035)})"/>'
            f'<path d="M{f(x)} {f(y + h * .97)}C{f(x + w * .35)} {f(y + h * .88)} {f(x + w * .65)} {f(y + h * 1.0)} {f(x + w)} {f(y + h * .90)}" '
            f'fill="none" stroke="#F6F6F6" stroke-width="{f(s * .09)}" opacity=".9" filter="url(#{doc.blur(s * .028)})"/>'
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
        # The expressive polished metal: an organic silhouette, and every reflection is cut from that
        # contour, so the pattern flows with the shape. The outline lifted and moved toward the light
        # gives the fold: a curved band of mid-grey shade across the lower body, with champagne above it,
        # a specular line on it and light returning below it. Light gathers on the near side and a pale
        # reflex runs inside the far edge. Contrast is capped: the fold is mid grey.
        blob = shape if shape.blob or shape.r is not None else Shape(x, y, w, h, blob=.16, seed=shape.seed)
        d = blob.d(r)
        clip = doc.clip(d)
        cast(s * .06, s * .045, .24)
        contact(.2)
        body(f"url(#{doc.grad(['0 #FBFAF7', '.4 #EFEDE8', '.78 #D3D5D7', '1 #DEDEDC'], x2=.5, y2=1)})")
        at = lambda v: blob.moved(-s * .07, -h * v).d(r)  # the outline lifted: its lower arc flows with the contour
        spec = doc.grad(['0 #FFFFFF 0', '.66 #FFFFFF 0', '.84 #FFFFFF 1', '1 #FFFFFF .9'])
        sliver = lambda dx, dy, fill, op, sd: (f'<path d="{lune(blob, s * dx, s * dy)}" fill-rule="evenodd" fill="{fill}" '
                                               f'opacity="{op}" filter="url(#{doc.blur(s * sd)})"/>')
        add(f'<g clip-path="url(#{clip})">'
            f'<path d="{d}{at(.38)}" fill-rule="evenodd" fill="#8E9195" opacity=".8" filter="url(#{doc.blur(s * .014)})"/>'
            + f'<path d="{lune(blob, 0, -h * .17)}" fill-rule="evenodd" fill="#E6E6E4" opacity="0.85" filter="url(#{doc.blur(s * .045)})"/>'
            + sliver(.1, .14, '#FFFFFF', .95, .03)
            + f'<path d="{at(.38)}{at(.52)}" fill-rule="evenodd" fill="#EDE3CF" opacity=".9" filter="url(#{doc.blur(s * .03)})"/>'
            + sliver(-.028, -.04, '#F6F1E6', .9, .009)
            + f'<path d="{at(.38)}" fill="none" stroke="url(#{spec})" stroke-width="{f(max(.9, s * .012))}"/>'
            f'<ellipse cx="{f(x + w * .30)}" cy="{f(y + h * .2)}" rx="{f(w * .075)}" ry="{f(h * .026)}" fill="#FFFFFF" '
            f'transform="rotate(-18 {P(.30, .2)})" filter="url(#{doc.blur(s * .007)})"/></g>')
        add(_inner(doc, d, clip, '#6A6E73', s * .04, s * .014, .28))
        edge = doc.grad(['0 #FFFCF4 .95', '.45 #FFFFFF .1', '1 #FFFFFF .6'], x2=1, y2=1)
        add(f'<path d="{blob.d(r, .7)}" fill="none" stroke="url(#{edge})" stroke-width="{fine(.008)}"/>')
        contour('#5F6368', .65)

    elif material == 'glossy-enamel':
        # White lacquer under a clear coat. The body is calm and neutral; the coat shows one compact
        # highlight that takes its shape from the lit corner (broad along the top, a hairline down the
        # side), a thin lit top edge and a champagne bounce that hugs the lower contour.
        clip = doc.clip(d)
        cast(s * .055, s * .05, .18, dx=s * .012)
        contact(.2)
        if tint:
            body('@tint@')
            add(f"<path d=\"{d}\" fill=\"url(#{doc.grad(['0 #FFFFFF .18', '.5 #FFFFFF 0', '1 #151515 .16'])})\"/>")
        else:
            body(f"url(#{doc.grad(['0 #F6F6F5', '.55 #F3F3F2', '1 #ECECEA'])})")
        if q:
            add(_inner(doc, d, clip, '#9EA2A7', s * .06, s * .03, .26, dx=-s * .014, dy=-s * .02))
        add(f'<g clip-path="url(#{clip})"><path d="{lune(shape, 0, -s * .2)}" fill-rule="evenodd" fill="#EDE3CF" opacity=".8" '
            f'filter="url(#{doc.blur(s * .04)})"/></g>')
        add(_inner(doc, d, clip, '#FFFFFF', s * .028, s * .008, .9, dy=s * .012))
        sheen = doc.grad(['0 #FFFFFF 1', '.15 #FFFFFF .95', '.24 #FFFFFF 0'], x2=1, y2=1)
        add(f'<path d="{lune(shape, s * .014, s * .07, s * .06)}" fill-rule="evenodd" fill="url(#{sheen})" filter="url(#{doc.blur(s * .003)})"/>')
        edge = doc.grad(['0 #FFFFFF .9', '.35 #FFFFFF 0', '.78 #FFFCF4 0', '1 #FFFCF4 .7'], x2=1, y2=1)
        add(f'<path d="{shape.d(r, .8)}" fill="none" stroke="url(#{edge})" stroke-width="{fine(.007)}"/>')
        contour('#8A8D91', .65)

    # ---- Glassy: ice blue. A near-neutral centre; the colour gathers where the glass is thick. ----
    elif material == 'silver-glass':
        # The glass-design signature: a pale silvered pane. Its density gathers at the lateral edges as
        # slivers of the outline, fullest at mid height and gone at the corners, lighter on the lit side.
        # The rim is bright along the top, brightest at the lit corner, with a quieter reflex below. One
        # functional outline. A pane, not an object: no shadow.
        clip = doc.clip(d)
        face = doc.grad(['0 #FBFCFD', '.45 #F4F7F9', '.8 #E8EEF2', '1 #EFF3F6'])
        a = min(s * .1, w * .22)  # the lateral rim keeps its width on wide panes
        rw = max(1.6, min(3, s * .014))
        rim = doc.grad(['0 #FFFFFF', '.14 #F9FCFF', '.32 #7C9BB1', '.7 #7C9BB1', '.9 #E5EFF7', '1 #F9FCFF'])
        lit = doc.grad(['0 #FFFFFF 1', '.2 #FFFFFF 0', '.84 #FFFFFF 0', '1 #FFFFFF .7'], x2=1, y2=1)
        glint = doc.grad(['0 #FFFFFF .95', '.14 #FFFFFF 0', '.88 #FFFFFF 0', '1 #FFFFFF .75'])
        body(f'url(#{face})', ' stroke="#5F7C91" stroke-width="1.15"')
        add(f'<g clip-path="url(#{clip})">'
            f'<path d="{lune(shape, a, 0)}" fill-rule="evenodd" fill="#8EA9BD" opacity=".45" filter="url(#{doc.blur(a * .4)})"/>'
            f'<path d="{lune(shape, -a, 0)}" fill-rule="evenodd" fill="#8EA9BD" opacity=".7" filter="url(#{doc.blur(a * .4)})"/></g>')
        if q:
            add(_inner(doc, d, clip, '#8EA9BD', s * .07, s * .035, .2))  # the pane thickens toward its edge
        add(f'<path d="{shape.d(r, rw * .5 + .6)}" fill="none" stroke="url(#{rim})" stroke-width="{f(rw)}"/>')
        add(f'<path d="{shape.d(r, rw * .5 + .6)}" fill="none" stroke="url(#{lit})" stroke-width="{f(rw)}"/>')
        add(f'<path d="{shape.d(r, rw + 1.6)}" fill="none" stroke="url(#{glint})" stroke-width="{fine(.006)}"/>')

    elif material == 'frosted-glass':
        # A sheet that scatters: the scene behind arrives softened, still legible as a shape, under a
        # milky veil that is whitest toward the light. The lip is denser, lit toward the light and ice
        # blue where it is thick. No grain.
        clip = doc.clip(d)
        lip = max(3, s * .045)
        cast(s * .045, s * .05, .12, dx=s * .01)
        contact(.1)
        if backdrop:
            add(f'<g clip-path="url(#{clip})"><use href="#{backdrop}" xlink:href="#{backdrop}" filter="url(#{doc.blur(max(2, s * .024))})"/></g>')
        veil = doc.grad(['0 #FFFFFF .66', '.6 #FBFDFF .46', '1 #E5EFF7 .52'] if backdrop else ['0 #FDFEFF', '1 #EAF2F8'])
        body(f'url(#{veil})')
        add(f"<path d=\"{d}\" fill=\"url(#{doc.glow(['0 #FFFFFF .5', '1 #FFFFFF 0'], .32, .26, .6)})\"/>")
        band = doc.grad(['0 #FFFFFF .7', '.45 #FFFFFF .12', '1 #8EA9BD .45'], x2=1, y2=1)
        seam = doc.grad(['0 #FFFFFF .85', '.5 #FFFFFF .1', '1 #7C9BB1 .5'], x2=1, y2=1)
        add(f'<path d="{d}{shape.d(r, lip)}" fill-rule="evenodd" fill="url(#{band})"/>')
        add(f'<path d="{shape.d(r, lip)}" fill="none" stroke="url(#{seam})" stroke-width="{fine(.0045)}"/>')
        if q:
            add(_inner(doc, d, clip, '#B6CEDF', s * .09, s * .04, .6))
        edge = doc.grad(['0 #FFFFFF 1', '.18 #FFFFFF .6', '.5 #8EA9BD .75', '.82 #FFFFFF .55', '1 #FFFFFF .95'])
        add(f'<path d="{shape.d(r, .9)}" fill="none" stroke="url(#{edge})" stroke-width="{fine(.008)}"/>')
        contour('#6F8798', .6 * k)

    elif material == 'liquid-glass':
        # A clear, thick slab with a rounded lip. The flat centre transmits the scene where it is, so a
        # path keeps its position; only the lip bends it, and a line kinks there and nowhere else. The
        # lip is lit toward the light with one glint on the lit corner, ice blue away from the light,
        # and throws a soft caustic onto the far inner edge. No nested outlines.
        clip = doc.clip(d)
        cx, cy = x + w / 2, y + h / 2
        lip = max(4, s * .09)
        inn = shape.d(r, lip)
        ring, centre = doc.clip(d + inn), doc.clip(inn)
        cast(s * .06, s * .05, .14, dx=s * .01)
        contact(.12)
        if backdrop:
            bend = f'{1 / (1 + lip * .5 / (math.hypot(w, h) / 2)):.3f}'  # the lip moves a line by at most half its own width
            add(f'<g clip-path="url(#{clip})"><use href="#{backdrop}" xlink:href="#{backdrop}"/></g>'
                f'<g clip-path="url(#{ring})"><use href="#{backdrop}" xlink:href="#{backdrop}" transform="translate({f(cx)} {f(cy)}) '
                f'scale({bend}) translate({f(-cx)} {f(-cy)})" filter="url(#{doc.blur(.5)})"/></g>')
            body('#E5EFF7', ' fill-opacity=".16"')
        else:
            body(f"url(#{doc.grad(['0 #F9FCFF', '1 #E5EFF7'])})")
        lipfill = doc.grad(['0 #FFFFFF .45', '.5 #FFFFFF 0', '1 #8EA9BD .38'], x2=1, y2=1)
        add(f'<path d="{d}{inn}" fill-rule="evenodd" fill="url(#{lipfill})"/>')
        add(_inner(doc, d, ring, '#FFFFFF', lip * .9, lip * .22, .95, dx=lip * .3, dy=lip * .4))
        add(_inner(doc, d, ring, '#7C9BB1', lip * .9, lip * .28, .5, dx=-lip * .3, dy=-lip * .4))
        add(_inner(doc, inn, centre, '#FFFFFF', lip * .7, lip * .3, .75, dx=-lip * .2, dy=-lip * .28))
        seam = doc.grad(['0 #7C9BB1 .5', '.5 #7C9BB1 .1', '1 #FFFFFF .75'], x2=1, y2=1)
        add(f'<path d="{inn}" fill="none" stroke="url(#{seam})" stroke-width="{fine(.005)}"/>')
        glint = doc.grad(['0 #FFFFFF 1', '.12 #FFFFFF 1', '.2 #FFFFFF 0'], x2=1, y2=1)
        add(f'<path d="{shape.d(r, lip * .42)}" fill="none" stroke="url(#{glint})" stroke-width="{f(max(.9, lip * .2))}"/>')
        edge = doc.grad(['0 #FFFFFF 1', '.22 #FFFFFF .55', '.5 #8EA9BD .7', '.78 #FFFFFF .5', '1 #FFFFFF .95'])
        add(f'<path d="{shape.d(r, .9)}" fill="none" stroke="url(#{edge})" stroke-width="{fine(.008)}"/>')
        contour('#5F7C91', .6 * k)

    out.append('</g>')
    doc.add(doc.paint(''.join(out)).replace('@tint@', tint or ''))


# ---- Spatial: optional. Use it only when thickness or layering is itself the information. ----
# The turned edge of a plate, per material: left-to-right tones, and the contour colour if it has one.
_METAL = ['0 #202020', '.18 #969696', '.42 #F7F7F7', '.6 #626262', '.82 #ECECEC', '1 #202020']
_SOFT = ['0 #A8AAAE', '.22 #D5D6D7', '.44 #C4C6C8', '.5 #FFFCF4', '.56 #B9BBBE', '.85 #EDE3CF', '1 #A8AAAE']
WALL = {
    'flat': (['0 #F4F4F4', '1 #F4F4F4'], EDGE),
    'soft-clay': (['0 #E6E5E1', '.4 #DFDEDA', '.6 #CFCFCC', '1 #C3C4C3'], None),  # diffuse: lit left, shaded right
    'matte-ceramic': (['0 #F0F0EE', '.4 #E9E9E8', '.6 #D9DADA', '1 #CDCFD0'], None),
    'satin-metal': (['0 #9AA0A5', '.3 #E3E6E8', '.7 #C3C7CB', '1 #8E9499'], '#7F858B'),
    'soft-polished-metal': (_SOFT, '#777B80'),
    'mirror-chrome': (_METAL, '#555555'),
    'liquid-chrome': (_SOFT, '#777B80'),
    'glossy-enamel': (['0 #C9C6BE', '.35 #F3EEE2', '1 #B9B8B4'], '#8A8D91'),
    'silver-glass': (['0 #7C9BB1', '.3 #EAF2F8', '.7 #F9FCFF', '1 #7C9BB1'], '#5F7C91'),
    'frosted-glass': (['0 #8EA9BD .6', '.25 #FFFFFF .5', '.5 #FFFFFF .3', '1 #8EA9BD .65'], '#6F8798'),
    'liquid-glass': (['0 #8EA9BD .55', '.22 #FFFFFF .3', '.5 #FFFFFF .12', '.78 #FFFFFF .28', '1 #8EA9BD .6'], '#5F7C91'),
}


def plate(doc, material, shape, t, *, backdrop=None, shadow=True):
    """Spatial: a surface with visible thickness `t`: its turned edge below, the face on top."""
    r = shape.radius(material)
    low = shape.moved(0, t)
    half = shape.w / 2
    if shape.axo:  # the rounded tips stop short of the box
        half *= 1 - .2929 * max(.05, min(.9, r * 2.83 / shape.w))
    cx, cy = shape.x + shape.w / 2, shape.y + shape.h / 2
    sweep = shape.d(r) + low.d(r) + f'M{f(cx - half)} {f(cy)}H{f(cx + half)}v{f(t)}H{f(cx - half)}Z'
    stops, line = WALL[material]
    out = f'<g data-material="{material}" data-relief="spatial">'
    if shadow:
        k = doc.mode['edge_k']
        out += _shadow(doc, low.d(r), shape.s * .10, shape.s * .09, .2 * k) + _shadow(doc, low.d(r), shape.s * .02, shape.s * .02, .18 * k)
    out += f'<path d="{sweep}" fill="url(#{doc.grad(stops, x2=1, y2=0)})"/>'
    if line:  # the lower contour only: stroking the whole sweep would draw construction lines inside a glass edge
        out += f'<path d="{low.d(r)}" fill="none" stroke="{line}" stroke-width=".9" stroke-opacity=".7"/>'
    out += '</g>'
    doc.add(doc.paint(out))
    surface(doc, material, shape, backdrop=backdrop, shadow=False)


def layers(doc, parts, *, backdrop=None):
    """Spatial: plates that are real layers, listed bottom to top as (material, shape, thickness).
    Each glass layer samples the scene plus the layers already drawn beneath it."""
    below = backdrop
    for n, (material, shape, t) in enumerate(parts):
        doc.n += 1
        ident = f'layer{doc.n}'  # plate() advances doc.n, so fix this layer's number first
        doc.add(f'<g id="{ident}">')
        plate(doc, material, shape, t, backdrop=below, shadow=n == 0)
        doc.add('</g>')
        if backdrop and n < len(parts) - 1:
            doc.defs.append(f'<g id="{ident}-under"><use href="#{below}" xlink:href="#{below}"/>'
                            f'<use href="#{ident}" xlink:href="#{ident}"/></g>')
            below = f'{ident}-under'


def text(x, y, s, size, *, weight=400, fill=INK, anchor='start'):
    s = str(s).replace('&', '&amp;').replace('<', '&lt;')
    return f'<text x="{f(x)}" y="{f(y)}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>'


FONT = 'Inter, "Noto Sans", "Helvetica Neue", Arial, sans-serif'
ACCENT, ACCENT_INK = '#80C5FF', '#1C4B70'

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
    """Camera optics: a dark barrel with a lit rim, a front element whose coating catches the light
    along its curve, and one glint. Information, not material."""
    def arc(rr, a0, a1):
        return (f'M{f(cx + rr * math.cos(a0))} {f(cy + rr * math.sin(a0))}'
                f'A{f(rr)} {f(rr)} 0 0 1 {f(cx + rr * math.cos(a1))} {f(cy + rr * math.sin(a1))}')
    return (f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(rad)}" fill="#1B1F24"/>'
            f'<path d="{arc(rad * .9, 3.3, 5.0)}" fill="none" stroke="#FFFFFF" stroke-opacity=".3" stroke-width="{f(max(.8, rad * .05))}" stroke-linecap="round"/>'
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(rad * .62)}" fill="#2C333C" stroke="#4A535E" stroke-width="{f(max(.8, rad * .045))}"/>'
            f'<path d="{arc(rad * .44, 3.45, 4.65)}" fill="none" stroke="#9AA7B4" stroke-opacity=".6" stroke-width="{f(rad * .09)}" stroke-linecap="round"/>'
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(rad * .28)}" fill="#11141A"/>'
            f'<circle cx="{f(cx - rad * .3)}" cy="{f(cy - rad * .32)}" r="{f(rad * .12)}" fill="#FFFFFF" fill-opacity=".9"/>'
            f'<circle cx="{f(cx + rad * .27)}" cy="{f(cy + rad * .29)}" r="{f(rad * .05)}" fill="#FFFFFF" fill-opacity=".3"/>')

# ---- Semantic objects: geometry follows meaning; the material is a parameter. ----
OBJECTS = ('tile', 'disc', 'capsule', 'plate', 'processor', 'camera', 'sensor', 'lens', 'aperture', 'display', 'store',
           'tokens', 'matrix', 'network')
MATRIX = (3, 1, 2, 0, 1, 3, 0, 2, 2, 0, 3, 1, 0, 2, 1, 3)  # illustrative cell levels
PIP = {'matte': ('#E0E2E3', '#F7F7F5', '#A9AEB3'), 'polished': ('#FFFCF4', '#EDE3CF', '#A8AAAE'), 'glassy': ('#F9FCFF', '#B6CEDF', '#5F7C91')}


def pip(doc, family, cx, cy, size):
    """A small indicator in a family's identity colour: a supporting cue with no meaning. It is not a
    state and not an accent, and it greys with the material at tint strength 0."""
    top, low, line = PIP[family]
    doc.add(doc.paint(f'<g data-pip="{family}"><rect x="{f(cx - size * 1.1)}" y="{f(cy - size / 2)}" width="{f(size * 2.2)}" height="{f(size)}" '
                      f'rx="{f(size / 2)}" fill="url(#{doc.grad([f"0 {top}", f"1 {low}"])})" stroke="{line}" stroke-width=".8"/></g>'))


def obj(doc, kind, material, x, y, w, h, *, scene=None, relief='shallow', inner=None, icon=None):
    """Draw one semantic object in the box and return the ink that sits on it. The caller adds that ink
    after every surface, so information stays above every material effect.

    `inner` is the second material of a two-part object: a camera's lens bezel, the glass of a lens."""
    if kind not in OBJECTS:
        raise ValueError(f'unknown object: {kind}')
    s, cx, cy = min(w, h), x + w / 2, y + h / 2
    ink = f'stroke="{INK}" stroke-linecap="round" stroke-linejoin="round" fill="none"'

    def S(mat, shape, **kw):
        surface(doc, mat, shape, backdrop=scene, relief=relief, **kw)

    if kind in ('tile', 'disc', 'capsule', 'plate'):
        S(material, Shape(x, y, w, h, r={'tile': s * .28, 'disc': s / 2, 'capsule': h / 2, 'plate': s * .3}[kind]))
        return _icon(icon, cx, cy) if icon else ''
    if kind == 'processor':  # a square package with pins on four sides and its die
        p = s * .1
        # Terminals run under the package, so each one ends in a clean joint and takes its contact shadow.
        ticks = ''.join(f'M{f(x + w * u)} {f(y)}v{f(p + 1.5)}M{f(x + w * u)} {f(y + h)}v{f(-p - 1.5)}'
                        f'M{f(x)} {f(y + h * u)}h{f(p + 1.5)}M{f(x + w)} {f(y + h * u)}h{f(-p - 1.5)}' for u in (.3, .5, .7))
        doc.add(f'<path d="{ticks}" stroke="#66737F" stroke-width="{f(max(1.6, s * .028))}" stroke-linecap="round" fill="none"/>')
        S(material, Shape(x + p, y + p, w - 2 * p, h - 2 * p, r=s * .1))
        return die(cx, cy, s * .34)
    if kind == 'camera':  # a body, a lens bezel, dark optics
        S(material, Shape(x, y, w, h, r=h * .28))
        rb = h * .36
        bezel = Shape(cx - rb, cy - rb, 2 * rb, 2 * rb, r=rb)
        # Contact shade where the bezel meets the body: darkest at the joint, gone within a few pixels.
        doc.add(_shadow(doc, bezel.d(rb), max(.5, rb * .05), max(.6, rb * .06), .24 * doc.mode['edge_k'], dx=rb * .02))
        S(inner or material, bezel, shadow=False)
        pip(doc, FAMILY.get(material, 'matte'), x + w - h * .26, y + h * .2, max(3, h * .07))
        return lens(cx, cy, rb * .76)
    if kind == 'sensor':  # a disc with a sensing aperture
        S(material, Shape(cx - s / 2, cy - s / 2, s, s, r=s / 2))
        return (f'<g {ink} stroke-width="{f(max(1.5, s * .026))}"><circle cx="{f(cx)}" cy="{f(cy)}" r="{f(s * .27)}"/>'
                f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(s * .09)}" fill="{INK}" stroke="none"/></g>')
    if kind == 'lens':  # an optical element: glass in a ring
        S(material, Shape(cx - s / 2, cy - s / 2, s, s, r=s / 2))
        g = s * .13
        S(inner or 'liquid-glass', Shape(cx - s / 2 + g, cy - s / 2 + g, s - 2 * g, s - 2 * g, r=s / 2 - g), shadow=False)
        seat = doc.grad(['0 #55595E .5', '.5 #55595E .1', '1 #FFFFFF .8'], x2=1, y2=1)  # the glass sits in the ring: shaded under the lit lip
        doc.add(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(s / 2 - g)}" fill="none" stroke="url(#{seat})" stroke-width="{f(max(.8, s * .009))}"/>')
        return ''
    if kind == 'aperture':  # an iris: six blades around an opening
        S(material, Shape(cx - s / 2, cy - s / 2, s, s, r=s / 2))
        ro, ri = s * .36, s * .17
        pt = lambda rad, a: f'{f(cx + rad * math.cos(a))} {f(cy + rad * math.sin(a))}'
        blades = ''.join(f'M{pt(ri, i * math.pi / 3)}L{pt(ro, i * math.pi / 3 + .95)}' for i in range(6))
        hexa = 'M' + 'L'.join(pt(ri, i * math.pi / 3) for i in range(6)) + 'Z'
        return f'<g {ink} stroke-width="{f(max(1.5, s * .024))}"><circle cx="{f(cx)}" cy="{f(cy)}" r="{f(ro)}"/><path d="{blades}{hexa}"/></g>'
    if kind == 'display':  # a screen on a foot; the screen is a flat field for information
        bh = h * .8
        # The neck runs under the frame and the foot, so both joints are clean.
        doc.add(f'<path d="M{f(cx)} {f(y + bh - 2)}V{f(y + h * .9 + 2)}" stroke="#66737F" stroke-width="{f(max(2, s * .04))}"/>')
        S(material, Shape(x, y, w, bh, r=s * .09))
        S(material, Shape(cx - w * .17, y + h * .9, w * .34, h * .08, r=h * .04))
        m = s * .07
        recess = doc.grad(['0 #7B8187 .9', '.5 #B9BEC4 .8', '1 #FFFFFF .9'], x2=1, y2=1)  # the frame's lip shades the lit side of the screen
        return (f'<rect x="{f(x + m)}" y="{f(y + m)}" width="{f(w - 2 * m)}" height="{f(bh - 2 * m)}" rx="{f(s * .04)}" fill="{SURFACE}" '
                f'stroke="url(#{recess})" stroke-width="{f(max(.8, s * .009))}"/>')
    if kind == 'store':  # separate units, front-facing: three shelves of one store
        uh = h * .26
        marks = ''
        for i in range(3):
            uy = y + i * (h - uh) / 2
            S(material, Shape(x, uy, w, uh, r=uh * .36))
            marks += (f'<circle cx="{f(x + uh * .55)}" cy="{f(uy + uh / 2)}" r="{f(max(2, uh * .12))}" fill="{INK}"/>'
                      f'<path d="M{f(x + w - uh * 1.5)} {f(uy + uh / 2)}h{f(uh * .9)}" stroke="{INK}" stroke-width="{f(max(1.5, uh * .08))}" stroke-linecap="round"/>')
        return marks
    if kind == 'tokens':  # a sequence: four tokens in reading order
        n, gap = 4, w * .05
        tw = (w - gap * (n - 1)) / n
        th = min(h, tw * 2.4)
        for i in range(n):
            S(material, Shape(x + i * (tw + gap), cy - th / 2, tw, th, r=tw * .32))
        return ''
    if kind == 'matrix':  # a plate carrying a grid of values
        S(material, Shape(cx - s / 2, cy - s / 2, s, s, r=s * .1))
        g = s * .68 / 4
        cells = ''.join(f'<rect x="{f(cx - 2 * g + (i % 4) * g + g * .12)}" y="{f(cy - 2 * g + (i // 4) * g + g * .12)}" width="{f(g * .76)}" '
                        f'height="{f(g * .76)}" rx="{f(g * .12)}" fill="{INK}" fill-opacity="{(.12, .3, .55, .9)[v]}"/>' for i, v in enumerate(MATRIX))
        return cells
    # network: three layers of nodes joined by links
    cols, rad = ((2, 3, 2), s * .1)
    pts = [[(x + rad + (w - 2 * rad) * c / 2, cy + (j - (n - 1) / 2) * h * .36) for j in range(n)] for c, n in enumerate(cols)]
    links = ''.join(f'M{f(a[0])} {f(a[1])}L{f(b[0])} {f(b[1])}' for left, right in zip(pts, pts[1:]) for a in left for b in right)
    doc.add(f'<path d="{links}" stroke="#66737F" stroke-width="{f(max(1.2, s * .014))}" fill="none"/>')
    for px, py in (p for col in pts for p in col):
        S(material, Shape(px - rad, py - rad, 2 * rad, 2 * rad, r=rad))
    return ''


# ---- References. Each has its own purpose; none is a template. ----
def materials(contrast='balanced', background='haze', intensity=1.0, tint_strength=TINT_STRENGTH, dark=False):
    """Controlled test: every preset on identical geometry over the same trace, plus small specimens."""
    doc = Doc(1536, 1000, 'Matter Design materials',
              'Nine material presets in three families, plus Flat: porcelain white Matte, champagne silver Polished, '
              'ice-blue Glassy. The same short trace runs under every tile; a small specimen sits beside each label.',
              contrast=contrast, background=background, intensity=intensity, tint_strength=tint_strength, dark=dark)
    tiles = [(40 + col * 496 + 36, 168 + row * 262) for col in range(3) for row in range(3)]
    # The trace stops just past each tile, so it cannot be read as a leader to the label.
    scene = backdrop(doc, ''.join(f'M{x - 30} {y + 150}L{x + 212} {y + 75.5}' for x, y in tiles))
    for col, mats in enumerate(FAMILIES.values()):
        px = 40 + col * 496
        for row, m in enumerate(mats):
            y = 168 + row * 262
            doc.add(f'<g id="surface-{m}">')
            surface(doc, m, Shape(px + 36, y, 200, 200), backdrop=scene)
            surface(doc, m, Shape(px + 270, y + 148, 44, 44), backdrop=scene, relief='planar')
            surface(doc, m, Shape(px + 334, y + 156, 28, 28, r=14), backdrop=scene, relief='planar')
            doc.add('</g>')
    surface(doc, 'flat', Shape(1536 - 40 - 150, 40, 110, 110))
    doc.add(f"<g font-family='{FONT}'>")
    names = {'matte': 'Porcelain white', 'polished': 'Champagne silver', 'glassy': 'Ice blue'}
    for col, (family, mats) in enumerate(FAMILIES.items()):
        px = 40 + col * 496
        doc.add(text(px + 36, 88, family.upper(), 44, weight=700, fill=doc.ink), text(px + 36, 130, names[family], 28, fill=doc.muted))
        for row, m in enumerate(mats):
            for i, word in enumerate(m.replace('-', ' ').title().split()):
                doc.add(text(px + 270, 168 + row * 262 + 30 + i * 34, word, 28, fill=doc.ink))
    doc.add(text(1536 - 40 - 165, 104, 'Flat', 28, anchor='end', fill=doc.ink), '</g>')
    return doc.svg()


OBJECT_ROWS = (  # caption, relief, then (kind, label, material, inner, icon)
    ('Planar', 'planar', (('processor', 'Processor', 'soft-polished-metal', None, None), ('sensor', 'Sensor', 'matte-ceramic', None, None),
                          ('lens', 'Lens', 'soft-polished-metal', 'liquid-glass', None), ('tokens', 'Tokens', 'matte-ceramic', None, None),
                          ('matrix', 'Matrix', 'silver-glass', None, None), ('network', 'Network', 'matte-ceramic', None, None))),
    ('Shallow relief', 'shallow', (('camera', 'Camera', 'matte-ceramic', 'soft-polished-metal', None), ('display', 'Display', 'satin-metal', None, None),
                                   ('store', 'Store', 'silver-glass', None, None), ('aperture', 'Aperture', 'glossy-enamel', None, None),
                                   ('capsule', 'Control', 'glossy-enamel', None, None), ('tile', 'Icon tile', 'soft-clay', None, 'wave'))),
    ('One object, any material', 'shallow', (('camera', 'Ceramic', 'matte-ceramic', None, None), ('camera', 'Polished', 'soft-polished-metal', None, None),
                                             ('camera', 'Glass', 'silver-glass', None, None), ('processor', 'Ceramic', 'matte-ceramic', None, None),
                                             ('processor', 'Enamel', 'glossy-enamel', None, None), ('processor', 'Frosted', 'frosted-glass', None, None))),
)
OPTICAL_STACK = (('Sensor', 'satin-metal'), ('IR filter', 'frosted-glass'), ('Cover glass', 'liquid-glass'))  # bottom to top


def objects(contrast='balanced', background='haze', intensity=1.0, tint_strength=TINT_STRENGTH):
    """The object library: planar and shallow-relief semantic objects in mixed materials, and one
    Spatial figure whose layers are real."""
    doc = Doc(1600, 1000, 'Matter Design semantic objects',
              'Semantic objects drawn front-facing: processor, sensor, lens, tokens, matrix and network as planar forms; camera, '
              'display, store, aperture, control and icon tile in shallow relief; a camera and a processor in three materials each; '
              'and one spatial figure, an optical stack of cover glass, infrared filter and sensor.',
              contrast=contrast, background=background, intensity=intensity, tint_strength=tint_strength)
    scene = backdrop(doc)
    inks, labels = [], []
    for row, (caption, relief, items) in enumerate(OBJECT_ROWS):
        top = 188 + row * 278
        labels.append(text(72, top - 30, caption, 22, weight=700, fill=doc.ink))
        for col, (kind, label, material, inner, icon) in enumerate(items):
            x, w, h = 72 + col * 186, 132, 120
            if kind in ('camera', 'store', 'tokens', 'capsule'):
                box = (x, top + (22 if kind != 'capsule' else 36), w, 76 if kind != 'capsule' else 48)
            elif kind == 'display':
                box = (x, top + 6, w, 108)
            else:
                box = (x + 6, top, 120, 120)
            doc.add(f'<g id="surface-{row}-{col}">')
            inks.append(obj(doc, kind, material, *box, scene=scene, relief=relief, inner=inner, icon=icon))
            doc.add('</g>')
            if kind == 'capsule':
                inks.append(_icon('bolt', x + w / 2, top + 60))
            labels.append(text(x + w / 2, top + 156, label, 22, anchor='middle', fill=doc.ink))
    # Spatial, where depth is the information: three real layers of an optical stack.
    cx, w = 1320, 200
    doc.add('<g id="surface-stack">')
    layers(doc, [(m, Shape(cx - w / 2, 510 - i * 124, w, w * .52, r=w * .12, axo=True), w * .05)
                 for i, (_, m) in enumerate(OPTICAL_STACK)], backdrop=scene)
    doc.add('</g>')
    labels.append(text(1224, 158, 'Spatial, when layers are real', 22, weight=700, fill=doc.ink))
    for i, (label, _) in enumerate(OPTICAL_STACK):
        labels.append(text(cx + w / 2 + 18, 510 - i * 124 + w * .26 + 8, label, 22, fill=doc.ink))
    doc.add(f'<g id="objects-ink">{"".join(inks)}</g>', f"<g font-family='{FONT}'>",
            text(72, 92, 'Semantic objects', 44, weight=700, fill=doc.ink), *labels, '</g>')
    return doc.svg()


# Illustrative content, not a real system.
ARCH_GROUPS = (('device', 'Device', 24, 24, 424, 572), ('edge', 'Edge node', 500, 24, 512, 572), ('cloud', 'Cloud', 1064, 24, 372, 572))
# Hybrid by role: on-device parts are porcelain, the processor in focus is polished, cloud services are glass.
ARCH_NODES = (  # id, object, label lines, box x, y, w, h, material, inner, icon, relief, model artifact
    ('camera', 'camera', ('Camera',), 72, 128, 108, 72, 'matte-ceramic', 'soft-polished-metal', None, 'planar', False),
    ('imu', 'sensor', ('IMU',), 90, 290, 72, 72, 'matte-ceramic', None, None, 'planar', False),
    ('sync', 'disc', ('Sync',), 304, 205, 72, 72, 'matte-ceramic', None, 'sync', 'planar', False),
    ('actuator', 'tile', ('Actuator',), 190, 442, 72, 72, 'matte-ceramic', None, 'actuator', 'planar', False),
    ('encoder', 'tokens', ('Encoder',), 552, 205, 72, 72, 'matte-ceramic', None, None, 'planar', False),
    ('model', 'processor', ('Model', '8 ms per frame'), 760, 177, 128, 128, 'soft-polished-metal', None, None, 'shallow', True),
    ('planner', 'network', ('Planner',), 788, 442, 72, 72, 'matte-ceramic', None, None, 'planar', False),
    ('registry', 'matrix', ('Model registry',), 1148, 193, 96, 96, 'silver-glass', None, None, 'planar', True),
    ('telemetry', 'store', ('Telemetry store',), 1144, 430, 104, 96, 'silver-glass', None, None, 'planar', False),
)
ARCH_EDGES = (  # id, path, label, label x, label y, anchor, dashed
    ('camera-sync', 'M180 164H240V229H304', '', 0, 0, '', False),
    ('imu-sync', 'M162 326H240V253H304', '', 0, 0, '', False),
    ('sync-encoder', 'M376 241H552', '30 Hz', 464, 229, 'middle', False),
    ('encoder-model', 'M624 241H760', 'features', 692, 229, 'middle', False),
    ('model-planner', 'M824 305V442', 'detections', 838, 384, 'start', False),
    ('planner-actuator', 'M788 478H262', 'commands', 525, 466, 'middle', False),
    ('planner-telemetry', 'M860 478H1144', 'logs', 1002, 466, 'middle', False),
    ('registry-model', 'M1148 241H888', 'weights', 1018, 229, 'middle', True),
)


def architecture(contrast='sharp', background='haze', intensity=1.0, tint_strength=TINT_STRENGTH):
    """Production reference: a hybrid-material scientific architecture diagram, planar except its focus."""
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
    for ident, kind, _, x, y, w, h, material, inner, icon, relief, _ in ARCH_NODES:
        doc.add(f'<g id="surface-{ident}">')
        inks[ident] = obj(doc, kind, material, x, y, w, h, scene=scene, relief=relief, inner=inner, icon=icon)
        doc.add('</g>')
    doc.add(f'<g fill="none" stroke="{doc.ink}" stroke-width="{f(doc.mode["conn_w"])}" marker-end="url(#arrow)">')
    for ident, d, *_, dashed in ARCH_EDGES:
        doc.add(f'<path id="edge-{ident}" d="{d}"' + (' stroke-dasharray="7 5"' if dashed else '') + '/>')
    doc.add('</g>', f"<g font-family='{FONT}'>")
    for _, label, x, y, *_ in ARCH_GROUPS:
        doc.add(text(x + 24, y + 44, label, 22, weight=700, fill=doc.ink))
    for ident, kind, lines, x, y, w, h, *_, artifact in ARCH_NODES:
        if len(lines) == 2:  # label above the focal object: the arrow below leaves from its centre
            label = (text(x + w / 2, y - 38, lines[0], 22, weight=600, anchor='middle', fill=doc.ink)
                     + text(x + w / 2, y - 12, lines[1], 18, fill=doc.muted, anchor='middle'))
        else:
            label = text(x + w / 2, y + h + 30, lines[0], 22, weight=500, anchor='middle', fill=doc.ink)
        badge = (f'<circle cx="{f(x + w - 4)}" cy="{f(y + 4)}" r="6" fill="{ACCENT}" stroke="{ACCENT_INK}" stroke-width="1.5"/>'
                 if artifact else '')
        doc.add(f'<g id="node-{ident}" data-box="{x} {y} {w} {h}"><g>{inks[ident]}{badge}</g>{label}</g>')
    for _, _, label, lx, ly, anchor, _ in ARCH_EDGES:
        if label:
            doc.add(text(lx, ly, label, 18, anchor=anchor, fill=doc.ink))
    doc.add(f'<circle cx="{1088 + 10}" cy="112" r="6" fill="{ACCENT}" stroke="{ACCENT_INK}" stroke-width="1.5"/>',
            text(1114, 118, 'model artifact', 18, fill=doc.ink), '</g>')
    return doc.svg()


SLIDE_KPIS = (('30 Hz', 'input rate'), ('4 W', 'power budget'))
SLIDE_BARS = (('Cloud round trip', 42), ('Edge CPU', 21), ('Edge NPU', 8))  # milliseconds per frame


def slide(contrast='balanced', background='haze', intensity=1.0, tint_strength=TINT_STRENGTH):
    """Production reference: a polished-dominant editorial slide. One number, one polished object, one flat chart."""
    doc = Doc(1600, 900, 'Edge inference in 8 ms',
              'Edge inference takes 8 ms per frame at 30 Hz input rate within a 4 W power budget. A bar chart of latency per '
              'frame in milliseconds: cloud round trip 42, edge CPU 21, edge NPU 8. Illustrative numbers.',
              contrast=contrast, background=background, intensity=intensity, tint_strength=tint_strength)
    scene = backdrop(doc)
    doc.add('<g id="surface-hero">')
    ink = obj(doc, 'processor', 'soft-polished-metal', 1100, 96, 400, 400, scene=scene)
    doc.add('</g>', f'<g id="hero-ink">{ink}</g>')
    px = 20  # pixels per millisecond
    doc.add('<g id="chart">')
    for i, (_, ms) in enumerate(SLIDE_BARS):  # flat bars on the canvas; only the pale accent needs an outline to reach 3:1
        last = i == len(SLIDE_BARS) - 1
        doc.add(f'<rect x="400" y="{624 + i * 76}" width="{f(ms * px)}" height="40" '
                + (f'fill="{ACCENT}" stroke="{ACCENT_INK}" stroke-width="1.5"/>' if last else f'fill="{EDGE}"/>'))
    doc.add(f'<path d="M400 608V832" stroke="{doc.ink}" stroke-width="{f(doc.mode["conn_w"])}"/></g>')
    doc.add(f'<path d="M96 524H1504" stroke="{doc.tone["hair"]}" stroke-width="{f(doc.mode["parent_w"])}"/>')
    doc.add(f"<g font-family='{FONT}'>",
            text(96, 124, 'Edge inference', 26, weight=600, fill=doc.muted),
            text(88, 304, '8 ms', 200, weight=700, fill=doc.ink),
            text(96, 374, 'per frame. One module replaces the cloud round trip. Illustrative numbers.', 26, fill=doc.muted))
    for i, (value, label) in enumerate(SLIDE_KPIS):
        doc.add(text(96 + i * 300, 466, value, 56, weight=700, fill=doc.ink), text(96 + i * 300, 500, label, 26, fill=doc.muted))
    doc.add(text(96, 584, 'Latency per frame, ms', 26, weight=600, fill=doc.ink))
    for i, (label, ms) in enumerate(SLIDE_BARS):
        doc.add(text(96, 653 + i * 76, label, 26, fill=doc.ink), text(400 + ms * px + 14, 653 + i * 76, ms, 26, weight=600, fill=doc.ink))
    doc.add('</g>')
    return doc.svg()


OPTICS = (  # label, what it does to light, label x
    ('Aperture', 'stops the outer rays', 220), ('Lens', 'refracts', 362), ('Low-pass filter', 'diffuses fine detail', 775),
    ('Sensor', 'absorbs', 1122), ('Image processor', '8 ms per frame', 1324))


def optics(contrast='sharp', background='haze', intensity=1.0, tint_strength=TINT_STRENGTH):
    """Production reference: a glassy-dominant planar figure. Each glass does to the rays what its name
    says: Silver Glass stops them, Liquid Glass bends them, Frosted Glass diffuses them."""
    doc = Doc(1460, 560, 'Imaging path',
              'Five parallel rays reach an aperture, which stops the outer two. Three pass a lens, converge through a low-pass '
              'filter and meet on the sensor. The sensor sends raw frames to the image processor, which takes 8 ms per frame. Illustrative.',
              contrast=contrast, background=background, intensity=intensity, tint_strength=tint_strength)
    arrow_marker(doc)
    scene = backdrop(doc, 'M60 120H220M60 420H220' + ''.join(f'M60 {y}H362L1100 270' for y in (180, 270, 360)))
    doc.add('<g id="surface-aperture">')
    for y in (84, 380):
        surface(doc, 'silver-glass', Shape(211, y, 18, 76, r=6), backdrop=scene, relief='planar')
    doc.add('</g><g id="surface-lens">')
    surface(doc, 'liquid-glass', Shape(314, 110, 96, 320, r=48), backdrop=scene)
    doc.add('</g><g id="surface-filter">')
    surface(doc, 'frosted-glass', Shape(753, 130, 44, 280, r=10), backdrop=scene, relief='planar')
    doc.add('</g><g id="surface-sensor">')
    surface(doc, 'matte-ceramic', Shape(1100, 150, 44, 240, r=10), backdrop=scene, relief='planar')
    doc.add('</g><g id="surface-processor">')
    ink = obj(doc, 'processor', 'matte-ceramic', 1264, 210, 120, 120, scene=scene, relief='planar')
    doc.add('</g>', f'<g id="objects-ink">{ink}</g>',
            f'<g fill="none" stroke="{doc.ink}" stroke-width="{f(doc.mode["conn_w"])}" marker-end="url(#arrow)">'
            '<path id="edge-sensor-processor" d="M1144 270H1264"/></g>',
            f"<g font-family='{FONT}'>", text(60, 234, 'Incoming light', 22, weight=600, fill=doc.ink),
            text(1204, 258, 'raw frames', 18, anchor='middle', fill=doc.ink))
    for label, detail, x in OPTICS:
        doc.add(text(x, 492, label, 22, weight=600, anchor='middle', fill=doc.ink), text(x, 520, detail, 18, anchor='middle', fill=doc.muted))
    doc.add('</g>')
    return doc.svg()


def render_all(contrast=None, background=None, intensity=1.0, tint_strength=TINT_STRENGTH):
    """Every reference and controlled variant as {file stem: svg}."""
    bg = background or 'haze'
    out = {'materials': materials(contrast or 'balanced', bg, intensity, tint_strength),
           'objects': objects(contrast or 'balanced', bg, intensity, tint_strength),
           'architecture': architecture(contrast or 'sharp', bg, intensity, tint_strength),
           'optics': optics(contrast or 'sharp', bg, intensity, tint_strength),
           'slide': slide(contrast or 'balanced', bg, intensity, tint_strength)}
    for mode in BACKGROUNDS[1:]:  # controlled: the same board under the other background modes and the dark theme
        out[f'materials-{mode}'] = materials(contrast or 'balanced', mode, intensity, tint_strength)
    out['materials-dark'] = materials(contrast or 'balanced', 'haze', intensity, tint_strength, dark=True)
    return out


if __name__ == '__main__':
    import argparse
    import pathlib
    import subprocess
    parser = argparse.ArgumentParser(description='Write the Matter Design references and controlled variants.')
    parser.add_argument('--output-dir', type=pathlib.Path, required=True)
    parser.add_argument('--png', action='store_true', help='also rasterize with rsvg-convert')
    parser.add_argument('--contrast', choices=MODES, help='override information contrast without changing the finish')
    parser.add_argument('--background', choices=BACKGROUNDS, help='override the background mode')
    parser.add_argument('--intensity', type=float, default=1.0, help='atmosphere strength, 0 to 1')
    parser.add_argument('--tint-strength', type=float, default=TINT_STRENGTH,
                        help='material colour identity, 0 (monochrome) to 1 (as authored); default %(default)s')
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for stem, svg in render_all(args.contrast, args.background, args.intensity, args.tint_strength).items():
        path = args.output_dir / f'{stem}.svg'
        path.write_text(svg, encoding='utf-8')
        if args.png:
            subprocess.run(['rsvg-convert', path, '-o', path.with_suffix('.png')], check=True)
