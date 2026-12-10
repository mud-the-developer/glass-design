# Matte

Matte is the foundation. Light scatters at the surface: no mirror image, no view through. Form reads from shading and shadow alone, so a matte face is safe under text and next to data. Start here unless a role calls for reflection or transmission.

![Material atlas: the Matte column shows Soft Clay, Matte Ceramic and Satin Metal.](../examples/matter/atlas.png)

## The three presets

Lengths are fractions of the shorter side **s** of the surface; shadow opacities are for Balanced contrast (Soft × 0.85, Sharp × 1.15). "Physical" names what the real material does; "drawn as" is the flat-media approximation used by `tools/matter_svg.py` and `assets/matter.css`.

| Property | Soft Clay | Matte Ceramic | Satin Metal |
|---|---|---|---|
| Roughness | Highest. Physical: fully diffuse. Drawn as: no highlight with an edge anywhere. | High. Physical: a dense, fired white body. Drawn as: one broad light from the upper left, no sheen. | Medium, anisotropic. Reflections stretch into soft bands along the brushing. |
| Metallicity | None. | None. | Full, neutral steel. Never colored: a tinted metal reads as paint. |
| Optical transmission | None. | None. | None. |
| Specular reflection | None. | None. | One broad, low-contrast reflection, lightest near 24% and darkest near 84% of the height, with smooth transitions: no visible band. No hot spot. |
| Edge lighting | Inner light on the lit side (white, 88%, 0.08 s wide, blur 0.03 s) and inner shade on the far side (gray, 32%, blur 0.034 s). A hairline at 60% keeps the silhouette defined all the way round. | A 1.2 px chamfer line, white toward the light and faint gray away from it, and restrained gray ambient occlusion on the lower right (24%, blur 0.028 s). No bright inner rim: that reads as glass. A precise mid-gray hairline at 60%, 0.8 px: thin, never a dark outline. | 1.2 px inset rim, white at the top to dark gray at the bottom: a machined chamfer. Gray outline at 70%. |
| Geometry and curvature | Cushioned and low-density. Radius 0.36 s; rounded, but less inflated than a pillow. | Dense, fired slab with a precise edge. Radius 0.22 s; the face is flat. | Precise plate. Radius 0.16 s; flat face. |
| Surface texture | None. Do not add grain. | None. | Faint horizontal brushing at 18%, clipped to the face. Omitted below 48 px. |
| Shadow behavior | Three: a short white lift toward the light (offset −0.018 s, −0.02 s, 55%), a soft cast away from it (0.03 s, 0.06 s, 18%) and a contact shadow (15%). The lift needs a mid-light ground to show. | Broad and soft: an ambient cast (0.07 s down, blur 0.07 s, 14%) plus a contact shadow (0.012 s, 18%). | A short cast (0.045 s, 18%) plus a tight contact (0.01 s, 24%). Heavier than ceramic: metal sits firmly. |
| Thickness and depth | Thick and soft, like a pressed pad. | Opaque and solid; a few pixels of lift. | Thin, dense plate. |

The family is **porcelain white**: faces are white to light neutral gray, shading is neutral and diffuse, and Matte takes no family tint at any strength. Clay and ceramic differ by behavior, not color: clay is softer, rounder and lighter in density with two-sided inner light; ceramic is whiter and denser, with a tighter radius, a precise edge and occlusion on the far side only. Exact stops are the recipes in `tools/matter_svg.py`.

## When each one earns its place

- **Matte Ceramic** is the default dominant material: nodes in a diagram, objects that hold numbers, panels in an interface. It needs its broad shadow and the shade on its far edge; without them it is white on white and disappears on a light canvas.
- **Soft Clay** marks the thing to touch or the one focal node. It is the loudest matte: use it on few, large shapes. Its white lift needs a ground with some tone, such as the haze and depth fields of Diffuse Haze; on Clean Studio or white, choose ceramic.
- **Satin Metal** says "this is a physical part": a device, a chassis, a control knob. Keep labels beside it or on an inset plate; brushing under small type lowers contrast.

A project color may replace the face fill of ceramic or clay (keep the edge and shadow). Do not color Satin Metal. This is the caller's color; the family itself has no tint.

## The turned edge

A plate with thickness (`plate()`, `slabs()` in the tool) shows its edge as a band below the face, shaded left to right (neutral grays; exact stops in `WALL`). Ceramic and clay are opaque and solid: a light band (clay a shade darker) with no contour line. Satin Metal turns like a machined edge, dark at both ends with a light middle, and keeps its gray contour.

## Build it

| Renderer | Construction | Falls back to |
|---|---|---|
| SVG | `surface(doc, 'matte-ceramic', Shape(x, y, w, h))`, or `plate(doc, preset, shape, t)` for a visible edge. Layers: blurred shadow paths, gradient face, clipped blurred inner strokes, rim. Brushing is `feTurbulence` with `baseFrequency="0.002 1.4"` clipped to the face. Draw text after the surface group. | Drop blur filters: keep the face gradient, rim and a hairline. Soft Clay without blur becomes Matte Ceramic. |
| HTML and CSS | Use `m m-matte-ceramic` or another preset. `--m-d` scales depth, `--m-r` the radius. Rely on diffuse lighting and contact shadows, never uniform thick dark outlines. | Print: white face, fine border, no shadow. Forced colors: system colors and a visible border. |
| Canvas, WebGL | Canvas: `shadowBlur` for the cast, gradient fill, clipped inner strokes. Shader: Lambert term from a rounded-box normal; for satin add an anisotropic highlight stretched along x. | Gradient fill plus rim. |
| Figma, vector tools | Face: linear gradient fill. Ceramic: two drop shadows (broad and contact), two inner shadows (light upper left, shade lower right), light hairline. Clay: three drop shadows (white up-left, dark down-right, contact) and two inner shadows. Satin: gradient fill plus a noise fill stretched horizontally at 22%. | Remove the noise layer. |
| PPTX | Native rounded rectangle, gradient fill with the stops above, soft outer shadow; text stays in the shape. Clay's white lift needs a second shape behind. Brushing needs a picture fill; without it Satin Metal becomes a banded gradient, which still reads as metal. | Solid fill and a hairline outline. |
| Image model | "matte white ceramic tile, dense body, soft diffuse light from the upper left, broad soft shadow, no reflections, light gray background" (or "soft clay pad", "brushed stainless steel plate, horizontal grain"). Ask for labels to be left blank and add type in an editor afterward. | Not applicable: regenerate. |

## Reject

- A hard-edged highlight on clay or ceramic. That is enamel.
- Ceramic with a dark outline, or white on white without its shadow and edge shade.
- Puffy, inflated clay, or Soft Clay on every object. The paired shadows multiply into noise; keep it to the focal few.
- Grain added "for realism" to ceramic or clay. It bands in export and dirties the page.
- Satin Metal with vertical brushing next to horizontal brushing in the same scene, unless the parts really differ.
