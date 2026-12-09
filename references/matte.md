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
| Specular reflection | None. | None. | Broad horizontal bands, lightest at 18% and darkest at 80% of the height. No hot spot. |
| Edge lighting | Inner light on the lit side (white, 90%, 0.10 s wide, blur 0.045 s) and inner shade on the far side (`#7E8996`, 28%, blur 0.05 s). No outline. | Inner light on the upper left (white, 95%, blur 0.02 s) and shade gathering on the lower right (`#7D8794`, 26%, blur 0.05 s). A light hairline `#A9B0B9` at 45%, never a dark outline. | 1.2 px inset rim, white at the top to `#646C76` at the bottom: a machined chamfer. Outline `#7E8690` at 70%. |
| Geometry and curvature | Cushioned. Radius 0.30 s; rounded, but less inflated than a pillow. | Solid slab. Radius 0.24 s; the face is flat. | Precise plate. Radius 0.16 s; flat face. |
| Surface texture | None. Do not add grain. | None. | Fine horizontal brushing at 22%, clipped to the face. Omitted below 48 px. |
| Shadow behavior | Three: a white lift toward the light (offset −0.03 s, −0.035 s, 90%), a soft cast away from it (0.035 s, 0.065 s, 17%) and a faint contact (10%). Needs a mid-light ground to show. | Broad and soft: an ambient cast (0.07 s down, blur 0.07 s, 14%) plus a contact shadow (0.012 s, 16%). | A short cast (0.045 s, 18%) plus a tight contact (0.01 s, 24%). Heavier than ceramic: metal sits firmly. |
| Thickness and depth | Thick and soft, like a pressed pad. | Opaque and solid; a few pixels of lift. | Thin, dense plate. |

Faces: Soft Clay `#EEF0F3`, `#E3E6EA` 55%, `#D3D8DE` on the diagonal; Matte Ceramic `#FFFFFF`, `#F8F9FA` 55%, `#E9ECEF` from the upper left down; Satin Metal `#D9DDE1`, `#F1F3F5` 18%, `#C9CED4` 48%, `#B3B9C1` 80%, `#D0D4D9`.

## When each one earns its place

- **Matte Ceramic** is the default dominant material: nodes in a diagram, objects that hold numbers, panels in an interface. It needs its broad shadow and the shade on its far edge; without them it is white on white and disappears on a light canvas.
- **Soft Clay** marks the thing to touch or the one focal node. It is the loudest matte: use it on few, large shapes. Its white lift needs a mid-tone ground such as Atmospheric Base `#E8EBEF`; on Clean Studio or white, choose ceramic.
- **Satin Metal** says "this is a physical part": a device, a chassis, a control knob. Keep labels beside it or on an inset plate; brushing under small type lowers contrast.

A project color may tint ceramic or clay (replace the face fill, keep the edge and shadow). Do not tint Satin Metal.

## The turned edge

A plate with thickness (`plate()`, `slabs()` in the tool) shows its edge as a band below the face, shaded left to right (`WALL`). Ceramic and clay are opaque and solid: a light band (ceramic `#D9DEE3`, `#E9ECEF`, `#BFC6CE`; clay a shade darker) with no contour line. Satin Metal turns like a machined edge, dark at both ends with a light middle (`#868E98` to `#DADEE2`), and keeps its `#7E8690` contour.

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
