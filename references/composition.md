# Composition

Seven things are chosen separately: layout, material, palette, geometry, lighting, typography and density. Changing one must not force another. The regression scenes prove it: `tools/matter_svg.py` draws one architecture diagram and one slide, and `examples/matter/app.html` one interface, in three families with nothing else changed.

## Layout comes first

Pick the form from the job, before any surface:

- **Overview**: a status table to scan one field across items, or a few cards to recall one result each.
- **Comparison**: gain and cost together, with baseline, units and fixed conditions named.
- **Process or architecture**: group operations by where they happen; label each handoff with what crosses the boundary.
- **Progress**: prior state, this period's action, current finding or limit, next decision, on one line of time.

Worked examples: [choosing the figure](choosing-the-figure.md).

Then tighten:

- **Pictures First**: represent meaningful devices, sensors, models, processors and storage with coherent visual objects and crisp icons rather than text-filled rounded rectangles. Cut text that repeats what the picture shows.
- Two type sizes: one for main labels, one for detail. A third only for a title.
- Close up whitespace that separates nothing. Size the canvas to the content; do not centre a small diagram on a large page.
- Vary the containers. A grid of equal rounded cards (Bento) says every item matters equally; use it only when that is true. Rows, a table or unboxed text are often better.
- No decorative gradients, glows or stock 3D shapes. Every tonal change is either a material property or a change of light with a job.

## Assign materials by role

| Role | Material | Why |
|---|---|---|
| Canvas | Quiet solid matte Canvas (`#E3E6EA`); pure white when publication requires it. No global diagonal shading. | Everything else is judged against it. |
| Parent or group | Subdued matte surface (`#EFF2F5` / `#F7F8FA`) with a subtle hairline boundary | A parent that competes with its children hides the grouping. |
| Peers (nodes, cards, panels) | The **dominant** material, identical on every peer | Likeness shows they are the same kind of thing. |
| Focal object, control or hero | The **complement**, on one to three shapes | Difference shows where to look or what to touch. |
| Text, numbers, chart marks, axes, connectors, arrowheads, icons | Never a material | They are the information. Keep them sharp, editable and above every effect. |
| Charts and tables | Flat field, at most a hairline frame | A shaded or reflective field changes how values are read. |

Rules:

- One dominant material and at most one complement per scene. Flat does not count.
- Material follows hierarchy: the more important the object, the more material it may carry. Never the reverse.
- Matched roles get matched finishes, also across the pages of a deck.
- Any pairing is allowed, across families too. Quiet pairs: Matte Ceramic with Soft Clay; Matte Ceramic with Silver Glass. Contrast pairs: Matte Ceramic with Mirror Chrome; Glossy Enamel with Liquid Chrome; Frosted Glass with Liquid Glass; Satin Metal with Glossy Enamel.
- If the content gives no reason for a material, leave it Flat. A whole page may stay Flat.
- If an optional material competes with the content, compare the same layout with only that face Flat and keep the clearer one. A material the user asked for is repaired, not silently removed.

## Starting points

Recommendations, not rules. An explicit request or an approved project baseline wins.

| Work | Start with |
|---|---|
| Scientific figures, technical architectures | Matte Ceramic, Soft Clay, Silver Glass |
| App interfaces, dashboards | Matte Ceramic, Frosted Glass, Satin Metal |
| Hardware, industrial visuals | Satin Metal, Mirror Chrome, Glossy Enamel |
| Presentations, branding | Matte Ceramic, Liquid Chrome, Liquid Glass |
| Charts, data visualization | Flat with selective accents |

## Geometry

- Radius is a fraction of the shorter side, so a wide pane and a square tile of one material look related. Each preset has a default; an explicit radius wins.
- Keep one radius per role. Depth does not come from rounding more.
- Never stretch a rendered material. Redraw it at the new size, or rims and reflections distort.
- Leave room inside a surface: labels at least 0.12 s from the edge, clear of rims and reflection lines.
- Connectors end on the functional outline of a shape, with the label clear of the arrowhead.

## Lighting

- One light for the whole scene, from above and slightly left unless the scene says otherwise. Shadows fall down and slightly right; highlights sit top-left.
- Keep the global canvas quiet and solid matte; do not slash a decorative diagonal tone wave across the page. Place purposeful local features (traces, pads, controls) only where a transmitting Glassy surface needs real detail to diffuse or bend.
- Shadows stay short. If a shadow is the first thing seen, halve it.
- On paper or in grayscale, drop cast shadows before anything else.

## Density

- Diagrams: about 9 pt minimum at print size; reflow for a narrow column instead of shrinking.
- Interfaces: controls at least 44 × 44 CSS px where space allows, a visible focus ring, and state shown by more than a brighter rim.
- Slides: one claim per slide; the number or picture leads and the chart stays flat.

## Typography

Use the project's typeface. Otherwise a neutral sans (Inter, then the system sans). Weight carries emphasis before size does. Fit text with the real font and check once with a wider substitute; do not rely on autofit. Labels are English unless the artifact is in another language.
