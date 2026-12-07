import unittest
from dataclasses import replace
from importlib.util import find_spec
from io import BytesIO


def points(ax):
    return [tuple(xy) for marks in ax.collections for xy in marks.get_offsets().tolist()
            if None not in xy]


@unittest.skipUnless(find_spec('mudplot') and find_spec('matplotlib'), 'optional inspection renderer')
class InspectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tools import build_inspection

        cls.builder = build_inspection

    def test_both_editions_show_the_same_changed_measurements(self):
        from PIL import Image

        b = self.builder
        batch = replace(b.BATCH, minutes=(8, 13), found=(30, 34))
        lab = b.lab_figure(batch)
        self.addCleanup(b.plt.close, lab)
        talk = b.talk_figure(batch)
        self.addCleanup(b.plt.close, talk)

        self.assertCountEqual(points(lab.axes[0]), [(8, 30), (13, 34)])
        self.assertFalse(lab.axes[0].lines, 'no line implying intermediate settings')
        self.assertTrue({'+4 defects found', '+5 min per batch', '30 / 40', '34 / 40', '8 min', '13 min'}
                        <= {text.get_text() for text in lab.texts})
        self.assertIn('4 more defects found', {text.get_text() for text in talk.texts})
        self.assertIn('for 5 extra minutes', {text.get_text() for text in talk.texts})
        for axis, widths in zip(talk.axes, ((30, 34), (8, 13)), strict=True):
            self.assertEqual(axis.get_xlim()[0], 0)
            self.assertEqual([(bar.get_x(), bar.get_width()) for bar in axis.patches],
                             [(0, value) for value in widths])

        for figure in (lab, talk):
            output = BytesIO()
            b._save(figure, output, b._single_description(batch))
            with Image.open(output) as image:
                description = image.info['Description']
            self.assertIn('One pass (baseline) found 30 in 8 minutes', description)
            self.assertIn('two passes found 34 in 13 minutes', description)
            self.assertIn('4 more defects for 5 extra minutes per batch', description)
            self.assertIn('same batch of 40 known defects', description)
            self.assertIn('No estimates at other times', description)

    def test_equal_and_reversed_comparison_language_and_plot_bounds(self):
        b = self.builder
        edit_cases = (
            ((9, 9), (40, 40), 'Same defect count', 'in the same time', 'Equal time budgets',
             'Elapsed time was the same.', 'the same number of defects in the same time. Time budgets were equal.'),
            ((12, 9), (37, 36), '1 fewer defect found', 'in 3 fewer minutes', 'Unequal time budgets',
             'Elapsed time differed.', '1 fewer defect in 3 fewer minutes per batch. Time budgets differed.'),
        )
        for minutes, found, outcome, cost, budget, subtitle, description in edit_cases:
            with self.subTest(minutes=minutes, found=found):
                batch = replace(b.BATCH, minutes=minutes, found=found)
                lab = b.lab_figure(batch)
                self.addCleanup(b.plt.close, lab)
                talk = b.talk_figure(batch)
                self.addCleanup(b.plt.close, talk)
                self.assertTrue({outcome, cost, budget} <= {text.get_text() for text in talk.texts})
                self.assertTrue(any(text.get_text().endswith(subtitle) for text in lab.texts))
                self.assertIn(description, b._single_description(batch))
                ax = lab.axes[0]
                self.assertCountEqual(points(ax), list(zip(minutes, found)))
                self.assertGreater(ax.get_ylim()[1], max(found))
                if minutes[0] == minutes[1] and found[0] == found[1]:
                    self.assertEqual([text.get_text() for text in ax.texts], ['One pass and two passes'])

    def test_links_only_unique_id_matches_within_paired_panel(self):
        b = self.builder
        row = b.Observation
        paired = (row('P02', b.TWO, 27), row('P03', b.ONE, 28), row('P01', b.TWO, 33),
                  row('P04', b.ONE, 24), row('P02', b.ONE, 30), row('P03', b.TWO, 36),
                  row('P01', b.ONE, 38), row('P02', b.TWO, 29))
        independent = (row('U02', b.TWO, 25), row('U01', b.ONE, 40), row('P04', b.TWO, 34))
        fig = b.batches_figure(paired, independent)
        self.addCleanup(b.plt.close, fig)
        left, right = fig.axes
        self.assertCountEqual([sorted(map(tuple, line.get_xydata())) for line in left.lines],
                              [[(b.ONE, 38), (b.TWO, 33)], [(b.ONE, 28), (b.TWO, 36)]])
        self.assertFalse(right.lines)
        for ax, group in zip(fig.axes, (paired, independent)):
            self.assertCountEqual(points(ax), [(row.method, row.found) for row in group])
        self.assertEqual(left.get_ylim(), right.get_ylim())
        self.assertGreater(right.get_ylim()[1], b.DESIGN_KNOWN)

        description = b._batches_description(paired, independent)
        self.assertIn('P01: 38, P02: 30, P03: 28, P04: 24; two passes — P01: 33, P02: 27, P02: 29, P03: 36.',
                      description)
        self.assertIn('U01: 40; two passes — P04: 34, U02: 25.', description)
