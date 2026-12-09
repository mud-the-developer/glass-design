# Matte

Matte is the foundation. Light scatters at the surface: no mirror image, no view through. Form reads from shading and shadow alone, so a matte face is safe under text and next to data. Start here unless a role calls for reflection or transmission.

![Material atlas: the Matte column shows Soft Clay, Matte Ceramic and Satin Metal.](../examples/matter/atlas.png)

## The three presets

Lengths are fractions of the shorter side **s** of the surface. "Physical" names what the real material does; "drawn as" is the flat-media approximation used by `tools/matter_svg.py` and `assets/matter.css`.

| Property | Soft Clay | Matte Ceramic | Satin Metal |
|---|---|---|---|
| Roughness | Highest. Physical: fully diffuse. Drawn as: no highlight with an edge anywhere. | High. Diffuse with a faint sheen at the top edge only. | Medium, anisotropic. Reflections stretch into soft bands along the brushing. |
| Metallicity | None. | None. | Full, neutral steel. Never colored: a tinted metal reads as paint. |
| Optical transmission | None. | None. | None. |
| Specular reflection | None. | A 1 px light top edge, nothing on the face. | Two or three broad horizontal bands, lightest at 16% and darkest at 76% of the height. No hot spot. |
| Edge lighting | Inner light on the lit side (white, 85%, blur 0.05 s) and inner shade on the far side (`#7C8794`, 38%, blur 0.06 s). | Hairline rim from `#FFFFFF` (top) to `#C5C9CE` (bottom). | 1.4 px rim, white at the top to `#5E666F` at the bottom: a machined chamfer. |
| Geometry and curvature | Pillowy. Radius 0.30 s; the face looks inflated. | Crisp slab. Radius 0.18 s; the face is flat. | Precise plate. Radius 0.14 s; flat face. |
| Surface texture | None. Do not add grain. | None. | Fine horizontal brushing at 30% opacity, clipped to the face. Omit below about 48 px. |
| Shadow behavior | A pair: a white lift toward the light (offset −0.04 s, −0.05 s) and a soft cast away from it (0.05 s, 0.09 s, 20%). Needs a mid-light ground to show. | Tight contact shadow (1.5 px, 14%) plus a soft ambient one (0.05 s, 10%). | Contact shadow (1.5 px, 22%) plus a short cast (0.045 s, 20%). Heavier than ceramic: metal sits firmly. |
| Thickness and depth | Thick and soft, like a pressed pad. | Thin tile, about 2 to 4 px of apparent lift. | Thin, dense plate. |

Faces: Soft Clay `#F3F4F6` to `#DADDE2` on the diagonal; Matte Ceramic `#FEFEFD` to `#F0F1F2` top to bottom; Satin Metal `#D6D9DD`, `#EEF0F1` 16%, `#C4C8CD` 46%, `#ABB0B6` 76%, `#CDD0D4`.

## When each one earns its place

- **Matte Ceramic** is the default dominant material: nodes in a diagram, cards that hold numbers, panels in an interface. It adds a boundary and a little lift and otherwise stays out of the way.
- **Soft Clay** marks the thing to touch or the one focal node. It is the loudest matte: use it on few, large shapes. On a white page its light half vanishes, so give it a ground near `#E3E6E9` or choose ceramic.
- **Satin Metal** says "this is a physical part": a device, a chassis, a control knob. Keep labels beside it or on an inset plate; brushing under small type lowers contrast.

A project color may tint ceramic or clay (replace the face fill, keep the edge and shadow). Do not tint Satin Metal.

## Build it

| Renderer | Construction | Falls back to |
|---|---|---|
| SVG | `surface(doc, 'matte-ceramic', Shape(x, y, w, h))` in `tools/matter_svg.py`, or copy its layers: blurred shadow paths, gradient face, gradient rim stroke. Brushing is `feTurbulence` with `baseFrequency="0.002 1.4"` clipped to the face. Draw text after the surface group. | Drop blur filters: keep the face gradient and rim. Soft Clay without blur becomes Matte Ceramic. |
| HTML and CSS | Use `m m-matte-ceramic` or another preset. `--m-d` scales depth, `--m-r` the radius. Rely on diffuse lighting, tactile chamfers and controlled contact shadows — never add uniform thick dark outlines. | Print: white face, fine border, no shadow. Forced colors: system colors and a visible border. |
| Canvas, WebGL | Canvas: `shadowBlur` for the cast, gradient fill, clipped inner strokes. Shader: Lambert term from a rounded-box normal; for satin add an anisotropic highlight stretched along x. | Gradient fill plus rim. |
| Figma, vector tools | Face: linear gradient fill. Ceramic: one drop shadow and a gradient stroke. Clay: two drop shadows (white up-left, dark down-right) and two inner shadows. Satin: gradient fill plus a noise or texture fill stretched horizontally at 30%. | Remove the noise layer. |
| PPTX | Native rounded rectangle, gradient fill with the stops above, soft outer shadow; text stays in the shape. Clay's white lift needs a second shape behind. Brushing needs a picture fill; without it Satin Metal becomes a banded gradient, which still reads as metal. | Solid fill and a hairline outline. |
| Image model | "matte ceramic tile, soft diffuse studio light from above, no reflections, neutral light gray background" (or "soft clay pad", "brushed stainless steel plate, horizontal grain"). Ask for labels to be left blank and add type in an editor afterward. | Not applicable: regenerate. |

## Reject

- A hard-edged highlight on clay or ceramic. That is enamel.
- Soft Clay on every card. The paired shadows multiply into visual noise; keep it to the focal few.
- Grain added "for realism" to ceramic or clay. It bands in export and dirties the page.
- Satin Metal with vertical brushing next to horizontal brushing in the same scene, unless the parts really differ.
