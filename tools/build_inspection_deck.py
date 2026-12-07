#!/usr/bin/env python3
"""Place the lab and talk figures in a two-slide deck. The plots remain editable in their source recipe."""
import argparse
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.util import Pt

from build_slide import ROOT, SIZE, paragraph, points, text_frame


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figures', type=Path, default=ROOT / 'examples')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    deck = Presentation(); deck.slide_width, deck.slide_height = points(SIZE)
    deck.core_properties.title = 'Tile inspection: one experiment, two audiences'
    for edition, title in [('lab', 'Inspection study  /  Research meeting'),
                           ('talk', 'Inspection study  /  Short talk')]:
        path = args.figures / f'inspection-{edition}.png'
        with Image.open(path) as im:
            description = im.info['Description']
            if im.width * 9 != im.height * 16:
                raise ValueError(f'{path.name}: expected a 16:9 figure')
        slide = deck.slides.add_slide(deck.slide_layouts[5])
        head = slide.shapes.title
        head.left, head.top, head.width, head.height = points((36, 5, 890, 25))
        text_frame(head.text_frame)
        paragraph(head.text_frame.paragraphs[0], title, size=14, ink='455F67', bold=True)
        # Set width only; do not stretch the measured chart.
        chart = slide.shapes.add_picture(str(path), Pt(36), Pt(33), width=Pt(888))
        chart.name = f'Inspection {edition} figure'
        chart._element.nvPicPr.cNvPr.set('descr', description)
        slide.notes_slide.notes_text_frame.text = description
    deck.save(args.output)


if __name__ == '__main__':
    main()
