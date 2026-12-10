# Polished

**Champagne silver.** A polished surface shows its surroundings: here, one painted studio with a large soft light above and a pale floor below. The metal is predominantly bright silver; where the light falls off toward a specular edge it turns pale champagne. Shade stays neutral. Use Polished for the object the audience should look at or the part a hand moves, never for the surface they read from.

![Material board: the Polished column shows Soft Polished Metal, Liquid Chrome and Glossy Enamel.](../examples/matter/materials.png)

## Color

Highlight `#FFFCF4`, warm reflection `#EDE3CF`, neutral reflection `#C4C6C8`, shadow `#A8AAAE`. The champagne sits in the lit midtones and the lit rim, and in enamel's bounce. The base metal, the shade under the specular edge, the floor bounce of the metals and the contour are neutral. It is never a uniform warm fill, and never beige, yellow or gold. See [palettes](palettes.md#material-color).

## The three presets

Lengths are fractions of the shorter side **s**. No preset traces rays: the environment is painted. Exact stops are the recipes in `tools/matter_svg.py` and `assets/matter.css`.

| Property | Soft Polished Metal (standard) | Liquid Chrome (expressive) | Glossy Enamel |
|---|---|---|---|
| Body | Neutral silver shade that lifts toward the bottom | Light neutral silver under flowing reflections | Calm neutral white lacquer that shades slightly toward the bottom |
| Reflection | One continuous studio reflection that follows the form. The upper half is a large light: silver-white at the top, white at its peak, champagne gathering toward the horizon. The horizon runs level across the flat of the face and turns down where the face turns away at the sides; it is a soft transition, not a cut. Below it neutral shade lifts to a pale neutral floor bounce that hugs the lower contour. | Every reflection is cut from the outline. The outline, lifted and moved toward the light, gives one fold: a curved band of shade across the lower body that flows with the contour, champagne above it, light returning below it. Light gathers on the near side; a pale reflex runs inside the far edge | One compact highlight shaped by the lit corner (broad along the top, a hairline down the side), a thin lit top edge, a champagne bounce that hugs the lower contour. The rest is body. |
| Crisp accents | Two: a specular line on the middle part of the horizon, fading at both ends, and a glint on the lit corner turn | Two: a specular line on the fold and one small glint | The highlight and the lit top edge |
| Contrast | Nothing on the face is darker than the shadow tone. No black band, no repeated stripe. | Capped: the fold is mid gray, never near-black, and most of the face stays a light midtone | Low |
| Edge | A rim that is bright on the lit corner, nearly gone along the sides, with a faint warm reflex on the far corner; a neutral gray contour | The same, on an organic outline | Faint shade on the far edges, a faint reflex on the far corner; a gray contour. No glow. |
| Geometry | A still, gently convex plate: radius 0.22 s | Organic, like a drop of mercury, unless an explicit radius is given | Smooth button or shell: radius 0.24 s |
| Shallow Relief adds | A soft cast shadow and a faint far-edge shade | A cast shadow pooled under the form | A soft cast shadow and far-edge shade |
| Planar keeps | The whole reflection, rim, contour and a contact shadow | The same | Highlight, bounce, lit edge, contour |

The warm field is what makes the family recognizable at ordinary sizes: at 28 px Soft Polished Metal still shows a warm upper half, a white line and a silver band over a pale floor.

**Mirror Chrome** (`mirror-chrome`, `m-mirror-chrome`) remains available as an opt-in, high-contrast variant with a near-black sweep. It is not one of the nine presets: use it only when the brief asks for a dramatic mirror.

## Rules that keep it clean

- **No type on reflective metal.** Put the label beside the object. Enamel may carry a label; check contrast on the finished render.
- **One light.** Every polished object in a scene shares the same light position.
- **Calm.** One light, one horizon, one shade, and transitions that follow the form. A division that ignores the shape (an arbitrary diagonal), stacked borders, a bevel band or repeated stripes make it noisy; near-black bands make it heavy.
- **Sparing.** One or a few polished objects per page. Liquid Chrome: one, as a hero or brand mark.
- **Neutral shade.** If a shaded region reads brown or beige, the warmth is in the wrong layer.

## When each one earns its place

- **Soft Polished Metal** is the standard metal: the processor a figure is about, a switch thumb, a knob, a bezel.
- **Glossy Enamel** is the polished surface that carries a label or a color: keys, buttons, product shells.
- **Liquid Chrome** is the expressive one: a hero object or brand mark, with space around it. Anchor connectors to its bounding box. With an explicit radius it keeps a technical silhouette.

## Build it

| Renderer | Construction | Falls back to |
|---|---|---|
| SVG | `surface(doc, 'soft-polished-metal', Shape(...))`: neutral base gradient, then clipped and blurred paths for the floor bounce (a sliver of the outline) and the warm field above the horizon, then the specular line and the corner glint as gradient strokes, then rim and contour. Liquid Chrome: `Shape(..., blob=.16, seed=n)` gives the organic outline; its light, shade and reflex are slivers of that outline. Enamel: body gradient, edge shade and light, one highlight cut from the outline, bounce. `relief='planar'` drops the cast shadow and far-edge shade. | Without blur filters Liquid Chrome loses its soft turns: use Soft Polished Metal or enamel. |
| HTML and CSS | `m-soft-polished-metal` is one linear gradient (light field, soft horizon, shade, floor) under a specular line, a bounce and a small glint; the horizon is level and does not turn down at the sides. `m-liquid-chrome` layers gradients for the near-side light, champagne, fold, specular line and reflex. `m-glossy-enamel` draws its corner highlight in `::before`; set `--m-tint` for body color. Use inline SVG for a hero. | `forced-colors`: border only. |
| Canvas, WebGL | Canvas: the same gradients and clipped paths. Shader: sample a small painted environment strip (warm light, specular edge, neutral shade, floor) by the reflected normal; a matcap texture does the same job. | Static gradients as above. |
| Figma, vector tools | Neutral gradient fill; the warm field and the bounce as blurred vector shapes inside a clip group; a white stroke with faded ends on the horizon. Liquid Chrome: pen-tool outline, blurred copies of the outline offset inside a mask. | Enamel: two fills, no effects. |
| PPTX | Enamel: gradient fill plus one small semi-transparent white shape for the highlight; text stays native. Soft Polished Metal: one gradient fill (light field, horizon, shade, floor) plus a white line. Liquid Chrome needs blur: place it as an SVG or picture and keep its label as a native text box. | Enamel, or Satin Metal from the matte family. |
| Image model | "softly polished silver metal [object], calm neutral studio, one large softbox above, bright silver with a pale champagne tone where the light falls off, one crisp highlight edge, light neutral gray shading, no black bands, no gold, no iridescence, neutral light gray seamless background". Ask for no lettering. | Not applicable: regenerate. |

At tint strength 0 the champagne tones become equal-luminance grays: the reflection keeps its shape and the metal reads as plain silver.

## Reject

- Near-black bands, or a flat gray gradient with a white stripe.
- A uniform beige, yellow or gold cast; shaded regions that read brown; a muddy gray face.
- Warmth that only appears at large size.
- Stacked borders, a bevel band, an inset screen or repeated stripes.
- Reflections in more than one hue, or a colored glow around the edge.
- A label, icon or data mark drawn straight on a reflective metal face.
- Several polished objects with highlights on different sides.
- Gloss on a chart, a table or a long text panel.
