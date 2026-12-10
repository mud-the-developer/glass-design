# Composition

Layout, form and material are chosen in that order, and each can change without forcing the others. The reference set shows five different jobs solved five different ways; none of them is a template.

## Layout comes first

Pick the form from the job, before any surface:

- **Overview**: a status table to scan one field across items, or a few figures to recall one result each.
- **Comparison**: gain and cost together, with baseline, units and fixed conditions named.
- **Process or architecture**: group operations by where they happen; label each handoff with what crosses the boundary.
- **Progress**: prior state, this period's action, current finding or limit, next decision, on one line of time.

Worked examples: [choosing the figure](choosing-the-figure.md).

Then tighten:

- Cut text that repeats what a picture shows.
- Two type sizes: one for main labels, one for detail. A third only for a title or one hero number.
- Close up whitespace that separates nothing. Size the canvas to the content.
- Vary the containers. A grid of equal cards says every item matters equally; use it only when that is true. Rows, a table, hairlines or unboxed text are often better.
- No decorative gradients, glows or stock 3D shapes. Every tonal change is a material property, the [background](backgrounds.md), or a change of light with a job.

## Form: three treatments

| Treatment | Drawn as | Choose it when |
|---|---|---|
| **Planar** | Front-facing. Body color, material edge and reflection; a hairline contact shadow at most. No cast shadow, no curvature shade. (`relief='planar'`, `data-relief="planar"`) | Interfaces, dense diagrams, icons, small components. Start here. |
| **Shallow Relief** | The same silhouette with a short cast shadow, subtle edge shade and a restrained highlight. (`relief='shallow'`, the default of the helpers) | A focal object, a control the hand moves, or a size where the material needs room to show |
| **Spatial** | Real layers or an axonometric plate (`layers()`, `plate()`, `Shape(axo=True)`) | Depth is the information: a layered structure, an optical path, a mechanical or hardware relationship |

A material must stay recognizable in Planar form. If it only reads with a shadow under it, the recipe is wrong, not the treatment.

## Semantic objects

The silhouette says what the thing is; the material says what kind of thing it is. `obj(doc, kind, material, x, y, w, h)` in `tools/matter_svg.py` draws each of these in any material. It draws the surfaces and returns the ink that belongs on them (die, pins, blades, cells, icon); add that ink after every surface so it stays above the material. Pass `scene=` (the id from `backdrop()`) when the material is Frosted or Liquid Glass.

| Content | Object (`kind`) |
|---|---|
| Processor, model, chip, compute unit | A square package with pins and a die (`processor`) |
| Camera | A body with a lens bezel and dark optics (`camera`) |
| Sensor, detector | A disc with a sensing aperture (`sensor`) |
| Lens, optical element | A ring holding a glass element (`lens`) |
| Aperture, shutter, selector | A disc with iris blades (`aperture`) |
| Sequence, tokens, frames, features | A row of small capsules in reading order (`tokens`) |
| Weights, matrix, table of values | A thin plate with a grid of cells (`matrix`) |
| Graph, planner, network | Small discs joined by lines (`network`) |
| Storage, logs | Thin rack units, each with a status dot (`store`) |
| Screen, display | A bezel, a flat screen and a foot (`display`) |
| Control, tag, state | A capsule (`capsule`); a round control or a clock is a disc (`disc`) |
| Sheet, layer, window | A thin plate (`plate`) |
| An app icon or a named action | An icon tile (`tile`). Only for that: it is not the fallback for everything else. |

- Keep silhouettes simple: no screws, cables, photoreal hardware, thick platforms, dramatic perspective, heavy bevels or glows.
- One object may change material without changing meaning: a ceramic, a polished and a glass camera are all cameras.
- If nothing in the list fits, prefer a plain circle, capsule, plate or ring, or leave the item as a label. Do not invent a new universal shape.
- A small **pip** (`pip()`, `.m-pip`) in the family color is the one decorative indicator: it carries no meaning and is never a state or an accent.

## Materials by role

| Role | Material | Why |
|---|---|---|
| Canvas | A [background](backgrounds.md) mode | Everything else is judged against it. |
| Parent or group | Secondary Surface with a hairline, or just a hairline | A parent that competes with its children hides the grouping. |
| Text, numbers, chart marks, axes, connectors, arrowheads, icons | Never a material | They are the information. |
| Charts and tables | Flat, on the canvas or on a plain field | A shaded or reflective field changes how values are read. |
| Everything else | By what the thing is: see below | |

Assign a material because of what it says about the object:

- **Matte** for bodies and working surfaces: devices, housings, panels that hold controls. Quiet and safe under text.
- **Polished** for the thing in focus or the thing the hand moves: the processor a figure is about, a switch thumb, a knob, a hero. Enamel carries a label; metal does not.
- **Glassy** for what light passes through or what floats over a scene: optics, windows, overlays, navigation over content, remote or virtual services in a diagram.
- **Flat** when there is no such reason. A whole page may stay Flat.

Rules:

- Matched roles get matched materials, also across the pages of a deck. Say the mapping once, in the caption or the text. In the architecture reference, porcelain bodies are the device and edge-node parts, the one polished body is the model in focus, and glass panes are cloud services.
- Material follows hierarchy: the more important the object, the more material it may carry. Never the reverse.
- Not every component needs one. Count the materials on a page; if most surfaces carry one, remove some.
- If an optional material competes with the content, compare the same layout with only that face Flat and keep the clearer one. A material the user asked for is repaired, not silently removed.

## Composition types

Choose from the content. None of these is the default.

| Type | What it looks like | Reference |
|---|---|---|
| **Matte-dominant** | White bodies and panels on a neutral canvas; one or two polished or glass parts where a role calls for them | `examples/matter/app.html` |
| **Polished-dominant** | One polished object as the hero, everything else flat type and data | `examples/matter/slide.svg` |
| **Glassy-dominant** | Glass elements acting on something behind them: optics, overlays, layered panes | `examples/matter/optics.svg` |
| **Hybrid** | Each family assigned to a class of thing | `examples/matter/architecture.svg` |

Controlled tests are a different kind of artifact: `materials.svg`, `objects.svg` and `materials.html` hold layout fixed on purpose so materials can be compared. Do not copy their grids into production work.

## Starting points

Recommendations, not rules. An explicit request or an approved project baseline wins.

| Work | Start with |
|---|---|
| Scientific figures, technical architectures | Planar objects; Matte Ceramic bodies, one polished focal object, Silver Glass for panes |
| App interfaces, dashboards | Planar; Matte Ceramic panels, Frosted Glass for overlays, polished or enamel controls, flat data |
| Hardware, industrial visuals | Shallow Relief or Spatial; Satin Metal, Soft Polished Metal, Glossy Enamel |
| Presentations, branding | One hero object in Soft Polished Metal or Liquid Glass; flat type |
| Charts, data visualization | Flat with selective accents |

## Geometry

- Radius is a fraction of the shorter side, so a wide pane and a square tile of one material look related. Each preset has a default; an explicit radius wins.
- Keep one radius per role. Depth does not come from rounding more.
- Never stretch a rendered material. Redraw it at the new size, or rims and reflections distort.
- Connectors end on the functional outline of a shape, with the label clear of the arrowhead.

## Lighting

- One light for the whole scene, from above and slightly left. Shadows fall down and slightly right; highlights sit top-left.
- A surface is five separate contributions, tuned one at a time: base color, broad form shading, reflected light or specular, edge and thickness cues, contact shading. Weak definition is fixed in the one that is weak, never by darkening every edge, brightening every highlight or deepening every shadow.
- Detail belongs where the form changes: edge turns, corners, joints. Broad faces stay calm, with clean midtones.
- Edge brightness follows the light: strongest on the lit corner turn, quiet along the sides, a faint reflex on the far side. A highlight takes its shape from the surface it sits on.
- All polished objects reflect one painted studio, so their highlights sit on the same side.
- Shadows stay short. If a shadow is the first thing seen, halve it, or go Planar. Contact shading appears only where parts really meet, darkest at the joint and gone within a few pixels.
- Edge lines keep their weight relative to the object: a small part gets a thinner line, not the same one.
- Place purposeful local features (traces, rays, controls) only where Frosted or Liquid Glass needs real detail to diffuse or bend.

## Density

- Diagrams: about 9 pt minimum at print size; reflow for a narrow column instead of shrinking.
- Interfaces: controls at least 44 × 44 CSS px where space allows, a visible focus ring, and state shown by more than a brighter rim.
- Slides: one claim per slide; the number or picture leads and the chart stays flat.

## Typography

Use the project's typeface. Otherwise a neutral sans (Inter, then the system sans). Weight carries emphasis before size does. Fit text with the real font and check once with a wider substitute; do not rely on autofit. Labels are English unless the artifact is in another language.
