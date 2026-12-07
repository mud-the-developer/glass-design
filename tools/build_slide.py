#!/usr/bin/env python3
"""Build the editable packing-time example (renderer dependencies + python-pptx 1.0.2)."""

import argparse
from copy import deepcopy
from io import BytesIO
import json
from math import sqrt
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_DATA_LABEL_POSITION, XL_TICK_MARK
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
DECORATIVE_NS = 'http://schemas.microsoft.com/office/drawing/2017/decorative'
DECORATIVE_EXT = '{C183D7F6-B498-43B3-948B-1728B52AA6E4}'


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


def _nonvisual(item):
    return item._element.find(f'.//{qn("p:cNvPr")}')


def _mark_decorative(item):
    props = _nonvisual(item)
    props.attrib.pop('descr', None)  # add_picture() defaults to a filename.
    extensions = OxmlElement('a:extLst')
    props.append(extensions)
    extension = OxmlElement('a:ext')
    extensions.append(extension)
    extension.set('uri', DECORATIVE_EXT)
    etree.SubElement(extension, f'{{{DECORATIVE_NS}}}decorative',
                     nsmap={'adec': DECORATIVE_NS}, val='1')


def picture(slide, name, image, box):
    item = slide.shapes.add_picture(image, *points(box))
    item.name = name
    _mark_decorative(item)
    return item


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


def chart(slide, tray_seconds, alternative):
    box = (56, 118, 552, 224)
    _mark_decorative(rect(slide, 'Plot field', box, FIELD))

    data = CategoryChartData()
    data.categories = ('Conventional bench', 'Divided tray')
    data.add_series('Packing time (seconds)', (BENCH, tray_seconds))
    frame = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, *points(box), data)
    frame.name = 'Packing-time comparison'
    _nonvisual(frame).set('descr', alternative)
    native = frame.chart
    native.has_title = True
    paragraph(native.chart_title.text_frame.paragraphs[0], 'Packing time (seconds)',
              size=MAIN, bold=True)
    native.has_legend = False

    plot = native.plots[0]
    plot.gap_width = 115
    plot.vary_by_categories = False
    for point, ink in zip(plot.series[0].points, ('627787', '29586D')):
        point.format.fill.solid()
        point.format.fill.fore_color.rgb = color(ink)
        point.format.line.fill.background()

    plot.has_data_labels = True
    labels = plot.data_labels
    labels.show_value = True
    labels.position = XL_DATA_LABEL_POSITION.OUTSIDE_END
    labels.number_format = '0" s"'
    apply_font(labels.font, size=BODY, ink=INK, bold=True)

    categories = native.category_axis
    categories.reverse_order = True  # Workbook order is also the top-to-bottom bar order.
    categories.format.line.color.rgb = color(MUTED)
    apply_font(categories.tick_labels.font, size=BODY, ink=INK, bold=False)

    axis = native.value_axis
    # The horizontal axis crosses at the bottom of the reversed category scale.
    # ValueAxis.crosses instead sets where the *category* axis crosses the values.
    axis._element.find(qn('c:crosses')).set('val', 'max')
    axis.minimum_scale = 0
    # Round each interval up to five seconds; leave at least one interval for the labels.
    step = ((max(BENCH, tray_seconds) + 19) // 20) * 5
    axis.maximum_scale = 5 * step
    axis.major_unit = step
    axis.tick_labels.number_format = '0'
    axis.major_gridlines.format.line.color.rgb = color(RULE)
    apply_font(axis.tick_labels.font, size=BODY, ink=MUTED, bold=False)
    for item in (categories, axis):
        item.major_tick_mark = XL_TICK_MARK.NONE


def make_slide(backdrop, presets, *, tray_seconds=TRAY):
    """Build a deck for a positive whole-second divided-tray time."""
    if type(tray_seconds) is not int or tray_seconds <= 0:
        raise ValueError('tray time must be a positive whole number of seconds')
    difference = abs(tray_seconds - BENCH)
    delta = f'{difference} {"second" if difference == 1 else "seconds"}'
    percent = f'{100 * difference / BENCH:.2f}'.rstrip('0').rstrip('.') + '%'
    if tray_seconds < BENCH:
        headline = f'A divided tray cut packing time by {percent}'
        time_summary = f'{delta} saved'
        percent_summary = 'less packing time'
        result = f'The tray saves {delta} ({percent} of the bench time).'
    elif tray_seconds > BENCH:
        headline = f'A divided tray took {percent} longer'
        time_summary = f'{delta} longer'
        percent_summary = 'more packing time'
        result = f'The tray takes {delta} longer ({percent} more than the bench time).'
    else:
        headline = 'The tray and bench took the same time'
        time_summary = f'{delta} apart'
        percent_summary = 'change in packing time'
        result = f'The two setups take the same time ({delta} difference, {percent}).'
    alternative = (
        f'Horizontal bars on a zero-based scale: conventional bench {BENCH} seconds; '
        f'divided tray {tray_seconds} {"second" if tray_seconds == 1 else "seconds"}. {result}'
    )
    context = f'Both setups packed the same parts. The {BENCH}-second bench time is the baseline.'

    deck = Presentation()
    deck.core_properties.title = headline
    deck.core_properties.subject = 'An editable glass-material example using fictional data'
    deck.core_properties.author = 'Glass Design'
    deck.core_properties.last_modified_by = 'Glass Design'
    deck.slide_width, deck.slide_height = points(SIZE)
    slide = deck.slides.add_slide(deck.slide_layouts[5])  # Title Only
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color('E1E6E9')
    with Image.open(backdrop) as source:
        scene = from_image(source.convert('RGB'))
    title = slide.shapes.title
    title.left, title.top, title.width, title.height = points((56, 54, 848, 55))
    text_frame(title.text_frame)
    paragraph(title.text_frame.paragraphs[0], headline, size=TITLE, bold=True)
    # Keep the title as the first content object, above the decorative backdrop.
    backdrop_shape = picture(slide, 'Clean scene', str(backdrop), (0, 0, *SIZE))
    title._element.addprevious(backdrop_shape._element)

    label(slide, 'Experiment context', (56, 29, 848, 28), 'FICTIONAL PACKING-TIME EXPERIMENT',
          bold=True, ink=MUTED)
    chart(slide, tray_seconds, alternative)

    silver, radius = pane(slide, scene, presets, 'Time difference', (634, 118, 270, 88), 'silver')
    text_frame(silver, padding=(24, 12), radius=radius)
    paragraph(silver.paragraphs[0], time_summary, size=MAIN, bold=True)

    optical, radius = pane(slide, scene, presets, 'Relative change', (634, 222, 270, 120), 'optical')
    text_frame(optical, padding=(24, 14), radius=radius)
    paragraph(optical.paragraphs[0], percent, size=TITLE, bold=True)
    paragraph(optical.add_paragraph(), percent_summary)

    label(slide, 'Interpretation heading', (56, 351, 848, 24), 'INTERPRETATION',
          bold=True, ink=MUTED)
    note, radius = pane(slide, scene, presets, 'Interpretation', (56, 378, 848, 132), 'frosted')
    text_frame(note, padding=(26, 18), radius=radius, wrap=True)
    p = note.paragraphs[0]
    paragraph(p, context)
    # Keep note styling even if an editor replaces the entire paragraph.
    level = deepcopy(p._p.get_or_add_pPr())
    level.tag = qn('a:lvl1pPr')
    note._txBody.find(qn('a:lstStyle')).append(level)
    slide.notes_slide.notes_text_frame.text = (
        f'Fictional packing-time experiment. {context} {alternative}'
    )
    return deck


def _parse_tray_seconds(value):
    try:
        seconds = int(value)
    except ValueError:
        seconds = 0
    if seconds <= 0:
        raise argparse.ArgumentTypeError('enter a positive whole number of seconds')
    return seconds


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='destination .pptx file')
    parser.add_argument('--tray-seconds', type=_parse_tray_seconds, default=TRAY,
                        help=f'divided-tray time in positive whole seconds (default: {TRAY})')
    args = parser.parse_args()
    backdrop = ROOT / 'examples' / 'light-slide-backdrop.png'
    presets = json.loads((ROOT / 'references' / 'presets.json').read_text(encoding='utf-8'))['modes']
    make_slide(backdrop, presets, tray_seconds=args.tray_seconds).save(args.output)


if __name__ == '__main__':
    main()
