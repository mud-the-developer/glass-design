#!/usr/bin/env python3
"""Build the editable packing-time example (renderer dependencies + python-pptx 1.0.2)."""

import argparse
from copy import deepcopy
from io import BytesIO
import json
from math import sqrt
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Pt

from render_materials import CAST_COLOR, from_image, surface_layers, to_image


ROOT = Path(__file__).resolve().parents[1]
SIZE = (960, 540)
SCALE = 2  # clean-scene pixels per slide point
FONT = 'Pretendard'
TITLE, MAIN, BODY = 36, 23, 17
INK, MUTED = '182934', '3D5261'
FIELD, RULE = 'F9FBFC', 'DCE4E8'
BENCH, TRAY = 80, 60


def color(hex_value):
    return RGBColor.from_string(hex_value.lstrip('#'))


def points(box):
    return tuple(Pt(value) for value in box)


def png(image):
    buffer = BytesIO()
    image.save(buffer, format='PNG')
    buffer.seek(0)
    return buffer


def shape(slide, name, box, geometry=MSO_SHAPE.RECTANGLE):
    item = slide.shapes.add_shape(geometry, *points(box))
    item.name = name
    item.line.fill.background()
    item.shadow.inherit = False
    style = item._element.find(qn('p:style'))
    # Impress can apply the theme's shadow despite the shape's empty effectLst.
    style.find(qn('a:effectRef')).set('idx', '0')
    # Shape styles default font color to lt1 (white); use dk1 so even cleared
    # panes keep dark ink on pale glass.
    font_ref = style.find(qn('a:fontRef'))
    if font_ref is not None:
        scheme = font_ref.find(qn('a:schemeClr'))
        if scheme is not None:
            scheme.set('val', 'dk1')
    return item


def rect(slide, name, box, hex_value):
    item = shape(slide, name, box)
    item.fill.solid()
    item.fill.fore_color.rgb = color(hex_value)
    return item


def picture(slide, name, image, box):
    item = slide.shapes.add_picture(image, *points(box))
    item.name = name


def picture_fill(slide, item, image):
    # Use a slide-owned image relationship, just like add_picture. The native
    # roundRect clips the opaque patch; pre-masking the bitmap clips it twice.
    _, rid = slide.part.get_or_add_image_part(png(image))
    fill = OxmlElement('a:blipFill')
    blip = OxmlElement('a:blip')
    blip.set(qn('r:embed'), rid)
    fill.append(blip)
    stretch = OxmlElement('a:stretch')
    stretch.append(OxmlElement('a:fillRect'))
    fill.append(stretch)
    item._element.spPr._insert_blipFill(fill)


def pane(slide, scene, presets, name, box, mode):
    p = presets[mode]
    pixel_box = tuple(value * SCALE for value in box)
    layers = surface_layers(scene, pixel_box, mode, p)
    alpha = to_image(layers.shadow_alpha)
    shadow = Image.new('RGBA', alpha.size, CAST_COLOR)
    shadow.putalpha(alpha)
    picture(slide, f'{name} shadow', png(shadow),
            tuple(value / SCALE for value in (*layers.shadow_origin, *alpha.size)))
    item = shape(slide, name, box, MSO_SHAPE.ROUNDED_RECTANGLE)
    item.adjustments[0] = p['corner_radius']
    picture_fill(slide, item, to_image(layers.body))
    radius = min(box[2:]) * p['corner_radius']
    return item.text_frame, radius


def text_frame(frame, *, padding=(0, 0), radius=0, wrap=False):
    # roundRect already reduces the native text rectangle at each corner.
    inset = radius * (1 - 1 / sqrt(2))
    horizontal, vertical = (Pt(max(0, value - inset)) for value in padding)
    frame.margin_left = frame.margin_right = horizontal
    frame.margin_top = frame.margin_bottom = vertical
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    frame.word_wrap = wrap
    frame.auto_size = MSO_AUTO_SIZE.NONE


def apply_font(font, *, size, ink, bold):
    font.name = FONT
    font.size = Pt(size)
    font.bold = bold
    font.color.rgb = color(ink)
    ea = OxmlElement('a:ea')
    ea.set('typeface', FONT)
    font._element.append(ea)


def paragraph(p, text, *, size=BODY, ink=INK, bold=False, align=PP_ALIGN.LEFT):
    p.alignment = align
    p.space_before = Pt(0)
    p.space_after = Pt(0)
    p.line_spacing = 1.15
    # Set both paragraph defaults (for replacement text) and explicit run
    # properties (PowerPoint ignores defRPr on existing runs).
    apply_font(p.font, size=size, ink=ink, bold=bold)
    run = p.add_run()
    run.text = text
    apply_font(run.font, size=size, ink=ink, bold=bold)


def label(slide, name, box, text, **style):
    item = slide.shapes.add_textbox(*points(box))
    item.name = name
    text_frame(item.text_frame)
    paragraph(item.text_frame.paragraphs[0], text, **style)


def chart(slide):
    rect(slide, 'Plot field', (56, 118, 552, 224), FIELD)
    label(slide, 'Plot heading', (78, 132, 500, 37), 'Packing time (seconds)',
          size=MAIN, bold=True)
    x0, span = 260, 246
    for tick in range(0, BENCH + 1, 20):
        x = x0 + span * tick / BENCH
        rect(slide, f'Grid {tick} s', (x - .5, 180, 1, 108), RULE if tick else MUTED)
        label(slide, f'Tick {tick} s', (x - 20, 290, 40, 25), str(tick),
              ink=MUTED, align=PP_ALIGN.CENTER)

    for name, seconds, y, fill in (
        ('Conventional bench', BENCH, 193, '627787'),
        ('Divided tray', TRAY, 249, '29586D'),
    ):
        width = span * seconds / BENCH
        label(slide, f'{name} label', (78, y, 176, 25), name)
        rect(slide, f'{name} bar', (x0, y, width, 25), fill)
        label(slide, f'{name} time', (x0 + width + 12, y, 64, 25), f'{seconds} s', bold=True)


def make_slide(backdrop, presets):
    deck = Presentation()
    deck.core_properties.title = 'Packing time with a divided tray'
    deck.core_properties.subject = 'An editable glass-material example using fictional data'
    deck.core_properties.author = 'Glass Design'
    deck.core_properties.last_modified_by = 'Glass Design'
    deck.slide_width, deck.slide_height = points(SIZE)
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color('E1E6E9')
    with Image.open(backdrop) as source:
        scene = from_image(source.convert('RGB'))
    picture(slide, 'Clean scene', str(backdrop), (0, 0, *SIZE))

    label(slide, 'Experiment context', (56, 29, 848, 28), 'FICTIONAL PACKING-TIME EXPERIMENT',
          bold=True, ink=MUTED)
    label(slide, 'Title', (56, 54, 848, 55), 'A divided tray cut packing time by a quarter',
          size=TITLE, bold=True)
    chart(slide)

    silver, radius = pane(slide, scene, presets, 'Time saved', (634, 118, 270, 88), 'silver')
    text_frame(silver, padding=(24, 12), radius=radius)
    paragraph(silver.paragraphs[0], f'{BENCH - TRAY} seconds saved', size=MAIN, bold=True)

    optical, radius = pane(slide, scene, presets, 'Relative reduction', (634, 222, 270, 120), 'optical')
    text_frame(optical, padding=(24, 14), radius=radius)
    paragraph(optical.paragraphs[0], f'{(BENCH - TRAY) / BENCH:.0%}', size=TITLE, bold=True)
    paragraph(optical.add_paragraph(), 'less packing time')

    label(slide, 'Interpretation heading', (56, 351, 848, 24), 'INTERPRETATION',
          bold=True, ink=MUTED)
    note, radius = pane(slide, scene, presets, 'Interpretation', (56, 378, 848, 132), 'frosted')
    text_frame(note, padding=(26, 18), radius=radius, wrap=True)
    p = note.paragraphs[0]
    paragraph(p, 'Both setups packed the same parts. The 80-second bench time is the baseline.')
    # Keep note styling even if an editor replaces the entire paragraph.
    level = deepcopy(p._p.get_or_add_pPr())
    level.tag = qn('a:lvl1pPr')
    note._txBody.find(qn('a:lstStyle')).append(level)
    return deck


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='destination .pptx file')
    args = parser.parse_args()
    backdrop = ROOT / 'examples' / 'light-slide-backdrop.png'
    presets = json.loads((ROOT / 'references' / 'presets.json').read_text(encoding='utf-8'))['modes']
    make_slide(backdrop, presets).save(args.output)


if __name__ == '__main__':
    main()
