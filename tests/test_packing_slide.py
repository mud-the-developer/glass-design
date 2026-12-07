import importlib.util
import posixpath
import subprocess
import sys
import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
HAS_BUILDER = importlib.util.find_spec('pptx') is not None
NS = {
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'c': 'http://schemas.openxmlformats.org/drawingml/2006/chart',
    'd': 'http://schemas.microsoft.com/office/drawing/2017/decorative',
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'rel': 'http://schemas.openxmlformats.org/package/2006/relationships',
    'x': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
}


def xml(archive, name):
    return ET.fromstring(archive.read(name))


def related_part(archive, part, element):
    directory, name = posixpath.split(part)
    rels = xml(archive, f'{directory}/_rels/{name}.rels')
    rid = element.get(f'{{{NS["r"]}}}id')
    target = rels.find(f'rel:Relationship[@Id="{rid}"]', NS).get('Target')
    return posixpath.normpath(posixpath.join(directory, target))


def text(element, tag='a:t'):
    return ' '.join(node.text for node in element.findall(f'.//{tag}', NS))


class PackingSlideTests(unittest.TestCase):
    def check_packing_data(self, path, tray, headline, time_card, relative_card, result):
        with ZipFile(path) as deck:
            slide_part = 'ppt/slides/slide1.xml'
            slide = xml(deck, slide_part)
            props = [(shape, shape.find('./*/p:cNvPr', NS))
                     for shape in slide.find('.//p:spTree', NS)]
            content, decoration = [], []
            for shape, prop in props:
                if prop is None:
                    continue
                name = prop.get('name')
                marker = prop.find('a:extLst/a:ext/d:decorative', NS)
                if marker is not None:
                    self.assertEqual(marker.get('val'), '1')
                    self.assertFalse(prop.get('descr'))
                    decoration.append(name)
                else:
                    content.append((name, shape, prop))
            self.assertCountEqual(decoration, [
                'Clean scene', 'Plot field', 'Time difference shadow',
                'Relative change shadow', 'Interpretation shadow',
            ])
            title_name, title, _ = content[0]
            self.assertIsNotNone(title.find('p:nvSpPr/p:nvPr/p:ph[@type="title"]', NS))
            self.assertEqual(text(title), headline)
            self.assertEqual([name for name, _, _ in content], [
                title_name, 'Experiment context', 'Packing-time comparison',
                'Time difference', 'Relative change', 'Interpretation heading', 'Interpretation',
            ])
            for (_, card, _), value in zip(content[3:5], [time_card, relative_card]):
                self.assertIsNotNone(card.find('p:spPr/a:blipFill', NS))
                self.assertEqual(text(card), value)

            _, graphic, prop = content[2]
            alt = prop.get('descr')
            notes = text(xml(deck, 'ppt/notesSlides/notesSlide1.xml'))
            for item in (alt, notes):
                for phrase in ('bench 80 seconds', f'tray {tray} seconds', result):
                    self.assertIn(phrase, item)

            chart_part = related_part(deck, slide_part, graphic.find('.//c:chart', NS))
            chart = xml(deck, chart_part)
            plot = chart.find('.//c:plotArea', NS)
            self.assertEqual(plot.find('c:barChart/c:barDir', NS).get('val'), 'bar')
            self.assertEqual(plot.find('c:catAx/c:scaling/c:orientation', NS).get('val'), 'maxMin')
            self.assertEqual(float(plot.find('c:valAx/c:scaling/c:min', NS).get('val')), 0)
            self.assertGreaterEqual(float(plot.find('c:valAx/c:scaling/c:max', NS).get('val')),
                                    1.25 * max(80, tray))
            self.assertEqual(plot.find('c:catAx/c:crosses', NS).get('val'), 'autoZero')
            self.assertIn('seconds', text(chart.find('.//c:title', NS)))
            series, = plot.findall('c:barChart/c:ser', NS)
            values = series.find('c:val/c:numRef', NS)
            self.assertEqual(values.findtext('c:f', namespaces=NS), 'Sheet1!$B$2:$B$3')
            self.assertEqual([int(v.text) for v in values.findall('c:numCache/c:pt/c:v', NS)], [80, tray])
            categories = series.findall('c:cat/c:strRef/c:strCache/c:pt/c:v', NS)
            self.assertEqual([v.text for v in categories], ['Conventional bench', 'Divided tray'])
            workbook_part = related_part(deck, chart_part, chart.find('c:externalData', NS))
            with ZipFile(BytesIO(deck.read(workbook_part))) as workbook:
                sheet = xml(workbook, 'xl/worksheets/sheet1.xml')
                self.assertEqual([int(sheet.findtext(f'.//x:c[@r="{cell}"]/x:v', namespaces=NS))
                                  for cell in ('B2', 'B3')], [80, tray])

    def test_canonical_delivery(self):
        self.check_packing_data(ROOT / 'examples' / 'packing-study.pptx', 60,
                                'A divided tray cut packing time by 25%',
                                '20 seconds saved', '25% less packing time',
                                'The tray saves 20 seconds (25% of the bench time).')

    @unittest.skipUnless(HAS_BUILDER, 'python-pptx is the optional slide builder dependency')
    def test_rebuild_changes_chart_source_and_separate_copy_together(self):
        cases = [
            (68, 'A divided tray cut packing time by 15%', '12 seconds saved',
             '15% less packing time', 'The tray saves 12 seconds (15% of the bench time).'),
            (79, 'A divided tray cut packing time by 1.25%', '1 second saved',
             '1.25% less packing time', 'The tray saves 1 second (1.25% of the bench time).'),
            (80, 'The tray and bench took the same time', '0 seconds apart',
             '0% change in packing time', 'The two setups take the same time (0 seconds difference, 0%).'),
            (120, 'A divided tray took 50% longer', '40 seconds longer',
             '50% more packing time', 'The tray takes 40 seconds longer (50% more than the bench time).'),
        ]
        with TemporaryDirectory() as folder:
            output = Path(folder) / 'updated.pptx'
            for tray, *copy in cases:
                with self.subTest(tray=tray):
                    subprocess.run([sys.executable, str(ROOT / 'tools' / 'build_slide.py'),
                                    '--tray-seconds', str(tray), '--output', str(output)], check=True)
                    self.check_packing_data(output, tray, *copy)

    @unittest.skipUnless(HAS_BUILDER, 'python-pptx is the optional slide builder dependency')
    def test_cli_rejects_out_of_range_and_non_integer_times(self):
        with TemporaryDirectory() as folder:
            output = Path(folder) / 'invalid.pptx'
            for tray in ('0', '-1', '68.5'):
                with self.subTest(tray=tray):
                    build = subprocess.run([sys.executable, str(ROOT / 'tools' / 'build_slide.py'),
                                            '--tray-seconds', tray, '--output', str(output)],
                                            capture_output=True, text=True, check=False)
                    self.assertEqual(build.returncode, 2, build.stderr)
                    self.assertIn('enter a positive whole number of seconds', build.stderr)
                    self.assertFalse(output.exists())
