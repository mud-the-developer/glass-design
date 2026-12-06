#!/usr/bin/env python3
"""Render the still glass material studies (NumPy and Pillow 10.1+)."""

import argparse
import json
import math
from dataclasses import dataclass
from operator import index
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
ATLAS_BOX = (63, 19, 82, 82)
CAST_COLOR = '#182934'
LUMA = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
SHADOW_CUTOFF = 1 / 1024


@dataclass
class SurfaceLayers:
    body: np.ndarray
    mask: np.ndarray
    shadow_alpha: np.ndarray
    shadow_origin: tuple[int, int]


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


def padded_bounds(scene, box, padding):
    x, y, w, h = box
    height, width = scene.shape[:2]
    return max(0, x - padding), max(0, y - padding), min(width, x + w + padding), min(height, y + h + padding)


def blur_region(scene, bounds, radius):
    """Blur just the required output region with the real scene as its halo."""
    x, y, right, bottom = bounds
    if not radius:
        return np.asarray(scene[y:bottom, x:right], dtype=np.float32)
    # Pillow uses three extended box filters. Each has support within
    # ceil(radius + 1), including its fractional endpoint.
    x0, y0, x1, y1 = padded_bounds(scene, (x, y, right - x, bottom - y), 3 * math.ceil(radius + 1))
    image = to_image(np.asarray(scene[y0:y1, x0:x1], dtype=np.float32)).filter(ImageFilter.GaussianBlur(radius))
    return from_image(image.crop((x - x0, y - y0, right - x0, bottom - y0)))


def grid(shape):
    h, w = shape[:2]
    return np.arange(h, dtype=np.float32)[:, None], np.arange(w, dtype=np.float32)[None, :]


def sample(scene, x, y):
    """Bilinear coordinate sampling; values, not board elements, are distorted."""
    h, w = scene.shape[:2]
    x = np.clip(np.asarray(x, dtype=np.float32), 0, w - 1)
    y = np.clip(np.asarray(y, dtype=np.float32), 0, h - 1)
    fx, fy = np.floor(x), np.floor(y)
    u, v = (x - fx)[..., None], (y - fy)[..., None]
    i, j = fx.astype(np.intp), fy.astype(np.intp)
    i1, j1 = np.minimum(i + 1, w - 1), np.minimum(j + 1, h - 1)

    def tap(row, col):
        return scene[row, col].astype(np.float32, copy=False)

    return ((1 - v) * ((1 - u) * tap(j, i) + u * tap(j, i1))
            + v * ((1 - u) * tap(j1, i) + u * tap(j1, i1)))


def mix(a, b, t):
    return a + (b - a) * np.asarray(t, dtype=np.float32)[..., None]


def bell(x, spread):
    return np.exp(-0.5 * np.square(x / spread))


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def light_vector(angle):
    angle = math.radians(angle)
    return math.cos(angle), math.sin(angle)


def noise(shape, seed):
    field = np.random.default_rng(seed).random(shape, dtype=np.float32)
    field *= 2
    field -= 1
    return field


def reconstruct(scene, box, scene_angle, seed):
    """Replace the entire half-open box using only source pixels outside it.

    For three nearby contour angles, intersect both rays with the mask perimeter
    beyond the bilinear footprint, interpolate by distance, and average. Smooth
    the fill inside the mask and match a little of the exterior grain. This is a
    plausible blurred environment, not recovery of the hidden original scene.
    """
    x0, y0, w, h = box
    x1, y1 = x0 + w, y0 + h
    yy, xx = grid((h, w))
    yy, xx = yy + y0, xx + x0
    fill = np.zeros((h, w, 3), dtype=np.float32)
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
    depth = np.minimum(np.minimum(xx - x0 + 1, x1 - xx), np.minimum(yy - y0 + 1, y1 - yy))
    fill = mix(fill, blur_region(result, (x0, y0, x1, y1), 2.5), 0.8 * smooth(depth / 10))
    result[y0:y1, x0:x1] = fill + (0.009 * smooth(depth / 5) * noise((h, w), seed))[..., None]
    return result


def box_center(box):
    x, y, w, h = box
    return x + (w - 1) / 2, y + (h - 1) / 2


def scene_light(scene, box, fallback):
    """Estimate the light direction from a fully supported nearby ellipse."""
    cx, cy = box_center(box)
    _, _, w, h = box
    # When the outer ring meets a page edge, contract it symmetrically into
    # the clean scene. Clamping isolated samples would invent a bright side;
    # discarding the whole ring would miss real light behind a full-width pane.
    height, width = scene.shape[:2]
    rx = min(.73 * w, cx, width - 1 - cx)
    ry = min(.73 * h, cy, height - 1 - cy)
    angles = np.arange(24, dtype=np.float32) * (math.tau / 24)
    ux, uy = np.cos(angles), np.sin(angles)
    luma = (sample(scene, cx + rx * ux, cy + ry * uy) @ LUMA
            + sample(scene, cx + .84 * rx * ux, cy + .84 * ry * uy) @ LUMA)
    total = float(luma.sum())
    if total > 0:
        vx, vy = float(luma @ ux), float(luma @ uy)
        # The first harmonic must exceed 2.5% of the total luminance. This
        # ignores weak texture and cancelled light regardless of exposure.
        if math.hypot(vx, vy) > .025 * total:
            # Each harmonic component scales with its sampling radius; divide
            # back out so wide, tall, or edge-contracted rings keep screen angle.
            gx = vx / rx if rx > 0 else 0.0
            gy = vy / ry if ry > 0 else 0.0
            magnitude = math.hypot(gx, gy)
            if magnitude > 0:
                return gx / magnitude, gy / magnitude
    return light_vector(fallback)


def pane_geometry(box, radius, bounds):
    """Rounded-box depth and normals, on a one-pixel halo even at scene edges."""
    _, _, w, h = box
    cx, cy = box_center(box)
    x, y, right, bottom = bounds
    qx = np.abs(np.arange(x - 1, right + 1, dtype=np.float32)[None, :] - cx) - (w / 2 - radius)
    qy = np.abs(np.arange(y - 1, bottom + 1, dtype=np.float32)[:, None] - cy) - (h / 2 - radius)
    depth = radius - np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) - np.minimum(np.maximum(qx, qy), 0)
    nx = .5 * (depth[1:-1, :-2] - depth[1:-1, 2:])
    ny = .5 * (depth[:-2, 1:-1] - depth[2:, 1:-1])
    norm = np.maximum(np.hypot(nx, ny), 1e-6)
    nx /= norm
    ny /= norm
    return depth[1:-1, 1:-1], nx, ny


def backdrop_fields(scene, box, mode, p, d, nx, ny, u, v, lx, ly, rim_size):
    x0, y0, w, h = box
    short = min(w, h)
    limit = short * p['refraction_strength']
    x, y, right, bottom = padded_bounds(scene, box, math.ceil(limit))
    local = blur_region(scene, (x, y, right, bottom), p['diffusion'] * short)
    if limit:
        # The lip compresses the scene while a gentler, opposite curvature
        # affects the center. Together their displacements stay within limit.
        inset = bell(d, max(2 * rim_size, .051 * short))
        curve = .31 * (1 - inset) / np.maximum(np.hypot(u, v), 1)
        yy, xx = grid((h, w))
        local = sample(local, xx + (x0 - x) + limit * (curve * u - inset * nx),
                       yy + (y0 - y) + limit * (curve * v - inset * ny))

    x, y, right, bottom = x0, y0, x0 + w, y0 + h
    light = fill = None
    if mode == 'optical':
        cx, cy = box_center(box)
        height, width = scene.shape[:2]
        kx = min(max(cx + lx * .73 * w, 0), width - 1)
        ky = min(max(cy + ly * .73 * h, 0), height - 1)
        fx = min(max(cx - lx * .76 * w, 0), width - 1)
        fy = min(max(cy - ly * .76 * h, 0), height - 1)
        x, y = min(x, math.floor(min(kx, fx))), min(y, math.floor(min(ky, fy)))
        right, bottom = max(right, math.ceil(max(kx, fx)) + 1), max(bottom, math.ceil(max(ky, fy)) + 1)
    ambient = blur_region(scene, (x, y, right, bottom), .27 * short)
    if mode == 'optical':
        light, fill = sample(ambient, kx - x, ky - y), sample(ambient, fx - x, fy - y)
    ambient = ambient[y0 - y:y0 - y + h, x0 - x:x0 - x + w]
    # Diffusion sets the local scene detail, transmission mixes that detail
    # with broad ambient color, and opacity separately sets the veil coverage.
    return ambient, mix(ambient, local, p['transmission']), light, fill


def surface_layers(scene, box, mode, p, *, radius=None, illuminated_from=None):
    """Return the glass body, coverage, and cast without painting foregrounds.

    The clean sRGB scene is H×W×3 in [0, 1]. The integer (x, y, w, h) box
    must lie within it; its center is (x + (w-1)/2, y + (h-1)/2). Radius
    is in pixels, from zero through half the shorter side; the default scales
    with that side. Light is clockwise from screen right. An explicit angle
    takes precedence over the scene estimate, then the preset.

    Body (h×w×3), mask (h×w), and the padded, scene-clipped cast alpha are
    float32 in [0, 1]. Paint the CAST_COLOR at shadow_origin with shadow_alpha,
    then clip the opaque body (by the mask or equivalent native shape).
    """
    return _surface_layers(scene, box, mode, p, radius, illuminated_from, None)


def _surface_layers(scene, box, mode, p, radius, illuminated_from, failure):
    box = x0, y0, w, h = tuple(map(index, box))
    height, width = scene.shape[:2]
    if not (0 <= x0 < x0 + w <= width and 0 <= y0 < y0 + h <= height):
        raise ValueError('box must be nonempty and contained in the scene')
    short = min(w, h)
    radius = p['corner_radius'] * short if radius is None else float(radius)
    if not 0 <= radius <= short / 2:
        raise ValueError('radius must be between zero and half the shorter side')
    lx, ly = (scene_light(scene, box, p['light_direction']) if illuminated_from is None
              else light_vector(illuminated_from))
    rim_size = p['rim_thickness'] * short
    softness = p['shadow_softness'] * short
    shade, rough = p['internal_shading'], p['surface_roughness']
    lobe_power = 2.8 - 2 * rough
    wrong_glow = failure == 'glow'
    if wrong_glow:
        spread, offset, strength = 2.6 + softness, 0, .67 * .87
    else:
        spread, offset = max(.65, softness), .29 * softness
        strength = shade * (.10 if mode == 'optical' else .16)
    padding = (math.ceil(offset + spread * math.sqrt(2 * math.log(strength / SHADOW_CUTOFF)))
               if strength > SHADOW_CUTOFF else 0)
    bounds = padded_bounds(scene, box, padding)
    left, top, _, _ = bounds
    depth, nx, ny = pane_geometry(box, radius, bounds)
    facing = np.clip(nx * lx + ny * ly, -1, 1)
    favor = (.5 + .5 * facing) ** lobe_power
    if wrong_glow:
        # Only the diagnostic composite paints the opposite glow onto the
        # scene instead of casting a dark shadow. The geometry is shared.
        shadow = bell(depth, spread) * (.67 * (.15 + .72 * (1 - favor) ** 3))
    else:
        shadow = bell(depth + offset, spread) * (strength * (.38 + .62 * (1 - favor)))
    keep = np.s_[y0 - top:y0 - top + h, x0 - left:x0 - left + w]
    depth, nx, ny, favor, facing = depth[keep], nx[keep], ny[keep], favor[keep], facing[keep]
    mask = smooth(depth + .5)
    d = np.maximum(depth, 0)
    yy, xx = grid((h, w))
    u, v = (xx - (w - 1) / 2) / (w / 2), (yy - (h - 1) / 2) / (h / 2)
    along, across = u * lx + v * ly, v * lx - u * ly
    tint, light_color, dark_color = rgb(p['material_tint']), rgb(WHITE), rgb(CAST_COLOR)
    rim_coverage = min(1., 2 * rim_size)
    rim = rim_coverage * bell(d - max(.48, .28 * rim_size), max(.32, .38 * rim_size))
    crown = rim_coverage * bell(d - 1.15 * rim_size, max(.40, (.65 + rough) * rim_size))
    soft_edge = bell(d - .19 * softness, max(.55, (.35 + rough) * softness))

    if failure not in ('slab', 'alpha', 'flat'):
        ambient, transmitted, light, fill = backdrop_fields(scene, box, mode, p, d, nx, ny, u, v, lx, ly, rim_size)

    if failure == 'slab':
        # The rejected single opaque face with an artificial, even inset bevel.
        body = mix(tint * .69, tint, 1 - bell(d - 3, 2.4))
        body = mix(body, light_color, .6 * bell(d, 1.15))
    elif failure in ('alpha', 'flat'):
        source = np.asarray(scene[y0:y0 + h, x0:x0 + w], dtype=np.float32)
        body = mix(source, tint, p['opacity'])
        if failure == 'flat':
            body = mix(body, light_color, .53 * rim)
    elif mode == 'silver':
        body = mix(transmitted, tint, p['opacity'])
        horizontal = np.abs(ny) ** 2.4
        tilt = (np.clip(-v, -1, 1) + 1) / 2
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

    if wrong_glow:
        body = mix(body, rgb('#E9FCFF'), .76 * bell(d, 1.6) * (1 - favor) ** 3)
    np.clip(body, 0, 1, out=body)
    return SurfaceLayers(body, mask, shadow, (left, top))


def _paint(canvas, box, layers, cast_color):
    def blend(patch, color, alpha):
        values = np.asarray(patch, dtype=np.float32)
        if values is patch:
            patch[:] = mix(values, color, alpha)
        else:
            np.copyto(patch, mix(values, color, alpha), where=alpha[..., None] != 0)

    x, y = layers.shadow_origin
    h, w = layers.shadow_alpha.shape
    blend(canvas[y:y + h, x:x + w], rgb(cast_color), layers.shadow_alpha)
    x, y, w, h = box
    blend(canvas[y:y + h, x:x + w], layers.body, layers.mask)


def surface(scene, box, mode, p, *, radius=None, illuminated_from=None, canvas=None, failure=None):
    """Composite onto a fresh frame, sampling from scene, never from canvas."""
    layers = _surface_layers(scene, box, mode, p, radius, illuminated_from, failure)
    rendered = (scene if canvas is None else canvas).copy()
    _paint(rendered, box, layers, '#D3F6FF' if failure == 'glow' else CAST_COLOR)
    return rendered


def glyph_stencil(box, name):
    """A sharp, independently drawn foreground. Supersample only this patch."""
    x, y, w, h = box
    side = min(w, h)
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
    left, top = x + (w - side) // 2, y + (h - side) // 2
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


def control(environment, mode, p, box=ATLAS_BOX, *, failure=None):
    scene, angle = environment
    image = to_image(surface(scene, box, mode, p, illuminated_from=angle, failure=failure))
    cx, cy = map(int, box_center(box))
    patch = np.asarray(image)[max(0, cy-4):cy+5, max(0, cx-4):cx+5]
    ink = INK if patch.mean() > 144 else WHITE
    if failure == 'weak':
        ink = '#738289'
    mask, glyph_box = glyph_stencil(box, 'aperture')
    image.paste(ink, glyph_box, mask)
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
    cx, cy = box_center(ATLAS_BOX)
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
    rendered = backdrop.copy()
    stencils = []
    for name, box in tiles:
        layers = surface_layers(backdrop, box, 'optical', p, illuminated_from=direction)
        _paint(rendered, box, layers, CAST_COLOR)
        stencils.append(glyph_stencil(box, name))
    face = to_image(rendered)
    for stencil in stencils:
        support_light_ink(face, stencil, WHITE)
    return face, stencils


def authored_scenes():
    """An analytic environment per study; no photographs or reference pixels."""
    y, x = grid((120, 260))
    studies = (
        ('Single display', 232, ('#173944', '#47737B', '#C9C5A5'), (('display', (83, 19, 82, 82)),)),
        ('Four equal tiles', 313, ('#25283F', '#656084', '#DAB199'),
         (('folder', (17, 37, 46, 46)), ('sliders', (77, 37, 46, 46)),
          ('layers', (137, 37, 46, 46)), ('pause', (197, 37, 46, 46)))),
        ('Single bolt', 54, ('#183140', '#497179', '#C2AB87'), (('bolt', (98, 19, 82, 82)),)),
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
    ('01-display', 'Single display', (83, 14, 94, 92), 25, 222, (('display', (89, 19, 82, 82)),)),
    ('02-icon-row', 'Four equal tiles', (12, 30, 236, 60), -53, 230,
     (('folder', (18, 36, 48, 48)), ('sliders', (76, 36, 48, 48)),
      ('layers', (134, 36, 48, 48)), ('pause', (192, 36, 48, 48)))),
    ('03-bolt', 'Single bolt', (83, 14, 94, 92), 24, 52, (('bolt', (89, 19, 82, 82)),)),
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
        box = (88, 44, 32, 32) if failure == 'weak' else ATLAS_BOX
        plate.text(18, y, label, dim=True)
        plate.paste(control(environment, mode, p, box), 18, y + 18)
        if failure == 'weak':
            p = dict(p, rim_luminance=.14, specular_intensity=.08, refraction_strength=.025)
        plate.paste(control(environment, mode, p, box, failure=failure), 238, y + 18)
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
