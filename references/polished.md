# Polished

A polished surface shows its surroundings. The eye reads it from the reflection, not from the body color, so every polished object needs something to reflect: here, one bright window above and a dark room below. Use it for the object the audience should look at, never for the surface they read from.

![Material atlas: the Polished column shows Mirror Chrome, Liquid Chrome and Glossy Enamel.](../examples/matter/atlas.png)

## The three presets

Lengths are fractions of the shorter side **s**. "Physical" names what the real material does; "drawn as" is the approximation used by `tools/matter_svg.py` and `assets/matter.css`. No preset traces rays: the environment is painted.

| Property | Mirror Chrome | Liquid Chrome | Glossy Enamel |
|---|---|---|---|
| Roughness | Zero. Physical: a sharp image of the room. Drawn as: hard transitions between light and dark. | Near zero. Reflections stay crisp at the centre and soften where the surface turns away. | Low on a clear coat over a diffuse body. One reflection has a crisp edge; the rest is soft. |
| Metallicity | Full, neutral. | Full, neutral. | None. A lacquered or glazed pigment. |
| Optical transmission | None. | None. | None. |
| Specular reflection | A bright window (`#F2F4F6`, `#FFFFFF`, `#D3D9DF`) over a dark room (`#15191D`) with a hard, slightly sagging horizon at 74% of the height, dark flanks, and a floor that returns to near white at the bottom. | One continuous dark fold (`#181C21`) between two bright sweeps, following the form, plus one small tilted glint. | One window reflection from the top edge down to a curved line at 30 to 52% of the height, white 85% fading to 12%. |
| Edge lighting | A bevel 0.035 s wide that inverts the face: light at the top, dark at mid-height, light at the bottom. | Dark inner edge (0.05 s, 55%): the surface turns away and reflects the dark room. A thin bright line on the lit and far corners. | Hairline outline `#9BA2AA` at 75%. No glow. |
| Geometry and curvature | A machined slab with a bevel. Radius 0.20 s. | Organic, like a drop of mercury. Asymmetric closed curve; no straight edge. | Smooth convex pill or button. Radius 0.22 s. |
| Surface texture | None. | None. | None. Texture on a gloss reads as dirt. |
| Shadow behavior | Short, dark contact shadow (0.04 s, about 34%). | Contact shadow pooled under the lowest point (0.06 s, 30%). | Contact shadow (1.5 px, 18%) plus a soft cast (0.06 s, 18%). |
| Thickness and depth | Thick plate; the bevel shows the thickness. | A full volume. | A thin, hard coat over a solid body. |

Glossy Enamel body: `#F4F5F7`, `#E9EBEE` 55%, `#CDD2D8`. It is the one polished preset that takes color well: pass a project color as the tint and the coat is drawn over it.

## Rules that keep it clean

- **Neutral reflections only.** White, gray and near-black. No rainbow, prism, iridescent or holographic bands, no neon rim. A project color may appear once as a reflected accent if a colored neighbor really sits beside the object.
- **No type on a mirror.** Put the label on an inset flat plate (`#F6F7F8`, hairline `#14181C` at 50%) or beside the object. Enamel may carry a label below its reflection line; check contrast on the finished render.
- **One light.** Every polished object in a scene shares the same window position. A highlight on the far side is the commonest tell of a fake.
- **Hard edges, few of them.** Chrome reads from contrast, so keep three to five tonal steps and do not blur them into a gray gradient. A gray gradient is satin metal.
- **Scale.** Chrome needs room: below about 40 px on the short side use Glossy Enamel or Satin Metal.

## When each one earns its place

- **Glossy Enamel** is the polished dominant: keys, buttons, product shells, KPI tiles on a slide. It tolerates text and color.
- **Mirror Chrome** is a bezel, a knob, a frame around one focal item. Use it as the complement.
- **Liquid Chrome** is a hero object or brand mark. One per page. It has no straight edges to align to, so give it space and anchor connectors to its bounding box.

## Build it

| Renderer | Construction | Falls back to |
|---|---|---|
| SVG | `surface(doc, 'mirror-chrome', Shape(...))`: bevel gradient, room gradient, a tapered window path clipped to the face, one rounded glint. Liquid Chrome: `Shape(..., blob=.2, seed=n)` gives the organic outline; a blurred dark fold and two blurred white sweeps are clipped to it. Enamel: body gradient plus one clipped reflection path. | Without blur filters Liquid Chrome loses its soft turns: use Mirror Chrome or enamel. |
| HTML and CSS | `m-mirror-chrome` uses an elliptical `radial-gradient` with a hard stop for the horizon and a gradient border for the bevel. `m-glossy-enamel` uses the same ellipse for its reflection line; set `--m-tint` for color. `m-liquid-chrome` layers radial gradients on an uneven `border-radius`: an approximation, good for thumbs and small marks; use inline SVG for a hero. Put text in a child `.m-plate`. | `forced-colors`: border only. |
| Canvas, WebGL | Canvas: the same gradients and clipped paths. Shader: sample a small painted environment strip (window, room, floor) by the reflected normal; a matcap texture does the same job. This is the one renderer where the reflection can move with the object. | Static gradients as above. |
| Figma, vector tools | Chrome face: linear gradient with paired stops at the same position for hard steps; window as a separate vector shape inside a clip group; bevel as a gradient stroke or an outer ring. Liquid Chrome: draw the outline with the pen tool, add blurred fold and sweep shapes inside a mask. | Enamel: two fills, no effects. |
| PPTX | Enamel: gradient fill plus one semi-transparent white freeform for the reflection; text stays native. Mirror Chrome: gradient fill with stops paired at 70 and 71% for the horizon, a second rounded rectangle behind for the bevel. Liquid Chrome needs blur: place it as an SVG or picture and keep its label as a native text box. | Enamel, or Satin Metal from the matte family. |
| Image model | "mirror-polished chrome [object], neutral studio, one large softbox above, dark floor, crisp reflections, no color cast, no iridescence, light gray seamless background". Ask for no lettering; add labels in an editor. | Not applicable: regenerate. |

## Reject

- Chrome drawn as a smooth gray gradient with a white stripe. Add the dark room and a hard horizon.
- Reflections in more than one hue, or a colored glow around the edge.
- A label, icon or data mark drawn straight on a chrome face.
- Several chrome objects with highlights on different sides.
- Gloss on a chart, a table or a long text panel.
