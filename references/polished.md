# Polished

A polished surface shows its surroundings. The eye reads it from the reflection, not from the body color, so every polished object needs something to reflect: here, a painted studio with one large soft light above and a pale floor below. Use it for the object the audience should look at, never for the surface they read from.

The family is **silver with warm reflected light**. Bodies and shaded regions are neutral gray; a faint champagne temperature appears only where light is reflected (the broad highlight, edge highlights, the floor bounce). It is never an overlay, and at tint strength 0 the family is pure gray: see [palettes](palettes.md#signature-tints).

![Material atlas: the Polished column shows Soft Polished Metal, Liquid Chrome and Glossy Enamel.](../examples/matter/atlas.png)

## The three presets

Lengths are fractions of the shorter side **s**; shadow opacities are for Balanced contrast. "Physical" names what the real material does; "drawn as" is the approximation used by `tools/matter_svg.py` and `assets/matter.css`. No preset traces rays: the environment is painted.

| Property | Soft Polished Metal | Liquid Chrome | Glossy Enamel |
|---|---|---|---|
| Roughness | Very low under a large soft source: reflections are broad and smooth, with thin crisp highlights at the edge. | Near zero. Reflections stay crisp at the centre and soften where the surface turns away. | Low on a clear coat over a diffuse body. One reflection has a crisp edge; the rest is soft. |
| Metallicity | Full, neutral. | Full, neutral. | None. A lacquered or glazed pigment. |
| Optical transmission | None. | None. | None. |
| Specular reflection | One broad pale reflection crossing the upper face on a diagonal (warm at default strength), closed by a thin crisp line along its lower edge, one small glint near the light, and one medium-tone sweep below. Nothing on the face is darker than mid gray: no black-and-white bands. | A bright sweep above (warm), one mid-gray fold and a thin bright line under it, all following the same wave with defined edges, a floor bounce below (warm) and one small tilted glint. The fold is never near-black. | One small softbox near the light (0.40 of the width, 0.12 of the height, at the upper left), a thin lit top edge and a soft bounce on the lowest fifth, the only warm layer. The rest of the face is body. |
| Edge lighting | A soft gray inner edge (0.04 s, 40%). A 1.5 px inset rim, bright and faintly warm at the top-left and bottom-right corners, dimmer between; thin gray outline at 70%. | Inner edge 0.05 s at 40%; a 1.35 px inset rim, bright at two corners; gray outline at 65%. | Faint gray shade on the far edges (0.06 s, 20%). Gray outline at 60%. No rim, no glow. |
| Geometry and curvature | A still, gently convex slab of restrained thickness. Radius 0.24 s. | Organic, like a drop of mercury. Asymmetric closed curve; no straight edge. | Smooth convex button or shell. Radius 0.24 s. |
| Surface texture | None. | None. | None. Texture on a gloss reads as dirt. |
| Shadow behavior | A soft cast (0.055 s, 20%) plus a contact shadow (0.01 s, 20%). | One cast (0.06 s, 30%), pooled under the lowest point, plus a contact shadow (0.01 s, 20%). | A soft cast (0.055 s, 18%) plus a contact shadow (0.01 s, 20%). |
| Thickness and depth | A solid metal body. | A full volume. | A thin, hard coat over an opaque body. |

Glossy Enamel is primarily white: a near-white body that shades to light gray at the bottom. It is the one polished preset that takes color well: pass a project color as the tint and the coat is drawn over it. Exact stops are the recipes in `tools/matter_svg.py`, written as neutral grays; a `~` after a color marks a layer that takes the family tint.

**Mirror Chrome** (`mirror-chrome`, `m-mirror-chrome`) remains available as an opt-in, high-contrast variant with a near-black sweep. It is not a default preset and is not in the atlas: use it only when the brief asks for a dramatic mirror.

## Rules that keep it clean

- **Neutral reflections only.** White and gray, with the family's faint champagne temperature in reflected light at most. No rainbow, prism, iridescent or holographic bands, no neon rim, no yellow or gold fill. A project color may appear once as a reflected accent if a colored neighbor really sits beside the object.
- **No type on reflective metal.** Put the label beside the object. Enamel may carry a label below its softbox; check contrast on the finished render.
- **One light.** Every polished object in a scene shares the same window position. A highlight on the far side is the commonest tell of a fake.
- **Calm, not busy.** Polished metal reads from one broad light against one medium-tone sweep and thin edge highlights. Stacked borders, a bevel band, an inset screen or repeated stripes make it noisy; near-black bands make it heavy.
- **Scale.** Polished metal needs room: below about 40 px on the short side use Glossy Enamel or Satin Metal.

## When each one earns its place

- **Glossy Enamel** is the polished dominant: keys, buttons, product shells, KPI tiles on a slide. It tolerates text and color.
- **Soft Polished Metal** is a bezel, a knob, or the one focal object, such as the floating module in the board scene. Use it as the complement.
- **Liquid Chrome** is a hero object or brand mark. One per page. It has no straight edges to align to, so give it space and anchor connectors to its bounding box.

## The turned edge

On a plate with thickness (`plate()`, `slabs()`; tones in `WALL`), Soft Polished Metal and Liquid Chrome turn through soft gray and light reflections with one warm highlight and a gray contour; no end is darker than mid gray. Enamel turns as a light gray band of its own body. Mirror Chrome keeps its near-black turn.

## Build it

| Renderer | Construction | Falls back to |
|---|---|---|
| SVG | `surface(doc, 'soft-polished-metal', Shape(...))`: base gradient, then clipped paths for the medium-tone sweep, the broad light, its crisp edge and the glint, then the inner edge and rim. Liquid Chrome: `Shape(..., blob=.16, seed=n)` gives the organic outline. Enamel: body gradient, edge shade and light, one small clipped softbox, bounce. `Doc(tint_strength=)` sets the tint. | Without blur filters Liquid Chrome loses its soft turns: use Soft Polished Metal or enamel. |
| HTML and CSS | `m-soft-polished-metal` layers a glint, a thin specular line, one diagonal light and one gray sweep over a linear base; `m-liquid-chrome` layers elliptical `radial-gradient`s for the fold, light, glint line and bounce; inset `box-shadow` gives the edge. `m-glossy-enamel` draws its softbox in `::before`; set `--m-tint` for body color. `--m-tint-strength` sets the family tint. Use inline SVG for a hero. | `forced-colors`: border only. |
| Canvas, WebGL | Canvas: the same gradients and clipped paths. Shader: sample a small painted environment strip (light, dark band, floor) by the reflected normal; a matcap texture does the same job. This is the one renderer where the reflection can move with the object. | Static gradients as above. |
| Figma, vector tools | Metal face: linear gradient fill; sweep and light as blurred vector shapes inside a clip group. Liquid Chrome: draw the outline with the pen tool, same shapes inside a mask. | Enamel: two fills, no effects. |
| PPTX | Enamel: gradient fill plus one small semi-transparent white rounded shape for the softbox; text stays native. Soft Polished Metal: gradient fill plus soft-edged freeforms for the sweep and light. Liquid Chrome needs blur: place it as an SVG or picture and keep its label as a native text box. | Enamel, or Satin Metal from the matte family. |
| Image model | "softly polished silver metal [object], calm neutral studio, one large softbox above, broad pale reflections with a faint warm tone, medium gray shading, no black bands, no gold, no iridescence, light gray seamless background". Ask for no lettering; add labels in an editor. | Not applicable: regenerate. |

## Reject

- Polished metal with near-black bands, or drawn as a flat gray gradient with a white stripe.
- A uniform beige, yellow or gold cast; shaded regions that read brown.
- Stacked borders, a bevel band, an inset screen or repeated stripes.
- Reflections in more than one hue, or a colored glow around the edge.
- A label, icon or data mark drawn straight on a reflective metal face.
- Several polished objects with highlights on different sides.
- Gloss on a chart, a table or a long text panel.
