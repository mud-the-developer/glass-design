# Validation

Read this when checking a deliverable, or when changing the skill itself. Never report a visual result you did not look at: say "not rendered" and describe the intent instead.

## Check a deliverable

Render the real output, at delivery size and at the smallest intended size, and look at it.

Across Soft, Balanced and Sharp, measure primary text at **7:1**, secondary text at **4.5:1**, and essential marks, controls and boundaries at **3:1** minimum. Compare solid stroke pixels with the adjacent composite, or an identically registered export without ink. Use linearized sRGB relative luminance: `(lighter + 0.05) / (darker + 0.05)`. Test the least favorable location, including highlights and background fields. Inspect at intended size in grayscale and with display contrast reduced; repair ink, backplates and structural edges before changing the finish.

| Look for | Pass when |
|---|---|
| Content preserved | Every label, value, unit, group, arrow direction and state from the source is present and unchanged. |
| Hierarchy | The focal object is seen first; peers look alike; parents recede. |
| Material reads as itself | Matte: no hard highlight; ceramic is not white on white. Polished: one dark sweep against bright light, one light. Glassy: the scene behind is hidden (Silver), diffused (Frosted) or bent at the rim (Liquid). |
| Surface quality | No banding, dirty grain, clipped shadow or filter box; no highlight on the unlit side; no color in reflections. |
| Background | Luminance is stable behind text, charts and controls; no grain, no visible field boundary, no banding. See [backgrounds](backgrounds.md). |
| Typography | Text fits in the real font and a wider substitute; two sizes, at most three; nothing sits on a rim, reflection line or chrome face. |
| Marks stay sharp | Text, chart marks, connectors and icons are outside every filter and clip. |
| Geometry | Nothing overlaps or leaves the canvas; arrowheads land on outlines; labels clear arrowheads. |
| Editability | Text is text, shapes are shapes. Anything baked is named, with how to rebake it. |
| Export | The exported file reopens and looks the same in a second renderer or viewer. |
| Interface only | Targets about 44 px, visible focus, state shown by more than a rim, opaque fallback still usable. |

For raster glass, blur calibration and same-size comparison with a supplied target: [raster tuning](glassy-raster.md).

## Regression scenes

All content is illustrative. `tools/matter_svg.py` writes every SVG scene; `ASSIGN` in it gives the dominant and complement per scene and family.

**Controlled material test.** The [atlas](../examples/matter/atlas.png) draws the nine presets with identical geometry and lighting over the same trace, plus a Flat tile, on Diffuse Haze, so only the material changes. The [tint comparison](../examples/matter/atlas-tints.png) shows it twice: tint strength 0 (monochrome) on the left, the default 0.5 on the right.

**Background test.** The [board](../examples/matter/board.png) is one production composition, a Matte Ceramic camera, a focal Soft Polished Metal module and Silver Glass cards, rendered as `board-haze`, `board-silk`, `board-studio` and `board-haze-dark`. Judge each on material visibility, depth, contrast, interference with the information, smoothness of the fields and readability at small size.

**Production tests.** Each scene holds content, layout, palette, type and geometry fixed and changes only the materials.

| Scene | Renderer | Matte | Polished | Glassy |
|---|---|---|---|---|
| [Architecture diagram](../examples/matter/architecture.png) | SVG | Matte Ceramic, focal Soft Clay | Glossy Enamel, focal Soft Polished Metal | Silver Glass, focal Frosted Glass |
| [Technology slide](../examples/matter/slide.png) | SVG | Satin Metal module, tiles Matte Ceramic | Soft Polished Metal module, tiles Glossy Enamel | Liquid Glass module, tiles Silver Glass |
| [App interface](../examples/matter/app.png) | HTML and CSS | Matte Ceramic, switch thumbs Soft Clay | Glossy Enamel, switch thumbs Soft Polished Metal | Silver Glass, switch thumbs Frosted Glass |

Rebuild and test:

```sh
python3 tools/matter_svg.py --output-dir examples/matter --png      # atlas, architecture-*, slide-*, board-*; --png needs rsvg-convert
python3 tools/matter_svg.py --output-dir /tmp/matter --background silk --intensity .6 --contrast sharp   # override axes; boards keep their named background
python3 tools/matter_svg.py --output-dir /tmp/matter-mono --tint-strength 0   # the monochrome fallback
uv run --with pytest --with pillow --with numpy --with python-pptx python -m pytest -q tests
chromium --headless --window-size=1440,720 --screenshot=app-matte.png "file://$PWD/examples/matter/app.html?family=matte"
```

Then open the renders and apply the table above. The tests cover structure only; they cannot judge appearance.

## Results of the localized tint refinement

Recorded after the signature tints, Soft Polished Metal and the brighter four-tone Diffuse Haze. Same renderers and font as below.

**Measured**

- At tint strength 0 every color inside a material is a pure gray (R = G = B). At the default 0.5, Matte is unchanged; every added Polished color is warm (R > G > B) and every added Glassy color is cool (B > G > R), each within 56 levels of channel spread; body and shade colors are shared with the neutral render.
- With material groups removed, the board is identical at strength 0, 0.5 and 1; a caller's body color is not shifted.
- Rendered contrast, same method as below: minimum primary text **11.61:1**, secondary text **6.72:1**, connectors **6.57:1**.
- Liquid Chrome's darkest face region rose from about L* 13 to about L* 42; the Silver Glass lateral rim fell from about L* 68 to L* 52.

**Qualitative, from looking at the renders**

- Ceramic, clay and enamel read white. Polished metal reads silver, with warmth only in the broad highlight, edge highlights and floor bounce. Glass faces read neutral, with ice blue in rims, lips and inner shade.
- In grayscale and at about one third size the nine presets remain distinct by behavior: the trace is hidden by opaque materials and Silver Glass, softened by Frosted Glass, and shown and stepped by Liquid Glass.
- The haze canvas now shows a perceptible light-to-depth drift from top-left to bottom-right; label rows stay on near-base tone.
- Limits: at 1.0 the Polished highlight is clearly warm, so stay near the default unless the brief asks for it. On axonometric slabs the warm band covers much of the top face. Small Glossy Enamel tiles can read faintly cream at their lower edge. CSS approximates the SVG layers with gradients and inset shadows; it is close, not identical. The 32 px switch thumbs show only a light and a gray sweep.

## Results of the visual system refinement

Recorded after the background system, the rebuilt materials and the 2.5D objects. Renderers: librsvg 2 (`rsvg-convert`) and headless Chromium, text in Noto Sans (Inter was not installed).

**Measured**

- 11 SVG renders parse, with unique ids and no dangling references.
- With material groups removed, the three family variants of the architecture diagram are byte-identical, and so are the three slides: labels, values, positions, connectors, palette and type did not change.
- Each variant uses exactly its two assigned materials, both from its own family.
- No text, connector or arrowhead is inside a material group, filter or clip.
- Every architecture connector starts on its source outline and ends on its target outline; only the weights path is dashed.
- Slide bar lengths stay proportional to 42, 21 and 8; the slide uses two type sizes (56 and 26), the diagram two (22 and 18); no render uses more than three.
- In Noto Sans no text box leaves the canvas or overlaps another; node labels sit beside their object and touch no node; edge labels touch no node.
- With the background group removed, the board is identical under Diffuse Haze, Silk Gradient and Clean Studio and at intensity 0.3 and 1. Every background group holds only gradient-filled rectangles: no filter, no noise.
- Rendered contrast at full intensity over the 11 renders plus the board in soft and sharp, light and dark (solid ink pixels against the same render without the text or connector): minimum primary text 11.61:1 (target ≥ 7:1), secondary text 6.73:1 (≥ 4.5:1), connectors 6.51:1 (≥ 3:1) before the tint refinement; current values are above. The Flat chart outline against the old Atmospheric Depth `#D1D5DB` computed to 3.07:1; it sits on its own white plate.
- Smoothness of the 1600 × 900 board in 8-bit: along the four edges of Haze, Silk and dark Haze the largest step between neighbouring pixels is 1 level (2 at one point), and the widest band of one level is 52 to 218 px. That is the floor of an 8-bit gradient; no band edge is visible at 100% in the light theme, and the dark theme is the first place to look.
- Information contrast is separated from material contrast: modes tune connector weight, Flat chart/table borders, subtle parent hairlines and contact-shadow crispness without forcing uniform thick dark outlines onto sculpted material surfaces.
- Pictures First: every architecture node is an object with a crisp vector icon outside every material group, filter and clip.
- Interface, in Chromium (before the tint refinement, when Frosted Glass used `blur(10px)`; it is now 14 px): `?theme=dark&intensity=0.4` gives canvas ink `#F3F4F6` on the canvas and `#17191C` on surfaces; at 375 px wide no horizontal overflow; `prefers-contrast: more` drops `backdrop-filter` and the atmosphere and adds an outline; `@media print` gives a white page, dark ink and no atmosphere. No label sits on reflective metal.
- Read path for a Silver Glass diagram: `SKILL.md` (7,190 B) + `glassy.md` (9,541 B) = 16,731 B; add `backgrounds.md` (5,099 B) only when the background is being designed. Bytes divided by four is only a token estimate, not a measured model cost.
- `tools/matter_svg.py` writes the atlas and ten scenes as SVG and PNG in about 5 s on the authoring workstation.

**Qualitative, from looking at the renders**

- Against the reference target (haze ground, ceramic, metal and glass specimens, a sensor to inference to output row): the board has the same quiet low-frequency ground, one focal floating two-plate module, plain objects beside it and two type sizes. It is flatter than the reference: the camera is a tile with a lens, not a modelled body, and the metal is a painted reflection, not a traced one.
- Families are distinct at a glance without labels in the atlas, diagram, slide and interface: Matte through diffuse volume and contact shadows, Polished through one coherent reflection, Glassy through rims and what shows through.
- Soft Polished Metal and Liquid Chrome now differ in reflection as well as silhouette: one broad diagonal light against one fold that follows the form.
- Silver Glass keeps the face and outline of `examples/blocks.svg`; its rim is now wider and darker at the sides. As a thin axonometric plate it still reads close to metal.
- Frosted Glass softens the line behind it in the atlas and shows the lower plate through the upper one; where nothing lies behind it, it is as light as Matte Ceramic. Liquid Glass steps a line at the lip and displaces it in the centre.
- Glossy Enamel suits objects and controls; its softbox is small, sits at the upper left and stays small on a large interface panel.
- Grayscale and reduced-contrast (`+level 10%,90%`) versions of `architecture-glassy` and `slide-polished` keep hierarchy, group boundaries, labels, arrowheads and the dashed path legible.

**Not verified**

- PPTX, Figma, Canvas, WebGL and image-model recipes, for materials and for [backgrounds](backgrounds.md), are documented but were not rendered: no slide editor, Figma or image model was available.
- Firefox and Safari were not checked: `backdrop-filter`, mask and `color-mix()` support differ there.
- Physical paper print output and color-vision simulation (CSS `@media print` computed styles were checked in Chromium, not printed PDF pixels).
- Model time and real token counts for a run of the skill.
