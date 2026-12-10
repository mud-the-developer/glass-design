# Validation

Read this when checking a deliverable, or when changing the skill itself. Never report a visual result you did not look at: say "not rendered" and describe the intent instead.

## Check a deliverable

Render the real output and look at it at delivery size, at about one third of that size, and at the size of its smallest component.

Measure primary text at **7:1**, secondary text at **4.5:1**, and essential marks, controls and functional boundaries at **3:1** minimum. Compare solid stroke pixels with the adjacent composite, or an identically registered export without ink. Use linearized sRGB relative luminance: `(lighter + 0.05) / (darker + 0.05)`. Test the least favorable location, including highlights and background fields.

| Look for | Pass when |
|---|---|
| Content preserved | Every label, value, unit, group, arrow direction and state from the source is present and unchanged. |
| Hierarchy | The focal object is seen first; parents recede; information is read before material. |
| Family identity | With labels covered, Matte reads white, Polished reads warm silver, Glassy reads ice blue, at full size and at small component size. |
| Material behavior | In grayscale each family is still itself: matte shows only soft shade, polished one crisp reflection edge, glass its cool-dark lateral rims; Frosted diffuses and Liquid bends the scene. |
| Color placement | No uniform overlay. Polished shade is neutral, not brown; glass centres are near neutral, not blue; matte is white, not gray. |
| Form | No depth without a reason. No stacked block or other shape repeated as a default. Most objects are Planar. |
| Purposeful material | Each material can be explained by the object's role. Data, text and connectors carry none. |
| Background | Neutral; luminance stable behind information; no grain, visible field boundary or banding. See [backgrounds](backgrounds.md). |
| Typography | Text fits in the real font and a wider substitute; two sizes, at most three; nothing sits on a rim, reflection or refraction. |
| Geometry | Nothing overlaps or leaves the canvas; arrowheads land on outlines; labels clear arrowheads. |
| Editability | Text is text, shapes are shapes. Anything baked is named, with how to rebake it. |
| Interface only | Targets about 44 px, visible focus, state shown by more than a rim, opaque fallback still usable. |

For raster glass, blur calibration and same-size comparison with a supplied target: [raster tuning](glassy-raster.md).

## Reference set

All content is illustrative. Controlled tests hold layout fixed so materials can be compared; production designs each solve a different job and share no layout.

| Reference | Kind | Shows |
|---|---|---|
| [Material board](../examples/matter/materials.png) | Controlled test, SVG | Nine presets on identical geometry over one trace, each with a 44 px and a 28 px planar specimen; Flat |
| [Monochrome and color](../examples/matter/materials-tints.png) | Controlled test | The board at tint strength 0 (left) and 1 (right) |
| [Backgrounds](../examples/matter/backgrounds.png) | Controlled test | The board on Diffuse Haze, Silk Gradient, Clean Studio and dark Haze |
| [CSS materials](../examples/matter/materials-css.png) | Controlled test, HTML | Every preset in Shallow Relief, Planar and two control sizes ([page](../examples/matter/materials.html)) |
| [Object library](../examples/matter/objects.png) | Controlled test, SVG | Planar and Shallow Relief semantic objects, one object in several materials, one Spatial stack |
| [Architecture diagram](../examples/matter/architecture.png) | Production, hybrid | Porcelain device parts, one polished processor in focus, glass cloud services; planar except the focus |
| [Editorial slide](../examples/matter/slide.png) | Production, polished-dominant | One number, one polished object, one flat chart |
| [Imaging path](../examples/matter/optics.png) | Production, glassy-dominant | Silver, Liquid and Frosted Glass each doing to the rays what its name says: stop, bend, diffuse |
| [App interface](../examples/matter/app.png) | Production, matte-dominant, HTML | A porcelain panel, Silver Glass navigation and notice, polished and enamel controls, flat chart and table ([page](../examples/matter/app.html)) |

Rebuild and test:

```sh
python3 tools/matter_svg.py --output-dir examples/matter            # every SVG reference
python3 tools/matter_svg.py --output-dir /tmp/full --png            # needs rsvg-convert
python3 tools/matter_svg.py --output-dir /tmp/mono --png --tint-strength 0
python3 tools/matter_svg.py --output-dir /tmp/alt --background silk --intensity .6 --contrast sharp
cd examples/matter
cp /tmp/full/{materials,objects,architecture,slide,optics}.png .
magick \( /tmp/mono/materials.png -resize 1200x \) \( materials.png -resize 1200x \) +append materials-tints.png
magick montage /tmp/full/materials.png /tmp/full/materials-{silk,studio,dark}.png -tile 2x2 -geometry 960x+0+0 -depth 8 backgrounds.png
chromium --headless --hide-scrollbars --window-size=1440,720 --screenshot=app.png "file://$PWD/app.html"
chromium --headless --hide-scrollbars --window-size=1440,560 --screenshot=materials-css.png "file://$PWD/materials.html"
cd ../.. && uv run --with pytest --with pyyaml --with pillow --with numpy --with python-pptx python -m pytest -q tests
```

`app.html` and `materials.html` accept `?tint-strength=0`; `app.html` also `?contrast=`, `?background=`, `?theme=dark` and `?intensity=`. The tests cover structure only; they cannot judge appearance.

## Results of the visual system redesign

Recorded after the redesign that removed the mandatory 2.5D treatment and the stacked module, rebuilt the nine presets around porcelain white, champagne silver and ice blue, and added the semantic object library. Renderers: librsvg 2 (`rsvg-convert`) and headless Chromium; text in Noto Sans (Inter was not installed).

**Measured**

- Eight SVG renders parse, with unique ids and no dangling references. No text, connector or arrowhead is inside a material group, filter or clip.
- At tint strength 0 every color inside every material, turned edge and pip is a pure gray (R = G = B), and strength moves each color along its own luminance. At strength 1 every Matte color stays within 12 levels of channel spread; every warm Polished tone is light (green channel at least 176) and every other Polished tone is neutral within 10 levels; every tinted Glassy tone is cool. A caller's body color is not shifted.
- Planar draws no more than a contact shadow under the body and keeps the silhouette of Shallow Relief, for all nine presets. Every object kind keeps one silhouette across ceramic, polished metal, Liquid Chrome and Frosted Glass.
- The architecture diagram uses all three families and nine object kinds for nine nodes, one of them an icon tile; more of its surfaces are Planar than Shallow. The slide uses one material. The imaging path uses all three glasses and more glass than anything else.
- The four atmosphere tones, light and dark, are neutral within 4 levels of channel spread. With the background group removed, the board is identical on Haze, Silk and Studio and at intensity 0.3 and 1.
- Rendered contrast over the eight renders plus the three production SVGs in Soft, Balanced and Sharp (solid ink pixels against the same render without the ink), at the least favorable pixel: primary text **11.36:1**, secondary text **6.55:1**, connectors **3.52:1** (in the architecture diagram, where a connector meets a processor terminal), gray chart bars **3.56:1**. The Silver Glass outline is 3.92:1 on the base tone and 3.20:1 on the depth tone.
- Type sizes: architecture and imaging path 22 and 18; slide 200, 56 and 26; board 44 and 28; object library 44 and 22. In Noto Sans no text box leaves the canvas or overlaps another, and no architecture label touches a node.
- Read path for one family: `SKILL.md` (7.0 kB) plus one family file (6.1 to 8.3 kB). `tools/matter_svg.py` writes the eight renders as SVG and PNG in about 7 s on the authoring workstation.

**Qualitative, from looking at the renders**

- With labels covered, the three columns of the board read as white, warm silver and ice blue at full size and at one third. The 44 px and 28 px specimens keep the same reading: white, a warm half over a silver band, a pale pane with cool sides. Glossy Enamel is the quietest member of its family: a pale body with a white corner highlight and a champagne bounce.
- In grayscale the metals, Silver Glass and Liquid Glass stay distinct: a horizon with a specular line, dark lateral rims, a thick lit lip. Frosted Glass is told from matte by the softened trace behind it, and enamel by its highlight.
- Against the previous board: Polished no longer reads as plain gray metal, and its warmth no longer disappears at small size; Liquid Chrome has no dark band; Silver Glass has its darker lateral rims and bright upper and lower rims back; Matte tiles are whiter and Satin Metal no longer looks like a gray metal in the white family.
- Against the previous production examples: the diagram, slide and interface no longer share a module or a card grid. The diagram's hierarchy comes from one polished object among planar white ones; the slide's from one number and one object; the interface's from flat data beside one porcelain panel.
- The imaging path is the clearest case of material with a job: the outer rays end behind the aperture plates, the others kink slightly at the lens lip and blur in the filter.

**Material refinement pass**

A later pass kept every layout, silhouette, label and material assignment and changed only surface response and small details. Compared with the renders before it, at full size and at one half:

- Soft Polished Metal lost its diagonal split. Its reflection now follows the form: a level horizon that turns down at the sides, a soft transition instead of a cut, a neutral floor bounce that hugs the lower contour. Champagne covers the upper half and stays visible at 28 px; the lower half stays silver.
- Liquid Chrome went from four stacked bands to one curved fold cut from its own outline, with champagne above it, light returning below it, light on the near side and shade on the far side. Most of the face is now a light midtone.
- Glossy Enamel's highlight takes its shape from the lit corner instead of being a separate box; its bounce follows the lower contour.
- Silver Glass's lateral density is fullest at mid height and gone at the corners, lighter on the lit side; the rim is brightest at the lit corner.
- Frosted Glass shows the trace behind it as a soft line instead of a faint smudge. Liquid Glass leaves a path in place across its centre and kinks it only at the lip.
- Matte Ceramic has one broad pool of light and a narrower edge turn; Soft Clay rolls off over a wider band without growing; Satin Metal's band is brighter toward the light and its brushing is fainter.
- Details: processor terminals and the display neck run under the parts they join; the camera bezel has a contact shade; lens glass shows a rim arc and a coating reflection; the lens element has a seat line; edge lines scale with the object.
- The differences on the matte tiles are small by design. Liquid Chrome is lighter than before.

**Limits**

- Glossy Enamel and Matte Ceramic are close, most of all at 28 px and in grayscale: both are near white, and enamel's highlight and champagne bounce are only a few pixels there.
- Satin Metal and Matte Ceramic differ mainly by corner radius, band and brushing; in grayscale at small size they are hard to tell apart.
- Over a plain canvas, Frosted Glass shows little diffusion: it reads as a pale cool sheet with lit rims, and in grayscale it is close to Matte Ceramic. It needs a scene under it to show what it does. In the dark theme its face darkens with the canvas, so ink on it can fall below 7:1; the interface therefore uses Silver Glass for its panes.
- CSS approximates the SVG: the polished horizon is level and does not turn down at the sides; reflections do not follow a blob outline; Liquid Glass cannot bend the backdrop; `--m-tint-strength` is not clamped.
- Liquid Chrome with an explicit radius keeps a technical silhouette but loses much of its liquid character.
- A blue accent next to ice-blue glass relies on its outline and second encoding to stay distinct.
- The legacy raster glass pipeline (`tools/render_materials.py`, the PPTX builders and their examples) was not redesigned and stays neutral.

**Not verified**

- PPTX, Figma, Canvas, WebGL and image-model recipes are documented but were not rendered: no slide editor, Figma or image model was available.
- Firefox and Safari were not checked: `backdrop-filter`, mask and `color-mix()` support differ there.
- Physical print output and color-vision simulation.
- Model time and real token counts for a run of the skill.
