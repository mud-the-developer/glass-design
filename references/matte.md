# Matte

**Porcelain white.** Light scatters at the surface: no mirror image, no view through. Form reads from soft shade alone, so a matte face is safe under text and next to data. Matte is bright, clean and neutral; it never reads as gray paper, dull metal or a dirty surface.

![Material board: the Matte column shows Soft Clay, Matte Ceramic and Satin Metal.](../examples/matter/materials.png)

## Color

White highlight `#FFFFFF`, body `#F7F7F5`, shading `#E0E2E3`, occlusion `#A9AEB3`. The color sits across the whole body: a trace of warmth in the lit face, a trace of cool in the shade. Shade and occlusion stay light; a dark edge on a matte face reads as an outline. See [palettes](palettes.md#material-color).

## The three presets

Lengths are fractions of the shorter side **s**. Exact stops are the recipes in `tools/matter_svg.py` and `assets/matter.css`.

| Property | Soft Clay | Matte Ceramic | Satin Metal |
|---|---|---|---|
| Body | White that falls gently to light shade toward the lower right | The whitest face: almost flat, shading only at the far edge | White anodised metal: the same palette, with one broad band from light (near 20% of the height) to shade (near 84%) |
| Roughness | Highest; no highlight with an edge anywhere | High; one broad light, no sheen | Medium and anisotropic: the band is the only reflection, with no hot spot |
| Edge | No chamfer. A broad inner light on the lit side and a broad inner shade on the far side model a pillowed form. | A fine chamfer line, white toward the light and faint gray away from it. No bright inner rim: that reads as glass. | A machined inset rim, white at the top to gray at the bottom |
| Texture | None | None | Faint horizontal brushing, omitted below 48 px |
| Geometry | Soft and round: radius 0.34 s | Dense slab with a precise edge: radius 0.20 s | Precise plate: radius 0.14 s |
| Contour | A light gray hairline | A light gray hairline, never a dark outline | A gray hairline |
| Shallow Relief adds | A short soft cast shadow and stronger inner shade | A broad soft cast shadow and far-edge occlusion | A short cast shadow |
| Planar keeps | Body gradient, hairline, a faint contact shadow | The same, plus the chamfer line | The same, plus band and brushing |

Clay and ceramic differ by behavior, not color: clay is softer and rounder with two-sided inner light; ceramic is whiter and denser with a precise edge. Satin Metal is told from Polished metal by having no warmth and no crisp reflection.

## When each one earns its place

- **Matte Ceramic** is the body of most things: device housings, panels that hold controls, objects in a diagram. On a white page it needs its hairline and contact shadow, or it disappears.
- **Soft Clay** is the soft, touchable one: a large button, a friendly focal object. Use it on few shapes.
- **Satin Metal** says "this is a machined part": a chassis, a sensor plate, a secondary control. It carries an icon; keep small text beside it.

A project color may replace the face of ceramic or clay (`tint=`, keep the edge and shadow). Do not color Satin Metal.

## Build it

| Renderer | Construction | Falls back to |
|---|---|---|
| SVG | `surface(doc, 'matte-ceramic', Shape(x, y, w, h), relief='planar')`, or `obj(doc, kind, 'matte-ceramic', x, y, w, h)` for a semantic object. Layers: body gradient, clipped inner light and shade, chamfer or rim, hairline, contact shadow; Shallow Relief adds the blurred cast shadow. Brushing is `feTurbulence` with `baseFrequency="0.002 1.4"` clipped to the face. Draw text after the surface group. | Drop blur filters: keep the body gradient, rim and hairline. Soft Clay without blur becomes Matte Ceramic. |
| HTML and CSS | `class="m m-matte-ceramic"` (or another preset). `--m-d` scales depth, `--m-r` the radius, `data-relief="planar"` removes cast shadow and curvature shade. | Print: white face, fine border, no shadow. Forced colors: system colors and a visible border. |
| Canvas, WebGL | Canvas: gradient fill, clipped inner strokes, `shadowBlur` for the cast. Shader: a Lambert term from a rounded-box normal; for satin add an anisotropic highlight stretched along x. | Gradient fill plus hairline. |
| Figma, vector tools | Body: linear gradient from the white highlight through the body tone to the shading tone. Ceramic: one inner shadow (shade, lower right), a light hairline, an optional soft drop shadow. Clay: two inner shadows (light upper left, shade lower right). Satin: a vertical gradient plus a horizontally stretched noise fill at low opacity. | Remove the noise layer. |
| PPTX | Native rounded rectangle, gradient fill with the palette tones, hairline outline, optional soft outer shadow; text stays in the shape. Brushing needs a picture fill; without it Satin Metal is a banded gradient. | Solid body fill and a hairline outline. |
| Image model | "matte white porcelain [object], dense body, soft diffuse light from the upper left, very soft shading, no reflections, neutral light gray background" (or "soft white clay", "white anodised aluminium, faint horizontal brushing"). Ask for no lettering; add type in an editor. | Not applicable: regenerate. |

At tint strength 0 the body and shade become equal-luminance grays; nothing else changes.

## Reject

- A gray face, a dark shade or a dark outline. Matte is white.
- A hard-edged highlight on clay or ceramic. That is enamel.
- White on white with no hairline or contact shadow.
- Puffy, inflated clay, or Soft Clay on every object.
- Grain added "for realism" to ceramic or clay. It bands in export and dirties the page.
- Satin Metal with a warm tone or a crisp specular line. That is Polished.
