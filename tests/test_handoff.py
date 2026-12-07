"""Moving the pump must not disconnect it or invalidate another pane's registered fill."""
import importlib.util
from io import BytesIO
from pathlib import Path
import sys
import unittest

if importlib.util.find_spec('pptx') is None:
    raise unittest.SkipTest('the optional python-pptx slide builder is not installed')

from pptx import Presentation
from pptx.oxml.ns import qn
from pptx.util import Pt

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from build_handoff import build, registrations


def reopen(deck):
    stream = BytesIO(); deck.save(stream); stream.seek(0)
    return Presentation(stream)


def fills(slide):
    return {s.name: slide.part.related_part(b.get(qn('r:embed'))).blob
            for s in slide.shapes for b in s._element.xpath('./p:spPr/a:blipFill/a:blip')}


class MovingPump(unittest.TestCase):
    def test_move_and_refresh(self):
        deck = reopen(build()); slide = deck.slides[0]
        self.assertEqual(registrations(deck), [])
        nodes = {s.name: s for s in slide.shapes}
        before = fills(slide)
        nodes['Pump'].left += Pt(36); nodes['Pump'].top -= Pt(25)
        self.assertEqual(registrations(deck), ['Pump'])
        self.assertEqual(registrations(deck, repair=True), ['Pump'])
        deck = reopen(deck); slide = deck.slides[0]; after = fills(slide)
        self.assertEqual({k for k in before if before[k] != after[k]}, {'Pump'})
        self.assertEqual(registrations(deck), [])
        nodes = {s.name: s for s in slide.shapes}
        for edge, start, end in [('Dry soil signal', 'Soil probe', 'Controller'),
                                 ('Water present signal', 'Tank float', 'Controller'),
                                 ('Enable pump', 'Controller', 'Pump'),
                                 ('Water to roots', 'Pump', 'Root zone'),
                                 ('Moisture feedback', 'Root zone', 'Soil probe')]:
            props = nodes[edge]._element.nvCxnSpPr.cNvCxnSpPr
            self.assertEqual((props.stCxn.id, props.endCxn.id), (nodes[start].shape_id, nodes[end].shape_id))
            self.assertEqual(nodes[edge]._element.xpath('./p:spPr/a:ln/a:tailEnd')[0].get('type'), 'triangle')
        self.assertEqual(nodes['Moisture feedback']._element.xpath('./p:spPr/a:ln/a:prstDash')[0].get('val'), 'dash')

    def test_text_edit_does_not_invalidate_material(self):
        deck = build()
        pump = next(s for s in deck.slides[0].shapes if s.name == 'Pump')
        pump.text_frame.paragraphs[1].runs[0].text = 'Sends water to roots'
        self.assertEqual(registrations(reopen(deck)), [])

if __name__ == '__main__':
    unittest.main()
