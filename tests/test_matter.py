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
SCENES = {'architecture': m.architecture, 'slide': m.slide}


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

    def test_every_render_is_well_formed_with_unique_resolved_ids(self):
        self.assertEqual(len(self.renders), 11)
        for stem, root in self.renders.items():
            with self.subTest(stem):
                ids = [el.get('id') for el in root.iter() if el.get('id')]
                self.assertEqual(len(ids), len(set(ids)))
                refs = set(re.findall(r'url\(#([^)]+)\)|href="#([^"]+)"', ET.tostring(root, encoding='unicode')))
                self.assertFalse({a or b for a, b in refs} - set(ids))

    def test_every_preset_renders_with_and_without_a_backdrop(self):
        for preset in PRESETS + ['flat']:
            with self.subTest(preset):
                doc = m.Doc(300, 300, 't', 'd')
                scene = m.backdrop(doc, 'M0 150H300')
                m.surface(doc, preset, m.Shape(50, 50, 200, 120), backdrop=scene)
                m.surface(doc, preset, m.Shape(50, 50, 40, 200))
                parse(doc.svg())
        with self.assertRaises(ValueError):
            m.surface(m.Doc(10, 10, 't', 'd'), 'optical-glass', m.Shape(0, 0, 5, 5))

    def test_transmitting_glass_samples_the_clean_scene_and_others_do_not(self):
        for preset in PRESETS:
            with self.subTest(preset):
                doc = m.Doc(300, 300, 't', 'd')
                m.surface(doc, preset, m.Shape(50, 50, 200, 200), backdrop=m.backdrop(doc, 'M0 150H300'))
                uses = [el.get('href') for el in parse(doc.svg()).iter(SVG + 'use')]
                self.assertEqual(bool(uses), preset in ('frosted-glass', 'liquid-glass'))
                self.assertTrue(all(u == '#scene' for u in uses))

    def test_families_differ_only_in_material(self):
        for scene, draw in SCENES.items():
            with self.subTest(scene):
                kept = {family: content(self.renders[f'{scene}-{family}']) for family in m.FAMILIES}
                self.assertEqual(kept['matte'], kept['polished'])
                self.assertEqual(kept['matte'], kept['glassy'])
                used = {family: {el.get('data-material') for el in self.renders[f'{scene}-{family}'].iter() if el.get('data-material')}
                        for family in m.FAMILIES}
                for family, materials in used.items():
                    self.assertEqual(materials, set(m.ASSIGN[scene][family]))  # one dominant, one complement
                    self.assertLessEqual(materials, set(m.FAMILIES[family]))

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

    def test_architecture_keeps_labels_boxes_and_arrow_directions(self):
        root = self.renders['architecture-matte']
        labels = [el.text for el in root.iter(SVG + 'text')]
        self.assertEqual(sorted(labels), sorted([
            'Device', 'Edge node', 'Cloud', 'Camera', 'IMU', 'Sync', 'Actuator', 'Encoder', 'Model', '8 ms per frame', 'Planner',
            'Model registry', 'Telemetry store', '30 Hz', 'features', 'detections', 'commands', 'logs', 'weights', 'model artifact']))
        self.assertEqual({el.get('font-size') for el in root.iter(SVG + 'text')}, {'22', '18'})
        boxes = {el.get('id')[5:]: tuple(map(float, el.get('data-box').split())) for el in root.iter() if el.get('id', '').startswith('node-')}
        self.assertEqual(len(boxes), 9)
        for el in root.iter():
            if el.get('id', '').startswith('node-'):
                # Pictures First: every architecture node carries a crisp vector icon group alongside its label.
                self.assertIsNotNone(el.find(SVG + 'g'), el.get('id'))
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

    def test_material_changes_preserve_slide_silhouette_and_metadata(self):
        for mode in m.MODES:
            outlines = [parse(m.slide(family, mode)).find('.//*[@data-material]/*[@data-silhouette]').get('d') for family in m.FAMILIES]
            self.assertEqual(len(set(outlines)), 1)
        self.assertEqual(parse(m.Doc(10, 10, 'R&D', 'a < b').svg()).find(SVG + 'title').text, 'R&D')

    def test_contrast_modes_are_independent_of_material_family(self):
        for scene, draw in SCENES.items():
            for family in m.FAMILIES:
                renders = {mode: parse(draw(family, mode)) for mode in m.MODES}
                # Information contrast (connector / chart stroke width) varies by mode without changing material assignments.
                mats = {tuple(el.get('data-material') for el in r.iter() if el.get('data-material')) for r in renders.values()}
                self.assertEqual(len(mats), 1, (scene, family))
                if scene == 'architecture':
                    conn_ws = {r.find('.//*[@marker-end]').get('stroke-width') for r in renders.values()}
                    self.assertEqual(len(conn_ws), 3, (scene, family))
                else:
                    chart_ws = {r.find('.//*[@id="chart"]/*').get('stroke-width') for r in renders.values()}
                    self.assertEqual(len(chart_ws), 3, (scene, family))
                # Sculpted materials never receive a uniform thick (>= 2px) dark wireframe outline.
                for r in renders.values():
                    for g in r.iter():
                        if g.get('data-material') and g.get('data-material') != 'flat':
                            for p in g.findall(SVG + 'path'):
                                sw = p.get('stroke-width')
                                if sw and p.get('stroke') in (m.EDGE, m.MUTED, m.INK):
                                    self.assertLess(float(sw), 2.0, (scene, family, g.get('data-material')))
            for mode in m.MODES:
                kept = {content(parse(draw(family, mode))) for family in m.FAMILIES}
                self.assertEqual(len(kept), 1, (scene, mode))


    @staticmethod
    def on_edge(box, px, py):
        x, y, w, h = box
        return (px in (x, x + w) and y <= py <= y + h) or (py in (y, y + h) and x <= px <= x + w)

    def test_slide_keeps_values_and_bar_lengths(self):
        root = self.renders['slide-glassy']
        labels = [el.text for el in root.iter(SVG + 'text')]
        for value in ('Edge inference in 8 ms', '8 ms', '30 Hz', '4 W', 'Cloud round trip', 'Edge CPU', 'Edge NPU', '42', '21', '8'):
            self.assertIn(value, labels)
        chart = next(el for el in root.iter() if el.get('id') == 'chart')
        bars = [float(el.get('width')) for el in chart.iter(SVG + 'rect')][1:]
        self.assertEqual([w / bars[-1] for w in bars], [42 / 8, 21 / 8, 1])  # lengths stay proportional to the values
        sizes = {el.get('font-size') for el in root.iter(SVG + 'text')}
        self.assertEqual(sizes, {'56', '26'})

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
        root = self.renders['architecture-matte']
        nodes = {el.get('id'): tuple(map(float, el.get('data-box').split())) for el in root.iter() if el.get('id', '').startswith('node-')}
        for el in root.iter():
            if el.get('id') in nodes:  # node labels sit beside the object, never on it or on a neighbour
                for box in text_boxes(el, load):
                    for x, y, w, h in nodes.values():
                        self.assertFalse(overlap(box, (None, x, y, x + w, y + h)), box)
        loose = [b for b in text_boxes(root, load) if b[0] in ('30 Hz', 'features', 'detections', 'commands', 'logs', 'weights')]
        for box in loose:  # edge labels stay off every node
            for x, y, w, h in nodes.values():
                self.assertFalse(overlap(box, (None, x, y, x + w, y + h)), box)

    def test_background_mode_theme_and_intensity_change_nothing_but_the_atmosphere(self):
        base = content(self.renders['board-haze'])
        for mode in ('silk', 'studio'):
            self.assertEqual(content(self.renders[f'board-{mode}']), base)
        self.assertEqual(content(parse(m.board('haze', intensity=0.3))), base)
        self.assertNotEqual(m.board('haze', intensity=0.3), m.board('haze'))
        self.assertEqual(m.board('haze', intensity=9), m.board('haze'))  # clamped to 1
        with self.assertRaises(ValueError):
            m.board('grain')
        for stem, root in self.renders.items():
            grounds = [el for el in root.iter() if el.tag == SVG + 'g' and 'data-background' in el.attrib]
            with self.subTest(stem):
                self.assertEqual(len(grounds), 1)
                # Atmosphere is gradients only: no noise, no filter, and only fills that resolve.
                self.assertFalse([el for el in grounds[0].iter() if el.tag != SVG + 'g' and (el.tag != SVG + 'rect' or el.get('filter'))])
                self.assertLessEqual(len({el.get('font-size') for el in root.iter(SVG + 'text')}), 3)
        # The canvas theme moves canvas ink; material faces stay light, so ink on a surface does not move.
        dark, light = self.renders['board-haze-dark'], self.renders['board-haze']
        self.assertEqual(dark.get('data-theme'), 'dark')
        self.assertEqual({el.get('fill') for el in dark.iter(SVG + 'text')}, {m.DARK['ink'], m.DARK['muted']})
        self.assertEqual({el.get('fill') for el in light.iter(SVG + 'text')}, {m.LIGHT['ink'], m.LIGHT['muted']})

    def test_tint_lives_in_light_and_optics_and_strength_zero_is_monochrome(self):
        def colours(material, strength, **kw):
            doc = m.Doc(200, 200, 't', 'd', background='studio', tint_strength=strength)
            m.plate(doc, material, m.Shape(20, 20, 160, 140), 12)
            m.surface(doc, material, m.Shape(20, 20, 160, 140), **kw)
            markup = ''.join(doc.defs + doc.body)
            self.assertNotIn('~', markup)
            # The body: the silhouette fill, or the stops of the gradient it points to.
            body = re.search(r'data-silhouette="1" d="[^"]*" fill="([^"]*)"', markup)[1]
            if body.startswith('url('):
                body = re.search(rf'<linearGradient id="{body[5:-1]}"[^>]*>(.*?)</linearGradient>', markup)[1]
            bodies[material, strength] = body
            return {tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in re.findall('#[0-9A-F]{6}', markup)}

        bodies = {}

        for material, family in m.FAMILY.items():
            with self.subTest(material):
                neutral, default = colours(material, 0), colours(material, m.TINT_STRENGTH)
                self.assertFalse([c for c in neutral if len(set(c)) > 1])  # the monochrome fallback is pure grey
                added = default - neutral
                if family == 'matte':
                    self.assertFalse(added)
                    continue
                self.assertTrue(added)
                colours(material, 1)
                self.assertEqual(bodies[material, 1], bodies[material, 0])  # the body is never recoloured
                for r, g, b in added:
                    self.assertTrue(r > g > b if family == 'polished' else b > g > r, (r, g, b))
                    self.assertLessEqual(max(r, g, b) - min(r, g, b), 56)  # restrained at the default
        # Same lightness, no clipped channel, clamped strength; a caller's body colour is never touched.
        for family in m.TINTS:
            for grey in ('#000000', '#7C7C7C', '#FFFFFF'):
                out = [int(m.tinted(grey, family, 1)[i:i + 2], 16) for i in (1, 3, 5)]
                self.assertLessEqual(max(out), 255)
                if grey != '#FFFFFF':  # white cannot keep its lightness once a channel must drop
                    self.assertAlmostEqual(.2126 * out[0] + .7152 * out[1] + .0722 * out[2], int(grey[1:3], 16), delta=1.5)
        self.assertEqual(m.tinted('#7C7C7C', 'matte', 1), '#7C7C7C')
        self.assertIn((0x33, 0x66, 0xCC), colours('glossy-enamel', 1, tint='#3366CC'))
        self.assertEqual(m.board(tint_strength=9), m.board(tint_strength=1))
        self.assertEqual(content(parse(m.board(tint_strength=0))), content(self.renders['board-haze']))
        self.assertNotEqual(*(re.sub(r' data-tint="[^"]*"', '', m.board(tint_strength=s)) for s in (0, .5)))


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
        # The new skill does not inherit the legacy default.
        self.assertIn('Matte is the foundation', (ROOT / 'SKILL.md').read_text(encoding='utf-8'))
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

    def test_neutral_palette_tokens_match_across_code_css_and_docs(self):
        tokens = ('#FAFBFC', '#F0F2F5', '#E4E8ED', '#D7DDE4', '#FFFFFF', '#F3F4F6', '#C3C8CF', '#707780', '#454A52', '#17191C')
        code = (ROOT / 'tools' / 'matter_svg.py').read_text(encoding='utf-8').upper()
        css = (ROOT / 'assets' / 'matter.css').read_text(encoding='utf-8').upper()
        docs = (ROOT / 'references' / 'palettes.md').read_text(encoding='utf-8').upper()
        for hex_val in tokens:
            self.assertIn(hex_val, code)
            self.assertIn(hex_val, docs)
            css_val = '#FFF' if hex_val == '#FFFFFF' else hex_val
            self.assertTrue(hex_val in css or css_val in css, hex_val)


    def test_stylesheet_and_interface_cover_the_same_presets(self):
        css = (ROOT / 'assets' / 'matter.css').read_text(encoding='utf-8')
        for preset in PRESETS + ['flat']:
            self.assertIn(f'.m-{preset}', css)
        app = (ROOT / 'examples' / 'matter' / 'app.html').read_text(encoding='utf-8')
        mapped = re.findall(r"(?:dominant|complement): '([a-z-]+)'", app)
        self.assertEqual(len(mapped), 6)
        self.assertLessEqual(set(mapped), set(PRESETS))
        for token in ('[data-contrast="soft"]', '[data-contrast="balanced"]', '[data-contrast="sharp"]',
                      '@media (prefers-contrast: more)', '@media print',
                      '[data-matter-effects="opaque"] .m-liquid-glass::before'):
            self.assertIn(token, css)


if __name__ == '__main__':
    unittest.main()
