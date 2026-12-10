import re
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from tools import matter_svg as m

ROOT = Path(__file__).resolve().parents[1]
SVG = '{http://www.w3.org/2000/svg}'
PRESETS = [p for family in m.FAMILIES.values() for p in family]


def parse(svg):
    return ET.fromstring(svg)


def content(root):
    """The scene with every material surface, definition and background removed: what must not change between families."""
    root = ET.fromstring(ET.tostring(root))
    for key in ('data-background', 'data-theme', 'data-tint'):
        root.attrib.pop(key, None)
    for parent in list(root.iter()):
        for child in list(parent):
            if (child.tag == SVG + 'defs' or 'data-material' in child.attrib or 'data-background' in child.attrib
                    or child.get('id', '').startswith('surface-')):
                parent.remove(child)
    return ET.tostring(root, encoding='unicode')


def font():
    try:
        from PIL import ImageFont
        path = subprocess.run(['fc-match', '-f', '%{file}', 'Noto Sans'], capture_output=True, text=True, check=True).stdout
        return lambda size, weight: ImageFont.truetype(path, size)
    except Exception:  # no Pillow or fontconfig: the fit checks are skipped, not faked
        return None


def text_boxes(root, load):
    boxes = []
    for el in root.iter(SVG + 'text'):
        size = float(el.get('font-size'))
        # Regular-weight metrics underestimate bold; widen bold by the Noto Sans bold/regular ratio.
        width = load(size, 400).getlength(el.text) * (1.09 if int(el.get('font-weight')) >= 600 else 1)
        x, y = float(el.get('x')), float(el.get('y'))
        x -= {'start': 0, 'middle': width / 2, 'end': width}[el.get('text-anchor')]
        boxes.append((el.text, x, y - size * .76, x + width, y + size * .24))
    return boxes


def overlap(a, b):
    return a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]


class SvgTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.renders = {stem: parse(svg) for stem, svg in m.render_all().items()}

    @staticmethod
    def used(root):
        return {el.get('data-material') for el in root.iter() if el.get('data-material')}

    def test_every_render_is_well_formed_with_unique_resolved_ids(self):
        self.assertEqual(set(self.renders), {'materials', 'materials-silk', 'materials-studio', 'materials-dark', 'objects',
                                             'architecture', 'optics', 'slide'})
        for stem, root in self.renders.items():
            with self.subTest(stem):
                ids = [el.get('id') for el in root.iter() if el.get('id')]
                self.assertEqual(len(ids), len(set(ids)))
                refs = set(re.findall(r'url\(#([^)]+)\)|href="#([^"]+)"', ET.tostring(root, encoding='unicode')))
                self.assertFalse({a or b for a, b in refs} - set(ids))
        self.assertEqual(parse(m.Doc(10, 10, 'R&D', 'a < b').svg()).find(SVG + 'title').text, 'R&D')

    def test_every_preset_renders_in_both_reliefs_with_and_without_a_backdrop(self):
        for preset in PRESETS + ['flat', 'mirror-chrome']:
            for relief in m.RELIEFS:
                with self.subTest(preset, relief=relief):
                    doc = m.Doc(300, 300, 't', 'd')
                    scene = m.backdrop(doc, 'M0 150H300')
                    m.surface(doc, preset, m.Shape(50, 50, 200, 120), backdrop=scene, relief=relief)
                    m.surface(doc, preset, m.Shape(50, 50, 40, 200), relief=relief)
                    parse(doc.svg())
        with self.assertRaises(ValueError):
            m.surface(m.Doc(10, 10, 't', 'd'), 'optical-glass', m.Shape(0, 0, 5, 5))
        with self.assertRaises(ValueError):
            m.surface(m.Doc(10, 10, 't', 'd'), 'matte-ceramic', m.Shape(0, 0, 5, 5), relief='isometric')

    def test_planar_drops_the_cast_shadow_and_keeps_the_silhouette(self):
        def draw(preset, relief):
            doc = m.Doc(300, 300, 't', 'd')
            m.surface(doc, preset, m.Shape(50, 50, 200, 200), relief=relief)
            group = parse(doc.svg()).find(f'.//*[@data-material="{preset}"]')
            before = list(group).index(group.find(f'*[@data-silhouette]'))  # what is drawn under the body: shadows
            return before, group.find('*[@data-silhouette]').get('d'), len(list(group.iter()))
        for preset in PRESETS:
            with self.subTest(preset):
                (flat_under, flat_d, flat_n), (deep_under, deep_d, deep_n) = draw(preset, 'planar'), draw(preset, 'shallow')
                self.assertEqual(flat_d, deep_d)
                self.assertLessEqual(flat_under, 1)  # a contact shadow at most
                self.assertLessEqual(flat_n, deep_n)
                if preset != 'silver-glass':  # a pane casts no shadow in either treatment
                    self.assertLess(flat_under, deep_under)

    def test_transmitting_glass_samples_the_clean_scene_and_others_do_not(self):
        for preset in PRESETS:
            with self.subTest(preset):
                doc = m.Doc(300, 300, 't', 'd')
                m.surface(doc, preset, m.Shape(50, 50, 200, 200), backdrop=m.backdrop(doc, 'M0 150H300'))
                uses = [el.get('href') for el in parse(doc.svg()).iter(SVG + 'use')]
                self.assertEqual(bool(uses), preset in ('frosted-glass', 'liquid-glass'))
                self.assertTrue(all(u == '#scene' for u in uses))

    def test_every_object_draws_in_every_family_and_keeps_its_silhouette(self):
        def outlines(kind, material):
            doc = m.Doc(300, 300, 't', 'd')
            ink = m.obj(doc, kind, material, 40, 60, 200, 160, scene=m.backdrop(doc), relief='planar')
            root = parse(doc.svg())
            self.assertFalse([el for el in parse(f'<g xmlns="http://www.w3.org/2000/svg">{ink}</g>').iter() if el.get('filter')])
            return [el.get('d') for el in root.iter() if el.get('data-silhouette')]
        for kind in m.OBJECTS:
            with self.subTest(kind):
                shapes = {material: outlines(kind, material)
                          for material in ('matte-ceramic', 'soft-polished-metal', 'liquid-chrome', 'frosted-glass')}
                self.assertTrue(shapes['matte-ceramic'])
                # The material changes; the technical silhouette does not, not even in Liquid Chrome.
                self.assertEqual(len({tuple(v) for v in shapes.values()}), 1)
        with self.assertRaises(ValueError):
            m.obj(m.Doc(10, 10, 't', 'd'), 'slab', 'matte-ceramic', 0, 0, 5, 5)

    def test_information_stays_outside_every_material_effect(self):
        for stem, root in self.renders.items():
            with self.subTest(stem):
                parents = {child: parent for parent in root.iter() for child in parent}
                for el in root.iter():
                    if el.tag == SVG + 'text' or el.get('id', '').startswith('edge-') or el.get('marker-end'):
                        node = el
                        while node is not None:
                            self.assertNotIn('data-material', node.attrib)
                            self.assertIsNone(node.get('filter'))
                            self.assertIsNone(node.get('clip-path'))
                            node = parents.get(node)

    def test_reference_designs_use_different_material_compositions(self):
        family = lambda stem: [m.FAMILY[x] for x in self.used(self.renders[stem]) if x != 'flat']
        self.assertEqual(self.used(self.renders['materials']), set(PRESETS) | {'flat'})  # the controlled test shows all nine
        self.assertEqual(set(family('architecture')), set(m.FAMILIES))  # hybrid
        self.assertEqual(self.used(self.renders['slide']), {'soft-polished-metal'})  # polished-dominant
        glass = [el.get('data-material') for el in self.renders['optics'].iter() if el.get('data-material')]
        families = [m.FAMILY[x] for x in glass]
        self.assertTrue(all(families.count('glassy') > families.count(other) for other in ('matte', 'polished')))  # glassy-dominant
        self.assertEqual({'silver-glass', 'frosted-glass', 'liquid-glass'} - set(glass), set())
        # No universal shape: the diagram draws distinct objects, and at most one plain icon tile.
        kinds = [node[1] for node in m.ARCH_NODES]
        self.assertLessEqual(kinds.count('tile'), 1)
        self.assertGreaterEqual(len(set(kinds)), 7)
        # Planar by default: only the object in focus takes relief.
        reliefs = [el.get('data-relief') for el in self.renders['architecture'].iter() if el.get('data-material')]
        self.assertGreater(reliefs.count('planar'), reliefs.count('shallow'))
        self.assertEqual({kind for _, _, items in m.OBJECT_ROWS for kind, *_ in items} | {'plate', 'disc'}, set(m.OBJECTS))

    def test_architecture_keeps_labels_boxes_and_arrow_directions(self):
        root = self.renders['architecture']
        labels = [el.text for el in root.iter(SVG + 'text')]
        self.assertEqual(sorted(labels), sorted([
            'Device', 'Edge node', 'Cloud', 'Camera', 'IMU', 'Sync', 'Actuator', 'Encoder', 'Model', '8 ms per frame', 'Planner',
            'Model registry', 'Telemetry store', '30 Hz', 'features', 'detections', 'commands', 'logs', 'weights', 'model artifact']))
        self.assertEqual({el.get('font-size') for el in root.iter(SVG + 'text')}, {'22', '18'})
        boxes = {el.get('id')[5:]: tuple(map(float, el.get('data-box').split())) for el in root.iter() if el.get('id', '').startswith('node-')}
        self.assertEqual(len(boxes), 9)
        groups = [g[2:] for g in m.ARCH_GROUPS]
        for x, y, w, h in boxes.values():  # each node sits wholly inside one group
            self.assertEqual(sum(gx < x and gy < y and x + w < gx + gw and y + h < gy + gh for gx, gy, gw, gh in groups), 1)
        expected = {'camera-sync', 'imu-sync', 'sync-encoder', 'encoder-model', 'model-planner', 'planner-actuator',
                    'planner-telemetry', 'registry-model'}
        edges = {el.get('id')[5:]: el for el in root.iter() if el.get('id', '').startswith('edge-')}
        self.assertEqual(set(edges), expected)
        for ident, el in edges.items():
            with self.subTest(ident):
                source, target = ident.split('-')
                nums = [float(v) for v in re.findall(r'-?\d+\.?\d*', el.get('d'))]
                self.assertTrue(self.on_edge(boxes[source], nums[0], nums[1]))
                x, y = nums[:2]
                for axis, n in re.findall(r'([HV])(-?\d+\.?\d*)', el.get('d')):
                    if axis == 'H':
                        x = float(n)
                    else:
                        y = float(n)
                self.assertTrue(self.on_edge(boxes[target], x, y))
                self.assertTrue(any(el in list(g) and g.get('marker-end') == 'url(#arrow)' for g in root.iter()))
                self.assertEqual(el.get('stroke-dasharray') is not None, ident == 'registry-model')

    def test_contrast_modes_change_information_weight_and_never_the_materials(self):
        for stem, draw, probe in (('architecture', m.architecture, './/*[@marker-end]'), ('slide', m.slide, './/*[@id="chart"]/{*}path'),
                                  ('optics', m.optics, './/*[@marker-end]')):
            with self.subTest(stem):
                renders = {mode: parse(draw(mode)) for mode in m.MODES}
                self.assertEqual(len({tuple(el.get('data-material') for el in r.iter() if el.get('data-material')) for r in renders.values()}), 1)
                self.assertEqual(len({r.find(probe).get('stroke-width') for r in renders.values()}), 3)
                for r in renders.values():  # materials never receive a thick dark wireframe outline
                    for g in r.iter():
                        if g.get('data-material') and g.get('data-material') != 'flat':
                            for p in g.findall(SVG + 'path'):
                                if p.get('stroke-width') and p.get('stroke') in (m.EDGE, m.MUTED, m.INK):
                                    self.assertLess(float(p.get('stroke-width')), 2.0, g.get('data-material'))

    @staticmethod
    def on_edge(box, px, py):
        x, y, w, h = box
        return (px in (x, x + w) and y <= py <= y + h) or (py in (y, y + h) and x <= px <= x + w)

    def test_slide_keeps_values_and_flat_bar_lengths(self):
        root = self.renders['slide']
        labels = [el.text for el in root.iter(SVG + 'text')]
        for value in ('8 ms', '30 Hz', '4 W', 'Cloud round trip', 'Edge CPU', 'Edge NPU', '42', '21', '8'):
            self.assertIn(value, labels)
        chart = next(el for el in root.iter() if el.get('id') == 'chart')
        bars = [float(el.get('width')) for el in chart.iter(SVG + 'rect')]
        self.assertEqual([w / bars[-1] for w in bars], [42 / 8, 21 / 8, 1])  # lengths stay proportional to the values
        self.assertFalse([el for el in chart.iter() if el.get('filter') or (el.get('fill') or '').startswith('url(')])  # flat marks
        self.assertEqual({el.get('font-size') for el in root.iter(SVG + 'text')}, {'200', '56', '26'})

    def test_optics_rays_are_scenery_and_the_handoff_is_a_connector(self):
        root = self.renders['optics']
        scene = root.find('.//*[@id="scene"]')
        self.assertEqual(len(re.findall('M', scene.find(SVG + 'path').get('d'))), 5)  # five rays, drawn under the glass
        for part, samples in (('lens', True), ('filter', True), ('sensor', False), ('aperture', False)):
            self.assertEqual(bool(list(root.find(f'.//*[@id="surface-{part}"]').iter(SVG + 'use'))), samples, part)
        edge = root.find('.//*[@id="edge-sensor-processor"]')
        self.assertTrue(any(edge in list(g) and g.get('marker-end') == 'url(#arrow)' for g in root.iter()))
        self.assertEqual({el.get('font-size') for el in root.iter(SVG + 'text')}, {'22', '18'})

    def test_text_fits_the_canvas_and_does_not_collide(self):
        load = font()
        if load is None:
            self.skipTest('needs Pillow and fontconfig with Noto Sans')
        for stem, root in self.renders.items():
            with self.subTest(stem):
                _, _, width, height = map(float, root.get('viewBox').split())
                boxes = text_boxes(root, load)
                for box in boxes:
                    self.assertTrue(0 <= box[1] and box[3] <= width and 0 <= box[2] and box[4] <= height, box)
                for i, a in enumerate(boxes):
                    for b in boxes[i + 1:]:
                        self.assertFalse(overlap(a, b), (a, b))
        root = self.renders['architecture']
        nodes = {el.get('id'): tuple(map(float, el.get('data-box').split())) for el in root.iter() if el.get('id', '').startswith('node-')}
        for box in text_boxes(root, load):  # labels sit beside objects, never on them
            if box[0] not in ('Device', 'Edge node', 'Cloud'):
                for x, y, w, h in nodes.values():
                    self.assertFalse(overlap(box, (None, x, y, x + w, y + h)), box)

    def test_background_mode_theme_and_intensity_change_nothing_but_the_atmosphere(self):
        base = content(self.renders['materials'])
        for mode in ('silk', 'studio'):
            self.assertEqual(content(self.renders[f'materials-{mode}']), base)
        self.assertEqual(content(parse(m.materials(intensity=0.3))), base)
        self.assertNotEqual(m.materials(intensity=0.3), m.materials())
        self.assertEqual(m.materials(intensity=9), m.materials())  # clamped to 1
        with self.assertRaises(ValueError):
            m.materials(background='grain')
        for stem, root in self.renders.items():
            grounds = [el for el in root.iter() if el.tag == SVG + 'g' and 'data-background' in el.attrib]
            with self.subTest(stem):
                self.assertEqual(len(grounds), 1)
                # Atmosphere is gradients only: no noise, no filter, and only fills that resolve.
                self.assertFalse([el for el in grounds[0].iter() if el.tag != SVG + 'g' and (el.tag != SVG + 'rect' or el.get('filter'))])
                self.assertLessEqual(len({el.get('font-size') for el in root.iter(SVG + 'text')}), 3)
        # The canvas is neutral, so the warm and the cool family stay visible against it.
        for tone in (m.ATMO_HI, m.ATMO_BASE, m.ATMO_HAZE, m.ATMO_DEPTH, *(m.DARK[k] for k in ('hi', 'base', 'haze', 'depth'))):
            rgb = [int(tone[i:i + 2], 16) for i in (1, 3, 5)]
            self.assertLessEqual(max(rgb) - min(rgb), 4, tone)
        # The canvas theme moves canvas ink; material faces stay light, so ink on a surface does not move.
        dark, light = self.renders['materials-dark'], self.renders['materials']
        self.assertEqual(dark.get('data-theme'), 'dark')
        self.assertEqual({el.get('fill') for el in dark.iter(SVG + 'text')}, {m.DARK['ink'], m.DARK['muted']})
        self.assertEqual({el.get('fill') for el in light.iter(SVG + 'text')}, {m.LIGHT['ink'], m.LIGHT['muted']})

    def test_each_family_has_its_colour_and_strength_zero_is_monochrome(self):
        def colours(material, strength, **kw):
            doc = m.Doc(200, 200, 't', 'd', background='studio', tint_strength=strength)
            m.plate(doc, material, m.Shape(20, 20, 160, 140), 12)
            m.surface(doc, material, m.Shape(20, 20, 160, 140), **kw)
            m.surface(doc, material, m.Shape(20, 20, 28, 28), relief='planar', **kw)
            m.pip(doc, m.FAMILY[material], 100, 100, 6)
            markup = ''.join(doc.defs + doc.body)
            return {tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in re.findall('#[0-9A-F]{6}', markup)}

        rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
        spread = lambda c: max(c) - min(c)
        for material, family in m.FAMILY.items():
            with self.subTest(material):
                self.assertFalse([c for c in colours(material, 0) if spread(c)])  # the monochrome fallback is pure grey
                full = colours(material, 1)
                tinted = [c for c in full if spread(c) > 4]
                warm = [c for c in full if c[0] - c[2] > 4]
                if family == 'matte':  # white: nearly neutral everywhere, and light
                    self.assertLessEqual(max(map(spread, full)), 12)
                    self.assertIn(rgb(m.PALETTE['matte']['body']), colours('matte-ceramic', 1))
                elif family == 'polished':  # warm only where lit: every warm tone is light, every other tone is neutral
                    self.assertTrue(warm)
                    self.assertTrue(all(r >= g >= b for r, g, b in warm), warm)
                    self.assertTrue(all(g >= 0xB0 for _, g, _ in warm), warm)
                    self.assertLessEqual(max(spread(c) for c in full if c not in warm), 10)
                else:  # cool at the edges
                    self.assertTrue(tinted)
                    self.assertTrue(all(b >= g >= r for r, g, b in tinted), tinted)
        self.assertIn(rgb(m.PALETTE['polished']['warm']), colours('soft-polished-metal', 1))
        self.assertIn(rgb(m.PALETTE['glassy']['deep']), colours('silver-glass', 1))
        # Strength keeps luminance; it is clamped; a caller's body colour is never shifted.
        for palette in m.PALETTE.values():
            for colour in palette.values():
                grey = rgb(m.toned(colour, 0))
                self.assertEqual(len(set(grey)), 1)
                r, g, b = rgb(colour)
                self.assertAlmostEqual(grey[0], .2126 * r + .7152 * g + .0722 * b, delta=.51)
                self.assertEqual(m.toned(colour, 1), colour)
        self.assertEqual([c for c in colours('glossy-enamel', 0, tint='#3366CC') if spread(c)], [(0x33, 0x66, 0xCC)])
        self.assertEqual(m.materials(tint_strength=9), m.materials(tint_strength=1))
        self.assertEqual(content(parse(m.materials(tint_strength=0))), content(self.renders['materials']))
        self.assertNotEqual(*(re.sub(r' data-tint="[^"]*"', '', m.materials(tint_strength=s)) for s in (0, 1)))


def slug(heading):
    return re.sub(r'\s', '-', re.sub(r'[^\w\s-]', '', heading.strip().lower()))


class DocTests(unittest.TestCase):
    def check_links(self, path):
        text = path.read_text(encoding='utf-8')
        for target in re.findall(r'\]\(([^)\s]+)\)', text):
            if re.match(r'https?:', target):
                continue
            file, _, fragment = target.partition('#')
            linked = (path.parent / file).resolve() if file else path
            with self.subTest(source=path.name, target=target):
                self.assertTrue(linked.exists(), linked)
                if fragment:
                    headings = re.findall(r'^#+\s+(.*)$', linked.read_text(encoding='utf-8'), re.M)
                    self.assertIn(fragment, [slug(h) for h in headings])

    def test_links_and_fragments_resolve(self):
        for path in [ROOT / 'SKILL.md', ROOT / 'README.md', *sorted((ROOT / 'references').glob('*.md'))]:
            self.check_links(path)

    def test_entry_names_every_preset_and_reference(self):
        skill = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        self.assertRegex(skill, r'(?m)^name: matter-design$')
        for preset in PRESETS:
            self.assertIn(preset.replace('-', ' ').title(), skill)
        for name in ('matte', 'polished', 'glassy', 'backgrounds', 'composition', 'palettes', 'validation'):
            self.assertIn(f'(references/{name}.md)', skill)
            self.assertTrue((ROOT / 'references' / f'{name}.md').exists())

    def test_legacy_entry_resolves_when_installed_as_a_sibling(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'matter-design').mkdir()
            shutil.copy(ROOT / 'SKILL.md', root / 'matter-design')
            shutil.copytree(ROOT / 'compat' / 'glass-design', root / 'glass-design')
            shim = root / 'glass-design' / 'SKILL.md'
            self.check_links(shim)
            text = shim.read_text(encoding='utf-8')
            self.assertRegex(text, r'(?m)^name: glass-design$')
            self.assertIn('dominant material is **Silver Glass**', text)
            self.assertIn('Optical Glass is Liquid Glass', text)
            self.assertLess(len(text), 1500)  # an entry, not a second skill
        # The new skill does not inherit the legacy default: no material is the default there.
        self.assertNotRegex((ROOT / 'SKILL.md').read_text(encoding='utf-8'),
                            r'(?i)(default|dominant) material is|silver glass[^.\n]*default|default[^.\n]*silver glass')

    def test_legacy_upgrade_replaces_existing_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skills = root / 'skills'
            (skills / 'matter-design').mkdir(parents=True)
            shutil.copy(ROOT / 'SKILL.md', skills / 'matter-design')
            old = skills / 'glass-design'
            old.mkdir(parents=True)
            (old / 'SKILL.md').write_text('---\nname: glass-design\n---\nold\n', encoding='utf-8')
            backup = root / 'backup'
            backup.mkdir()
            shutil.move(str(old), str(backup / 'glass-design'))
            shutil.copytree(ROOT / 'compat' / 'glass-design', old)
            self.check_links(old / 'SKILL.md')
            self.assertIn('compatibility entry', (old / 'SKILL.md').read_text(encoding='utf-8'))
            self.assertFalse((old / 'glass-design').exists())

    def test_frontmatter_and_agent_yaml_parse(self):
        try:
            import yaml
        except ImportError:
            self.skipTest('needs PyYAML')
        for path, key in ((ROOT / 'SKILL.md', 'name'), (ROOT / 'compat' / 'glass-design' / 'SKILL.md', 'name'),
                          (ROOT / 'agents' / 'openai.yaml', 'interface')):
            text = path.read_text(encoding='utf-8')
            data = yaml.safe_load(text.split('---')[1] if path.suffix == '.md' else text)
            self.assertIn(key, data, path)

    def test_palette_tokens_match_across_code_css_and_docs(self):
        tokens = (m.ATMO_HI, m.ATMO_BASE, m.ATMO_HAZE, m.ATMO_DEPTH, m.SURFACE, m.SURFACE_2, m.HAIR, m.EDGE, m.MUTED, m.INK,
                  *m.DARK.values(), *(c for palette in m.PALETTE.values() for c in palette.values()))
        code = (ROOT / 'tools' / 'matter_svg.py').read_text(encoding='utf-8').upper()
        css = (ROOT / 'assets' / 'matter.css').read_text(encoding='utf-8').upper()
        docs = (ROOT / 'references' / 'palettes.md').read_text(encoding='utf-8').upper()
        for hex_val in tokens:
            self.assertIn(hex_val, code)
            self.assertIn(hex_val, docs)
            css_val = '#FFF' if hex_val == '#FFFFFF' else hex_val
            self.assertTrue(hex_val in css or css_val in css, hex_val)
        for palette in m.PALETTE.values():  # the stylesheet mixes each material colour with the grey the renderer uses
            for colour in palette.values():
                self.assertIn(m.toned(colour, 0), css, colour)

    def test_stylesheet_covers_every_preset_and_the_interface_is_a_planar_hybrid(self):
        css = (ROOT / 'assets' / 'matter.css').read_text(encoding='utf-8')
        for preset in PRESETS + ['flat']:
            self.assertIn(f'.m-{preset}', css)
        app = (ROOT / 'examples' / 'matter' / 'app.html').read_text(encoding='utf-8')
        used = set(re.findall(r'class="[^"]*\bm m-([a-z-]+)', app))
        self.assertLessEqual(used, set(PRESETS))
        self.assertEqual({m.FAMILY[p] for p in used}, set(m.FAMILIES))  # one interface, materials by role
        self.assertIn('<html lang="en" data-relief="planar">', app)
        for part in ('chart', 'devices'):  # data stays flat: no material on the chart or the table
            self.assertNotRegex(re.search(rf'<section class="{part}".*?</section>', app, re.S)[0], r'[" ]m-[a-z]')
        test = (ROOT / 'examples' / 'matter' / 'materials.html').read_text(encoding='utf-8')
        for preset in PRESETS:
            self.assertIn(f"'{preset}'", test)
        for token in ('[data-relief="planar"]', '[data-relief="shallow"]', '--m-tint-strength: 1;', '[data-contrast="soft"]', '[data-contrast="balanced"]', '[data-contrast="sharp"]',
                      '@media (prefers-contrast: more)', '@media print',
                      '[data-matter-effects="opaque"] .m-liquid-glass::before'):
            self.assertIn(token, css)


if __name__ == '__main__':
    unittest.main()
