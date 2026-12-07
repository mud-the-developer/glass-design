#!/usr/bin/env python3
"""Build the greenhouse slide, or check/refresh the glass on a moved node in a copy."""

import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops
from pptx import Presentation
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Pt

from build_slide import (INK, MUTED, ROOT, SCALE, SIZE, color, label, pane, paragraph,
                         picture, png, points, shape, text_frame)
from render_materials import CAST_COLOR, from_image, surface_layers, to_image

# Connection sites on an unrotated (rounded) rectangle: top, left, bottom, right.
NODES = {
    'Soil probe': ('silver', (332, 142, 168, 78), 'Reads moisture'),
    'Tank float': ('silver', (60, 304, 170, 86), 'Reads water level'),
    'Controller': ('frosted', (322, 304, 188, 86), 'Tests both signals'),
    'Pump': ('optical', (660, 304, 168, 86), 'Delivers water'),
    'Root zone': (None, (660, 142, 168, 78), 'Receives water'),
}
ROUTES = (
    ('Dry soil signal', 'Soil probe', 2, 'Controller', 0),
    ('Water present signal', 'Tank float', 3, 'Controller', 1),
    ('Enable pump', 'Controller', 3, 'Pump', 1),
    ('Water to roots', 'Pump', 0, 'Root zone', 2),
    ('Moisture feedback', 'Root zone', 1, 'Soil probe', 3),
)


def background():
    """One soft face boundary runs through the logic and pump, not along an arrow."""
    with Image.open(ROOT / 'examples/light-slide-backdrop.png') as im:
        scene = from_image(im.convert('RGB'))
    x, y, w, h = (v * SCALE for v in (32, 119, 896, 300))
    yy, xx = np.ogrid[:h, :w]
    edge = (yy - .095 * xx - 175 * SCALE) / (4 * SCALE)
    blend = ((1 + np.tanh(edge)) / 2).astype('float32')
    upper = np.array([.91, .95, .94], dtype='float32')
    lower = np.array([.57, .69, .70], dtype='float32')
    scene[y:y+h, x:x+w] = upper + blend[..., None] * (lower - upper)
    return to_image(scene)


def presets():
    return json.loads((ROOT / 'references/presets.json').read_text())['modes']


def build():
    deck = Presentation()
    deck.slide_width, deck.slide_height = points(SIZE)
    deck.core_properties.title = 'When does the greenhouse pump run?'
    slide = deck.slides.add_slide(deck.slide_layouts[5])
    title = slide.shapes.title
    title.left, title.top, title.width, title.height = points((48, 25, 864, 56))
    text_frame(title.text_frame)
    paragraph(title.text_frame.paragraphs[0], 'Two sensor readings gate the pump', size=34, bold=True)
    image = background()
    scene = from_image(image)
    picture(slide, 'Clean scene', png(image), (0, 0, *SIZE))
    title._element.addprevious(slide.shapes[-1]._element)
    label(slide, 'Condition', (49, 80, 862, 28),
          'The controller enables watering only when the soil is dry and the tank is not empty.', size=17)
    nodes = {}
    modes = presets()
    for name, (mode, box, detail) in NODES.items():
        if mode:
            frame, radius = pane(slide, scene, modes, name, box, mode)
            node = slide.shapes[-1]
        else:
            node = shape(slide, name, box, MSO_SHAPE.ROUNDED_RECTANGLE)
            node.fill.solid(); node.fill.fore_color.rgb = color('F7FAF7')
            node.adjustments[0] = .16
            frame, radius = node.text_frame, .16 * min(box[2:])
        text_frame(frame, padding=(13, 5), radius=radius)
        paragraph(frame.paragraphs[0], name, size=22, bold=True)
        paragraph(frame.add_paragraph(), detail, size=14, ink=INK)
        nodes[name] = node
    for name, start, start_site, end, end_site in ROUTES:
        conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, 0, 0, Pt(1), Pt(1))
        conn.name = name
        conn.begin_connect(nodes[start], start_site)
        conn.end_connect(nodes[end], end_site)
        conn.line.color.rgb = color('284A53'); conn.line.width = Pt(2.4)
        if name == 'Moisture feedback':
            conn.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        tip = OxmlElement('a:tailEnd'); tip.set('type', 'triangle')
        conn.line._get_or_add_ln().append(tip)
        conn._element.nvCxnSpPr.cNvPr.set('descr', f'{start} to {end}: {name}.')
    label(slide, 'Flow key', (49, 438, 864, 33),
          'Solid arrows carry sensor signals, the enable command and water.', size=17, bold=True)
    label(slide, 'Feedback key', (49, 474, 864, 28),
          'The dashed return is moisture feedback to the soil probe, not a water pipe.', size=16, ink=MUTED)
    return deck


def pixel_box(item):
    return tuple(round(v.pt * SCALE) for v in (item.left, item.top, item.width, item.height))


def matches(blob, expected):
    with Image.open(BytesIO(blob)) as source:
        if source.size != expected.size:
            return False
        actual = source if source.mode == expected.mode else source.convert(expected.mode)
        return ImageChops.difference(actual, expected).getbbox(alpha_only=False) is None


def replace_image(slide, blip, image):
    attr = qn('r:embed'); old = blip.get(attr)
    _, new = slide.part.get_or_add_image_part(png(image)); blip.set(attr, new)
    if old != new and old not in slide._element.xpath('//@r:embed'):
        slide.part.drop_rel(old)


def registrations(deck, repair=False):
    """Compare with the clean embedded scene. Write only out-of-registration panes/shadows."""
    slide = deck.slides[0]
    shapes = {s.name: s for s in slide.shapes}
    back = shapes['Clean scene']
    with Image.open(BytesIO(back.image.blob)) as im:
        if pixel_box(back) != (0, 0, *im.size) or back.rotation or any((back.crop_left, back.crop_top, back.crop_right, back.crop_bottom)):
            raise ValueError('This example requires the original full-slide, uncropped background.')
        scene = from_image(im.convert('RGB'))
    modes = presets(); stale = []
    for name, (mode, _, _) in NODES.items():
        if not mode:
            continue
        node, shadow = shapes[name], shapes[f'{name} shadow']
        if node.rotation:
            raise ValueError(f'{name}: rotated panes are not supported by this example.')
        box = pixel_box(node)
        layers = surface_layers(scene, box, mode, modes[mode], radius=node.adjustments[0]*min(box[2:]))
        (body_blip,) = node._element.xpath('./p:spPr/a:blipFill/a:blip')
        body = to_image(layers.body)
        ok_body = matches(slide.part.related_part(body_blip.get(qn('r:embed'))).blob, body)
        alpha = to_image(layers.shadow_alpha)
        cast = Image.new('RGBA', alpha.size, CAST_COLOR); cast.putalpha(alpha)
        expected_box = (*layers.shadow_origin, *alpha.size)
        ok_shadow = matches(shadow.image.blob, cast)
        if ok_body and ok_shadow and pixel_box(shadow) == expected_box:
            continue
        stale.append(name)
        if repair:
            if not ok_body:
                replace_image(slide, body_blip, body)
            if not ok_shadow:
                (cast_blip,) = shadow._element.xpath('./p:blipFill/a:blip')
                replace_image(slide, cast_blip, cast)
            shadow.left, shadow.top, shadow.width, shadow.height = points(v/SCALE for v in expected_box)
    return stale


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check', type=Path, metavar='DECK')
    mode.add_argument('--refresh', type=Path, metavar='DECK')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.check:
        if args.output:
            parser.error('--check does not write an output')
        stale = registrations(Presentation(args.check))
        print('Stale: ' + ', '.join(stale) if stale else 'All panes registered.')
        return int(bool(stale))
    if not args.output or (args.refresh and args.refresh.resolve() == args.output.resolve()):
        parser.error('Supply --output; refresh to a different file.')
    if args.refresh:
        deck = Presentation(args.refresh)
        print('Refreshed:', ', '.join(registrations(deck, repair=True)) or 'none')
    else:
        deck = build()
    deck.save(args.output)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
