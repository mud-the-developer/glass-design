# Polished

A polished surface shows its surroundings. The eye reads it from the reflection, not from the body color, so every polished object needs something to reflect: here, a painted studio with a broad light above, a dark band across the middle and a pale floor below. Use it for the object the audience should look at, never for the surface they read from.

![Material atlas: the Polished column shows Mirror Chrome, Liquid Chrome and Glossy Enamel.](../examples/matter/atlas.png)

## The three presets

Lengths are fractions of the shorter side **s**; shadow opacities are for Balanced contrast. "Physical" names what the real material does; "drawn as" is the approximation used by `tools/matter_svg.py` and `assets/matter.css`. No preset traces rays: the environment is painted.

| Property | Mirror Chrome | Liquid Chrome | Glossy Enamel |
|---|---|---|---|
| Roughness | Zero. Physical: a sharp image of a calm studio. Drawn as: soft broad shapes plus three crisp fine details. | Near zero. Reflections stay crisp at the centre and soften where the surface turns away. | Low on a clear coat over a diffuse body. One reflection has a crisp edge; the rest is soft. |
| Metallicity | Full, neutral. | Full, neutral. | None. A lacquered or glazed pigment. |
| Optical transmission | None. | None. | None. |
| Specular reflection | Drawn as: one soft dark sweep (`#161A1F`, 90%) drifting across the middle, a broad white light above it, a floor bounce (`#F4F6F8`) at the bottom. Fine details: a thin far-wall line above the sweep (`#2A3038`, 45%), a crisp white glint under it, one small hot spot at the upper left. | One continuous dark fold (`#161A1F`) between a bright sweep above and a floor bounce below, following the form, plus one small tilted glint. | One softbox window: a rounded shape inset 0.06 s from the sides and 0.42 of the height tall, white 92% at its crisp top edge fading to 4%. One small solid white spot at the upper left. A soft white bounce on the lowest fifth. |
| Edge lighting | Dark inner edge (0.05 s, 50%): the face turns away and reflects the room. A 1.35 px inset rim, bright at the top-left and bottom-right corners, faint between; outline `#565E68` at 65%. | The same, inner edge at 52%. | Outline `#7F8894` at 60%. No rim, no glow. |
| Geometry and curvature | A still, gently convex slab. Radius 0.24 s. | Organic, like a drop of mercury. Asymmetric closed curve; no straight edge. | Smooth convex button or shell. Radius 0.24 s. |
| Surface texture | None. | None. | None. Texture on a gloss reads as dirt. |
| Shadow behavior | One short, dark cast (0.06 s down, 28%). | One cast (0.06 s, 30%), pooled under the lowest point. | A soft cast (0.055 s, 18%) plus a contact shadow (0.01 s, 20%). |
| Thickness and depth | A solid metal body. | A full volume. | A thin, hard coat over an opaque body. |

Faces: Mirror Chrome `#FFFFFF`, `#D5DAE0` 34%, `#8A929C` 62%, `#E8EBEE`; Liquid Chrome `#FFFFFF`, `#C9CFD6` 30%, `#78808A` 62%, `#E4E7EA`. Glossy Enamel body `#DCE2E9`, `#C8D0DA` 55%, `#A9B3BF`. Enamel is the one polished preset that takes color well: pass a project color as the tint and the coat is drawn over it.

## Rules that keep it clean

- **Neutral reflections only.** White, gray and near-black. No rainbow, prism, iridescent or holographic bands, no neon rim. A project color may appear once as a reflected accent if a colored neighbor really sits beside the object.
- **No type on a mirror.** Put the label beside the object. Enamel may carry a label below its window; check contrast on the finished render.
- **One light.** Every polished object in a scene shares the same window position. A highlight on the far side is the commonest tell of a fake.
- **Calm, not busy.** Chrome reads from one dark sweep against bright light, plus a few fine details. Without the dark sweep it is a gray gradient, which is satin metal. Stacked borders, a bevel band, an inset screen or repeated stripes make it noisy.
- **Scale.** Chrome needs room: below about 40 px on the short side use Glossy Enamel or Satin Metal.

## When each one earns its place

- **Glossy Enamel** is the polished dominant: keys, buttons, product shells, KPI tiles on a slide. It tolerates text and color.
- **Mirror Chrome** is a bezel, a knob, or the one focal object, such as the floating module in the board scene. Use it as the complement.
- **Liquid Chrome** is a hero object or brand mark. One per page. It has no straight edges to align to, so give it space and anchor connectors to its bounding box.

## The turned edge

On a plate with thickness (`plate()`, `slabs()`; tones in `WALL`), both chromes turn through alternating dark and light reflections: near-black at both ends, `#F6F7F9` and `#E9ECEF` highlights between, with a `#4E565F` contour. Enamel turns as a darker band of its own body (`#94A0AD`, `#CDD4DC`, `#8792A0`) with a `#7F8894` contour.

## Build it

| Renderer | Construction | Falls back to |
|---|---|---|
| SVG | `surface(doc, 'mirror-chrome', Shape(...))`: base gradient, then clipped and blurred paths for the dark sweep, broad light and floor bounce, three fine detail strokes and the hot spot, then the inner edge and rim. Liquid Chrome: `Shape(..., blob=.16, seed=n)` gives the organic outline. Enamel: body gradient, one clipped window path, bounce and spot. | Without blur filters Liquid Chrome loses its soft turns: use Mirror Chrome or enamel. |
| HTML and CSS | `m-mirror-chrome` and `m-liquid-chrome` layer elliptical `radial-gradient`s for the sweep, light and hot spot over a linear base; inset `box-shadow` gives the dark edge. `m-glossy-enamel` draws its window in `::before`; set `--m-tint` for color. Use inline SVG for a hero. | `forced-colors`: border only. |
| Canvas, WebGL | Canvas: the same gradients and clipped paths. Shader: sample a small painted environment strip (light, dark band, floor) by the reflected normal; a matcap texture does the same job. This is the one renderer where the reflection can move with the object. | Static gradients as above. |
| Figma, vector tools | Chrome face: linear gradient fill; sweep, light and bounce as blurred vector shapes inside a clip group; fine details as thin strokes. Liquid Chrome: draw the outline with the pen tool, same shapes inside a mask. | Enamel: two fills, no effects. |
| PPTX | Enamel: gradient fill plus one semi-transparent white freeform for the window; text stays native. Mirror Chrome: gradient fill plus soft-edged freeforms for the sweep and light. Liquid Chrome needs blur: place it as an SVG or picture and keep its label as a native text box. | Enamel, or Satin Metal from the matte family. |
| Image model | "mirror-polished chrome [object], calm neutral studio, one broad softbox above, soft dark band across the middle, crisp reflections, no color cast, no iridescence, light gray seamless background". Ask for no lettering; add labels in an editor. | Not applicable: regenerate. |

## Reject

- Chrome drawn as a smooth gray gradient with a white stripe. Add the dark sweep and the fine details.
- Chrome with stacked borders, a bevel band, an inset screen or repeated stripes.
- Reflections in more than one hue, or a colored glow around the edge.
- A label, icon or data mark drawn straight on a chrome face.
- Several chrome objects with highlights on different sides.
- Gloss on a chart, a table or a long text panel.
