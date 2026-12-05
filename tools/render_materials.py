#!/usr/bin/env python3
"""Render the still glass material studies (NumPy and Pillow 10.1+)."""

import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
PAPER = '#F3F4F1'
INK = '#222A2C'
MUTED = '#4D5859'
HAIRLINE = '#CDD2CD'
WHITE = '#FCFEFF'
MODES = ('silver', 'frosted', 'optical')
TITLES = ('Silver Glass', 'Frosted Glass', 'Optical Glass')
ATLAS_TILE = (103.5, 59.5, 82)
LUMA = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)


def rgb(color):
    return np.array(ImageColor.getrgb(color), dtype=np.float32) / 255


def from_image(image):
    return np.asarray(image, dtype=np.float32) / 255


def to_image(scene):
    return Image.fromarray(np.rint(np.clip(scene, 0, 1) * 255).astype(np.uint8))


def linear_rgb(srgb):
    return np.where(srgb <= .04045, srgb / 12.92, ((srgb + .055) / 1.055) ** 2.4)


def srgb_rgb(linear):
    return np.where(linear <= .0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - .055)


def blur(scene, radius):
    return from_image(to_image(scene).filter(ImageFilter.GaussianBlur(radius))) if radius else scene


def grid(shape):
    h, w = shape[:2]
    return np.ogrid[:h, :w]


def sample(scene, x, y):
    """Bilinear coordinate sampling; values, not board elements, are distorted."""
    h, w = scene.shape[:2]
    x, y = np.clip(x, 0, w - 1), np.clip(y, 0, h - 1)
    i, j = x.astype(np.intp), y.astype(np.intp)
    u, v = (x - i)[..., None], (y - j)[..., None]
    i1, j1 = np.minimum(i + 1, w - 1), np.minimum(j + 1, h - 1)
    return ((1 - v) * ((1 - u) * scene[j, i] + u * scene[j, i1])
            + v * ((1 - u) * scene[j1, i] + u * scene[j1, i1]))


def mix(a, b, t):
    return a + (b - a) * np.asarray(t)[..., None]


def bell(x, spread):
    return np.exp(-0.5 * np.square(x / spread))


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def light_vector(angle):
    angle = math.radians(angle)
    return math.cos(angle), math.sin(angle)


def noise(shape, seed):
    return np.random.default_rng(seed).uniform(-1, 1, shape)


def reconstruct(scene, box, scene_angle, seed):
    """Replace the entire half-open box using only source pixels outside it.

    For three nearby contour angles, intersect both rays with the mask perimeter
    beyond the bilinear footprint, interpolate by distance, and average. Smooth
    the fill inside the mask and match a little of the exterior grain. This is a
    plausible blurred environment, not recovery of the hidden original scene.
    """
    x0, y0, x1, y1 = box
    yy, xx = np.mgrid[y0:y1, x0:x1]
    fill = np.zeros((*xx.shape, 3))
    for offset, weight in ((-13, .22), (0, .56), (13, .22)):
        ux, uy = light_vector(scene_angle + offset)

        def exit_ray(dx, dy):
            # Exit at least one whole pixel beyond an edge along its normal:
            # even the nearest tap of the bilinear footprint is unmasked.
            sx = ((x1 + 1 if dx > 0 else x0 - 2) - xx) / dx if dx else np.inf
            sy = ((y1 + 1 if dy > 0 else y0 - 2) - yy) / dy if dy else np.inf
            d = np.minimum(sx, sy)
            return d, sample(scene, xx + d * dx, yy + d * dy)

        dm, minus = exit_ray(-ux, -uy)
        dp, plus = exit_ray(ux, uy)
        fill += weight * mix(minus, plus, dm / (dm + dp))

    result = scene.copy()
    result[y0:y1, x0:x1] = fill
    depth = np.minimum.reduce((xx - x0 + 1, x1 - xx, yy - y0 + 1, y1 - yy))
    fill = mix(fill, blur(result, 2.5)[y0:y1, x0:x1], 0.8 * smooth(depth / 10))
    result[y0:y1, x0:x1] = fill + (0.009 * smooth(depth / 5) * noise(xx.shape, seed))[..., None]
    return result


def surface(scene, tile, mode, p, *, illuminated_from=None, canvas=None, failure=None):
    """Draw one isolated material on the unchanged scene, before any glyphs."""
    cx, cy, size = tile
    radius = p['corner_radius'] * size
    rim_size = p['rim_thickness'] * size
    softness = p['shadow_softness'] * size
    shade = p['internal_shading']
    rough = p['surface_roughness']
    tint = rgb(p['material_tint'])
    lx, ly = light_vector(p['light_direction'] if illuminated_from is None else illuminated_from)
    y, x = grid(scene.shape)
    dx, dy = x - cx, y - cy
    half = size / 2
    qx, qy = np.abs(dx) - (half - radius), np.abs(dy) - (half - radius)
    depth = radius - np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) - np.minimum(np.maximum(qx, qy), 0)
    alpha = smooth(depth + .5)
    gy, gx = np.gradient(-depth)
    norm = np.maximum(np.hypot(gx, gy), 1e-6)
    nx, ny = gx / norm, gy / norm
    facing = np.clip(nx * lx + ny * ly, -1, 1)
    along = (dx * lx + dy * ly) / half
    across = (dy * lx - dx * ly) / half
    lobe_power = 2.8 - 2 * rough
    favor = (.5 + .5 * facing) ** lobe_power
    d = np.maximum(depth, 0)
    rim_coverage = min(1., 2 * rim_size)
    rim = rim_coverage * bell(d - max(.48, .28 * rim_size), max(.32, .38 * rim_size))
    crown = rim_coverage * bell(d - 1.15 * rim_size, max(.40, (.65 + rough) * rim_size))
    soft_edge = bell(d - .19 * softness, max(.55, (.35 + rough) * softness))

    # Controls are purposely independent: blur acts on the scene, transmission
    # mixes local detail with broad ambient color, then opacity sets veil coverage.
    local = blur(scene, p['diffusion'] * size)
    ambient = blur(scene, .27 * size)
    if p['refraction_strength']:
        # A rounded lip compresses the scene just inside the silhouette;
        # a gentler, opposite curvature affects the center. The two weighted
        # unit-or-shorter vectors keep total displacement within the preset.
        inset = bell(d, max(2 * rim_size, .051 * size))
        curve = .31 * (1 - inset) / np.maximum(np.hypot(dx, dy), half)
        limit = size * p['refraction_strength']
        local = sample(local, x + limit * (curve * dx - inset * nx),
                       y + limit * (curve * dy - inset * ny))
    transmitted = mix(ambient, local, p['transmission'])
    light_color, dark_color = rgb(WHITE), rgb('#182934')
    dark_cast = shade * (.10 if mode == 'optical' else .16)

    if failure == 'slab':
        # The rejected single opaque face with an artificial, even inset bevel.
        body = mix(tint * .69, tint, 1 - bell(d - 3, 2.4))
        body = mix(body, light_color, .6 * bell(d, 1.15))
    elif failure == 'alpha':
        body = mix(scene, tint, p['opacity'])
    elif failure == 'flat':
        body = mix(scene, tint, p['opacity'])
        body = mix(body, light_color, .53 * rim)
    elif mode == 'silver':
        body = mix(transmitted, tint, p['opacity'])
        horizontal = np.abs(ny) ** 2.4
        tilt = (np.clip(-dy / half, -1, 1) + 1) / 2
        body *= (1 - shade * (.10 + .29 * (1 - tilt)))[..., None]
        body = mix(body, dark_color, shade * (.28 * soft_edge + .74 * rim) * (1 - horizontal))
        body = mix(body, light_color, horizontal * (p['rim_luminance'] * rim +
                   p['specular_intensity'] * crown * (.3 + .7 * favor)))
    elif mode == 'frosted':
        backdrop_luma = ambient @ LUMA
        body = mix(mix(transmitted, tint, p['opacity']), dark_color, shade * (.36 * soft_edge * (1 - favor) +
                   .2 * (1 - along.clip(-1, 1)) + .47 * rim * backdrop_luma))
        gleam = p['rim_luminance'] * rim * (.17 + .72 * favor) + p['specular_intensity'] * crown * favor * .46
        body = mix(body, light_color, gleam)
    else:
        # A lens sees its own environment; the cold/warm balance is not a fixed
        # color effect painted over the scene. Shoulder reflection is separate
        # from the directional rim, and the opposite direction can catch fill.
        light = sample(ambient, np.asarray(cx + lx * .73 * size), np.asarray(cy + ly * .73 * size))
        fill = sample(ambient, np.asarray(cx - lx * .76 * size), np.asarray(cy - ly * .76 * size))
        light_luma, fill_luma = light @ LUMA, fill @ LUMA
        facing_veil = bell(along - .79, .36 + .30 * rough)
        ambient_luma = ambient @ LUMA
        local_luma = transmitted @ LUMA
        bright_site = smooth((ambient_luma - .10) / .62)
        density = np.clip(p['opacity'] * (.43 + .4 * ambient_luma + .1 * local_luma + .75 * facing_veil), 0, 1)
        # Keep a dark ray dark rather than coloring it from the broad ambient
        # field. Preserve the scene's hue before blending with the base tint.
        veil = mix(tint, .67 * transmitted, .68)
        transmitted += .28 * (transmitted - ambient) + .32 * (transmitted - local_luma[..., None])
        body = mix(transmitted, veil, density)
        shade_color = mix(dark_color, ambient * .56, .42)
        shoulder = bell(d - 3.7 * rim_size, max(.8, softness * (.8 + .58 * light_luma)))
        crest = bell(across + .14, .36 + .50 * rough)
        spill_shape = (.08 + .92 * crest) * favor
        body = mix(body, shade_color, shade * ((.35 * soft_edge + .32 * shoulder) *
                   (1 - .5 * bright_site) * (1 - spill_shape) + .14 * facing_veil + .04))
        body = mix(body, mix(light_color, light, .64),
                   (.61 + .92 * light_luma) * p['specular_intensity'] * shoulder * spill_shape)
        # A counter-reflection takes its color from the far side but is more
        # localized than the key. Cross-lit and unlit facets can recede.
        kick = (.5 - .5 * facing) ** (1.22 * lobe_power)
        kick *= bell(across - .18, .34 + .46 * rough) * (
            .24 + .54 * fill_luma + .28 * (1 - bright_site) * light_luma)
        body = mix(body, mix(light_color, fill, .70), p['specular_intensity'] * shoulder * kick * .68)
        spec = (.13 + .87 * bell(across + .02, .49 + .44 * rough)) * favor * (1 - .17 * bright_site)
        rim_response = .025 + 1.13 * spec + kick
        body = mix(body, mix(light_color, mix(fill, light, favor), .21), p['rim_luminance'] * rim * rim_response)

    if p['microtexture_intensity']:
        body += (p['microtexture_intensity'] * (.38 + .62 * soft_edge) * noise(depth.shape, 19))[..., None]

    if canvas is not None:
        scene = canvas
    if failure == 'glow':
        # Wrong-side highlight is drawn on the same unchanged environment.
        aura = bell(depth, 2.6 + softness) * (.15 + .72 * (1 - favor) ** 3)
        scene = mix(scene, rgb('#D3F6FF'), .67 * aura)
        body = mix(body, rgb('#E9FCFF'), .76 * bell(d, 1.6) * (1 - favor) ** 3)
        dark_cast = 0
    cast = bell(depth + .29 * softness, max(.65, softness)) * (.38 + .62 * (1 - favor))
    scene = mix(scene, dark_color, dark_cast * cast)
    return mix(scene, body, alpha)


def glyph_stencil(tile, name):
    """A sharp, independently drawn foreground. Supersample only this patch."""
    cx, cy, size = tile
    side = int(size)
    oversampling = 4
    length = side * oversampling
    patch = Image.new('L', (length, length))
    draw = ImageDraw.Draw(patch)
    stroke = max(1, round(length * (.053 if name in ('display', 'bolt') else .043)))

    def points(coords):
        return [(round(x * length), round(y * length)) for x, y in coords]

    def line(*coords):
        coords = points(coords)
        draw.line(coords, fill=255, width=stroke, joint='curve')
        r = (stroke - 1) / 2
        for x, y in (coords[0], coords[-1]):
            draw.ellipse((x-r, y-r, x+r, y+r), fill=255)

    def round_box(x0, y0, x1, y1, r=.045, fill=None):
        draw.rounded_rectangle(points(((x0, y0), (x1, y1))), radius=round(r * length),
                               fill=fill, outline=255, width=stroke)

    if name == 'display':
        round_box(.225, .250, .775, .628, .053)
        line((.377, .389), (.443, .441), (.377, .493))
        line((.527, .485), (.620, .485))
        line((.50, .64), (.50, .733))
        line((.332, .748), (.668, .748))
    elif name == 'folder':
        line((.28, .70), (.28, .33), (.44, .33), (.50, .40), (.73, .40),
             (.73, .70), (.28, .70))
    elif name == 'sliders':
        line((.27, .403), (.45, .403))
        round_box(.455, .354, .55, .45)
        line((.555, .403), (.73, .403))
        line((.27, .59), (.539, .59))
        round_box(.545, .541, .64, .637)
        line((.645, .59), (.73, .59))
    elif name == 'layers':
        line((.255, .437), (.50, .307), (.745, .437), (.50, .564), (.255, .437))
        line((.266, .574), (.50, .704), (.734, .574))
    elif name == 'pause':
        line((.425, .331), (.425, .669))
        line((.575, .331), (.575, .669))
    elif name == 'bolt':
        line((.566, .225), (.284, .548), (.448, .548), (.392, .778),
             (.716, .444), (.539, .444), (.566, .225))
    else:  # calibration foreground: a stylized aperture, identical in all cells
        line((.332, .50), (.50, .332), (.668, .50), (.50, .668), (.332, .50))
        dot = points(((.464, .464), (.536, .536)))
        draw.ellipse(dot, fill=255)

    mask = patch.resize((side, side), Image.Resampling.LANCZOS)
    left, top = round(cx - (side-1)/2), round(cy - (side-1)/2)
    return mask, (left, top, left + side, top + side)


def support_light_ink(face, stencil, ink):
    """Gently compress bright scene tones under a light glyph, before inking."""
    mask, box = stencil
    coverage = np.asarray(mask)
    linear = linear_rgb(from_image(face.crop(box)))
    luminance = linear @ LUMA
    ink_light = linear_rgb(rgb(ink)) @ LUMA
    # Include almost-opaque pixels when fitting; still leave a small headroom
    # above 3:1 for rounding the prepared face back to 8-bit sRGB.
    peak = luminance[coverage >= 248].max()
    if peak <= (ink_light + .05) / 3 - .05:
        return
    ceiling = (ink_light + .05) / 3.10 - .05
    knee = .67 * ceiling
    gain = 1 / (ceiling - knee) - 1 / (peak - knee)

    # Back the entire footprint with one smooth field, not the thin strokes.
    rows, cols = np.nonzero(coverage >= 128)
    y, x = grid(coverage.shape)
    dx = np.maximum(cols.min() - x, x - cols.max()).clip(0, None)
    dy = np.maximum(rows.min() - y, y - rows.max()).clip(0, None)
    size = min(mask.size)
    field = 1 - smooth((np.hypot(dx, dy) - .02 * size) / (.14 * size))
    excess = np.maximum(luminance - knee, 0)
    compressed = excess / (1 + gain * excess)
    attenuation = field * (excess - compressed) / np.maximum(luminance, knee)
    face.paste(to_image(srgb_rgb(linear * (1 - attenuation[..., None]))), box)


def control(environment, mode, p, tile=ATLAS_TILE, *, failure=None):
    scene, angle = environment
    image = to_image(surface(scene, tile, mode, p, illuminated_from=angle, failure=failure))
    cx, cy, _ = tile
    patch = np.asarray(image)[int(cy)-4:int(cy)+5, int(cx)-4:int(cx)+5]
    ink = INK if patch.mean() > 144 else WHITE
    if failure == 'weak':
        ink = '#738289'
    mask, box = glyph_stencil(tile, 'aperture')
    image.paste(ink, box, mask)
    return image


def calibration_scene(kind):
    y, x = grid((120, 208))
    diagonal = (y - .32 * (x - 103.5) - 38) / 40
    ramp = smooth((diagonal + .55) / 1.35)
    if kind == 'light':
        a, b, c, calibration = '#F1F0EA', '#BDCBD0', '#FCF5E5', '#647A80'
        angle = 224
    elif kind == 'dark':
        a, b, c, calibration = '#102630', '#31404C', '#395B65', '#AABDC2'
        angle = 220
    else:
        a, b, c, calibration = '#819A91', '#325C70', '#E8BE8F', '#E9DFB5'
        angle = 33
    lx, ly = light_vector(angle)
    cx, cy, _ = ATLAS_TILE
    spot = bell(x - cx - 86 * lx, 83) * bell(y - cy - 86 * ly, 63)
    scene = mix(rgb(a), rgb(b), ramp)
    scene = mix(scene, rgb(c), spot * .78)
    # A scene feature, not a foreground mark. Its continuation makes it possible
    # to compare how each material suppresses, diffuses or displaces the line.
    trace = .90 * bell(y - (81 - .395 * (x - 103.5)), 1.4)
    return mix(scene, rgb(calibration), trace), angle


class Plate:
    def __init__(self, size, title, dek):
        self.image = Image.new('RGB', size, PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.large = ImageFont.load_default(size=25)
        self.small = ImageFont.load_default(size=14)
        self.text(18, 14, title, large=True)
        self.text(19, 47, dek, dim=True)
        self.rule(70)

    def text(self, x, y, label, *, large=False, dim=False):
        self.draw.text((x, y), label, fill=MUTED if dim else INK,
                       font=self.large if large else self.small, anchor='lt')

    def rule(self, y):
        self.draw.line((18, y, self.image.width - 18, y), fill=HAIRLINE)

    def paste(self, image, x, y, mask=None):
        self.image.paste(image, (x, y), mask)


def atlas(presets, environments):
    plate = Plate((798, 511), 'Glass material atlas', 'One shape and glyph. The scene stays fixed down each column.')
    for col, label in enumerate(('Light', 'Dark', 'Colored / lower-right light')):
        plate.text(138 + col * 217, 82, label)
    descriptions = (('Neutral body', 'Fine, shaped rims'), ('Soft detail', 'Scene still visible'),
                    ('Displaced edge', 'Directional light'))
    for row, mode in enumerate(MODES):
        y = 103 + row * 128
        plate.text(19, y + 34, TITLES[row])
        for i, line in enumerate(descriptions[row]):
            plate.text(19, y + 58 + i * 18, line, dim=True)
        for col, environment in enumerate(environments):
            plate.paste(control(environment, mode, presets[mode]), 138 + col * 217, y)
    plate.text(19, 485, 'Follow the fine diagonal line from the scene through each material.', dim=True)
    return plate.image


def optical_face(backdrop, tiles, p, direction):
    """Return the actual pre-ink backing and the stencils used to paint it."""
    rendered = backdrop
    stencils = []
    for name, cx, side in tiles:
        tile = (cx, 59.5, side)
        rendered = surface(backdrop, tile, 'optical', p, illuminated_from=direction, canvas=rendered)
        stencils.append(glyph_stencil(tile, name))
    face = to_image(rendered)
    for stencil in stencils:
        support_light_ink(face, stencil, WHITE)
    return face, stencils


def authored_scenes():
    """An analytic environment per study; no photographs or reference pixels."""
    y, x = grid((120, 260))
    studies = (
        ('Single display', 232, ('#173944', '#47737B', '#C9C5A5'), (('display', 123.5, 82),)),
        ('Four equal tiles', 313, ('#25283F', '#656084', '#DAB199'),
         (('folder', 39.5, 46), ('sliders', 99.5, 46), ('layers', 159.5, 46), ('pause', 219.5, 46))),
        ('Single bolt', 54, ('#183140', '#497179', '#C2AB87'), (('bolt', 138.5, 82),)),
    )
    for label, direction, colors, tiles in studies:
        lx, ly = light_vector(direction)
        along = (x - 130) * lx + (y - 60) * ly
        across = (y - 60) * lx - (x - 130) * ly
        dark, mid, light = map(rgb, colors)
        edge = along + .0018 * across**2 + 17
        scene = mix(dark, mid, smooth(edge / 13))
        scene = mix(scene, light, .76 * smooth((along + 41) / 145))
        yield label, direction, tiles, scene, to_image(scene), None


OPTICAL_STUDIES = (
    ('01-display', 'Single display', (83, 14, 177, 106), 25, 222, (('display', 129.5, 82),)),
    ('02-icon-row', 'Four equal tiles', (12, 30, 248, 90), -53, 230,
     (('folder', 41.5, 48), ('sliders', 99.5, 48), ('layers', 157.5, 48), ('pause', 215.5, 48))),
    ('03-bolt', 'Single bolt', (83, 14, 177, 106), 24, 52, (('bolt', 129.5, 82),)),
)


def reference_scenes(directory):
    for i, (filename, label, box, contour, direction, tiles) in enumerate(OPTICAL_STUDIES):
        with Image.open(directory / f'{filename}.png') as image:
            if image.size != (260, 120):
                raise ValueError(f'{filename}.png: this study needs a 260 × 120 frame')
            frame = image.convert('RGBA')
        original = frame.convert('RGB')
        backdrop = reconstruct(from_image(original), box, contour, i)
        yield label, direction, tiles, backdrop, original, frame.getchannel('A')


def optical_comparison(p, reference_dir=None):
    local = reference_dir is not None
    subtitle = ('Three reconstructed scenes with independent tiles and glyphs.' if local else
                'One change in light. The face samples it; the glyph stays sharp.')
    plate = Plate((576, 553), 'Optical Glass at native size', subtitle)
    plate.text(18, 82, 'Supplied original' if local else 'Unoccupied scene')
    plate.text(298, 82, 'Rendered study' if local else 'Same scene through glass')
    scenes = reference_scenes(reference_dir) if local else authored_scenes()
    for i, (label, direction, tiles, backdrop, left, frame_mask) in enumerate(scenes):
        y = 105 + i * 142
        lx, ly = light_vector(direction)
        plate.text(18, y, f'{i+1:02d}  {label}', dim=True)
        plate.text(298, y, f"Light from {'upper' if ly < 0 else 'lower'} {'left' if lx < 0 else 'right'}", dim=True)
        result, stencils = optical_face(backdrop, tiles, p, direction)
        for mask, box in stencils:
            result.paste(WHITE, box, mask)
        plate.paste(left, 18, y + 17, frame_mask)
        plate.paste(result, 298, y + 17, frame_mask)
    plate.text(18, 532, 'Both columns: 260 by 120 px per frame, without scaling.', dim=True)
    return plate.image


def material_errors(presets, environments):
    plate = Plate((632, 893), 'Material errors and corrections', 'Same scene, silhouette, and symbol within each pair.')
    plate.text(18, 82, 'Accept')
    plate.text(238, 82, 'Reject')
    errors = (
        ('silver', environments[0], 'slab', 'Silver Glass', ('Heavy bevel', 'Smooth the body;', 'use thin, shaped rims.')),
        ('frosted', environments[2], 'alpha', 'Frosted Glass', ('Alpha only', 'Diffuse the line; keep', 'broad color visible.')),
        ('optical', environments[2], 'flat', 'Optical Glass', ('Flat + even rim', 'Bend the scene line;', 'vary the rim light.')),
        ('optical', environments[1], 'glow', 'Light from upper left', ('Opposite glow', 'Light the facing rim;', 'keep falloff tight.')),
        ('optical', environments[1], 'weak', 'Small graphic at 32 px', ('Detail vanishes', 'Keep the glyph strong.', 'Check at native size.')),
    )
    for i, (mode, environment, failure, label, notes) in enumerate(errors):
        y = 105 + i * 158
        p = presets[mode]
        tile = ATLAS_TILE
        if failure == 'weak':
            tile = (103.5, 59.5, 32)
        plate.text(18, y, label, dim=True)
        plate.paste(control(environment, mode, p, tile), 18, y + 18)
        if failure == 'weak':
            p = dict(p, rim_luminance=.14, specular_intensity=.08, refraction_strength=.025)
        plate.paste(control(environment, mode, p, tile, failure=failure), 238, y + 18)
        for j, line in enumerate(notes):
            plate.text(460, y + 50 + j * 18, line, dim=j > 0)
        if i < len(errors) - 1:
            plate.rule(y + 147)
    return plate.image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, required=True, help='Directory for rendered PNG plates')
    parser.add_argument('--reference-dir', type=Path, help='Use the three local study targets instead of authored scenes')
    args = parser.parse_args()
    presets = json.loads((ROOT / 'references' / 'presets.json').read_text(encoding='utf-8'))['modes']
    if args.reference_dir is not None:
        name = 'optical-reference-comparison'
        if (args.reference_dir.resolve().is_relative_to(ROOT) or
                (args.output_dir / f'{name}.png').resolve().is_relative_to(ROOT)):
            parser.error('keep local targets and their comparison outside the skill checkout')
        try:
            plates = ((name, optical_comparison(presets['optical'], args.reference_dir)),)
        except (OSError, ValueError) as error:
            parser.error(str(error))
    else:
        environments = tuple(calibration_scene(kind) for kind in ('light', 'dark', 'colored'))
        plates = (('material-atlas', atlas(presets, environments)),
                  ('optical-scenes', optical_comparison(presets['optical'])),
                  ('material-errors', material_errors(presets, environments)))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for filename, image in plates:
        image.save(args.output_dir / f'{filename}.png', optimize=True)


if __name__ == '__main__':
    main()
