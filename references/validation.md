# Validation

Read this when checking a deliverable, or when changing the skill itself. Never report a visual result you did not look at: say "not rendered" and describe the intent instead.

## Check a deliverable

Render the real output, at delivery size and at the smallest intended size, and look at it.

Across Soft, Balanced and Sharp, measure primary text at **7:1**, secondary text at **4.5:1**, and essential marks, controls and boundaries at **3:1** minimum. Compare solid stroke pixels with the adjacent composite, or an identically registered export without ink. Use linearized sRGB relative luminance: `(lighter + 0.05) / (darker + 0.05)`. Test the least favorable location, including highlights. Inspect at intended size in grayscale and with display contrast reduced; repair ink, backplates and structural edges before changing the finish.

| Look for | Pass when |
|---|---|
| Content preserved | Every label, value, unit, group, arrow direction and state from the source is present and unchanged. |
| Hierarchy | The focal object is seen first; peers look alike; parents recede. |
| Material reads as itself | Matte: no hard highlight. Polished: a hard horizon and one light. Glassy: the scene behind is hidden (Silver), diffused (Frosted) or bent at the rim (Liquid). |
| Surface quality | No banding, dirty grain, clipped shadow or filter box; no highlight on the unlit side; no color in reflections. |
| Typography | Text fits in the real font and a wider substitute; two sizes, at most three; nothing sits on a rim, reflection line or chrome face. |
| Marks stay sharp | Text, chart marks, connectors and icons are outside every filter and clip. |
| Geometry | Nothing overlaps or leaves the canvas; arrowheads land on outlines; labels clear arrowheads. |
| Editability | Text is text, shapes are shapes. Anything baked is named, with how to rebake it. |
| Export | The exported file reopens and looks the same in a second renderer or viewer. |
| Interface only | Targets about 44 px, visible focus, state shown by more than a rim, opaque fallback still usable. |

For raster glass, blur calibration and same-size comparison with a supplied target: [raster tuning](glassy-raster.md).

## Regression scenes

Three scenes hold content, layout, palette, type and geometry fixed and change only the materials. All content is illustrative.

| Scene | Renderer | Matte | Polished | Glassy |
|---|---|---|---|---|
| [Architecture diagram](../examples/matter/architecture.png) | SVG | Matte Ceramic, focal Soft Clay | Glossy Enamel, focal Mirror Chrome | Silver Glass, focal Frosted Glass |
| [Technology slide](../examples/matter/slide.png) | SVG | Matte Ceramic, object Satin Metal | Glossy Enamel, object Liquid Chrome | Frosted Glass, object Liquid Glass |
| [App interface](../examples/matter/app.png) | HTML and CSS | Matte Ceramic, controls Soft Clay | Glossy Enamel, controls Mirror Chrome | Frosted Glass, controls Liquid Glass |

Rebuild and test:

```sh
python3 tools/matter_svg.py --output-dir examples/matter --png      # atlas and SVG scenes; --png needs rsvg-convert
uv run --with pytest --with pillow --with numpy --with python-pptx python -m pytest -q tests
chromium --headless --window-size=1440,720 --screenshot=app-matte.png "file://$PWD/examples/matter/app.html?family=matte"
```

Then open the renders and apply the table above. The tests cover structure only; they cannot judge appearance.

## Results of the refactor

Recorded when the skill became Matter Design. Renderers: librsvg 2 (`rsvg-convert`) and headless Chromium, text in Noto Sans (Inter was not installed).

**Measured**

- 7 SVG renders parse, with unique ids and no dangling references.
- With material groups removed, the three family variants of the architecture diagram are byte-identical, and so are the three slides: labels, values, positions, connectors, palette and type did not change.
- Each variant uses exactly its two assigned materials, both from its own family.
- No text, connector or arrowhead is inside a material group, filter or clip.
- Every architecture connector starts on its source outline and ends on its target outline; only the weights path is dashed.
- Slide bar lengths stay proportional to 42, 21 and 8; the slide uses two type sizes (56 and 26), the diagram two (24 and 18).
- In Noto Sans no text box leaves the canvas or overlaps another; node labels keep 12 units of margin; edge labels touch no node.
- Rendered contrast across all 3 modes × 3 families × 3 scenes (27 PNGs, solid ink vs composited background): minimum primary text **12.66:1** (target ≥ 7:1), secondary text **6.55:1** (≥ 4.5:1), functional boundaries **3.62:1**, chart outline **4.46:1**, connectors **14.07:1** (≥ 3:1).
- Interface, in Chromium: at 1365 × 768 the same text and control rectangles in all three families, buttons 48 px high, switch target 64 × 44 px, switch click toggles `checked` and On/Off, `backdrop-filter` is `blur(12px)` on Frosted Glass and `none` on Matte; at 375 × 740 no horizontal overflow and range slider responds to `ArrowRight`; `prefers-contrast: more` drops `backdrop-filter` and applies Sharp outline (`#454A52`, 3 px); `data-matter-effects="opaque"` drops both `backdrop-filter` and `.m-liquid-glass::before`; `@media print` sets white canvas/surfaces with no shadow or backdrop layer.
- Representative SVG construction read path, excluding optional palettes, layout, calibration and inspection: old entry + materials + renderers = 17,873 bytes. For the new Silver diagram count `SKILL.md` (5,973 B) + `glassy.md` (7,260 B) = 13,233 B; add `composition.md` (5,367 B) for layout, `palettes.md` (3,562 B) for a new palette and this file for inspection. Bytes divided by four is only a token estimate, not a measured model cost.
- `tools/matter_svg.py` writes the atlas and six scenes as SVG and PNG in about 2 s on the authoring workstation.

**Qualitative, from looking at the renders**

- Families are distinct at a glance on the slide and in the interface. In the architecture diagram the dominant materials differ less at 68-unit node height (ceramic, enamel and Silver Glass are all quiet by design); the focal node carries most of the difference.
- Against `examples/blocks.svg` the Silver face retains the same gradient and bright horizontal/dark lateral rim. The technical contrast mode deliberately strengthens the outer functional outline; the outline is independent of the optical rim.
- Frosted Glass softens the change of light and the traces beneath it; Liquid Glass steps a trace inward at the lip. Text above both stays sharp.
- Chrome reads as chrome only above roughly 40 px; the 30 px mirror thumbs on the interface switches sit below that limit and read as small metallic discs.
- librsvg and Chromium renders of `atlas`, `slide-glassy` and `slide-polished` match by eye side by side.
- Grayscale and reduced-contrast (`+level 10%,90%`) inspection of `architecture-glassy` keeps hierarchy, group boundaries, labels, arrowheads and the dashed path legible.

**Not verified**

- PPTX, Figma, Canvas, WebGL and image-model recipes are written from the SVG and CSS constructions and were not rendered: no slide editor, Figma or image model was available.
- Firefox and Safari rendering of `matter.css`; `backdrop-filter` and mask support differ there.
- Physical paper print output and color-vision simulation (CSS `@media print` computed styles were checked in Chromium, not printed PDF pixels).
- Model time and real token counts for a run of the skill.
