---
name: matter-design
description: Design or restyle scientific figures, architecture diagrams, charts, slides, interfaces, dashboards, hardware visuals, icons and brand artwork. Choose Matte, Polished, Glassy or Flat surfaces by role. Not for prose or code-only changes.
---

# Matter Design

**Matte. Polished. Glassy.** Material-driven, visually expressive, structurally precise.

Matte is the foundation. Polished and Glassy are added, alone or together, where content, context and hierarchy call for them. The result should feel refined, tactile and precise, never decorative or futuristic.

**Soft Materials, Sharp Information.** Use a quiet, solid matte canvas (no global diagonal background shading) and separate information contrast from material contrast. High contrast sharpens ink, connectors, data marks and functional boundaries — never slap uniform thick dark outlines onto sculpted material surfaces. Subdue parent containers with quiet tonal steps and subtle hairlines; give functional elements and focal objects material-specific edge construction so each family is recognizable without its label. Choose contrast independently of finish: Balanced by default, Soft for expressive work, Sharp for scientific diagrams and dense interfaces. On the actual composite target at least **7:1 primary text, 4.5:1 secondary text, 3:1 essential graphics and functional boundaries** in every mode. Strengthen hierarchy and edges before effects; remove an effect rather than lose information.

Follow the requested style, language and output format. Reuse choices the project or this conversation already settled; do not ask again or reload a reference you have read. Preserve interface actions, labels and states; in figures, preserve values, units, groups, arrow directions and reading order. A visual reference guides appearance; it is not evidence for a claim or permission to copy a logo.

## Workflow

1. **Understand** the content and what the audience must see first. If no visual was asked for and text suffices, write a sentence or a plain table.
2. **Identify** the objects and their relationships: peers, groups, flows, the focal one.
3. **Lay out** the structure: form, grouping, reading order, connectors. It must work with every surface Flat.
4. **Choose materials**: one dominant, at most one complement, by role.
5. **Configure** palette, typography, geometry, lighting and density, each on its own.
6. **Implement** in the target's native, editable primitives.
7. **Render and inspect** the real output at delivery size and at the smallest intended size.
8. **Correct** what the render shows, render again, then report.

Ask a question only when a wrong guess would change the deliverable; otherwise choose, proceed and state the choice.

## Structure before material

- White, neutral gray and silver surfaces. Accents are few and mean something; a project palette or brand is kept as given.
- **Pictures First**: represent meaningful devices, sensors, models, processors and storage through coherent visual objects and crisp icons rather than text-only rounded rectangles. Two type sizes, a third only for a title. No whitespace that separates nothing.
- Text, charts, data marks, connectors and icons stay sharp, editable and outside every material effect.
- Material reinforces hierarchy: peers look alike, and the focal object may carry more.
- Avoid repeated card grids (Bento), heavy shadows, decorative gradients, glows, the generic AI look and clutter.
- Never use prism, iridescent, holographic or rainbow effects, strong neon or color fringes.

## Materials

| Family | Presets | Light does this | Use it for |
|---|---|---|---|
| **Matte** | Soft Clay, Matte Ceramic, Satin Metal | Scatters. No reflection, no view through. | The base of most work: nodes, cards, panels, parts. Safe under text. |
| **Polished** | Mirror Chrome, Liquid Chrome, Glossy Enamel | Reflects a bright window and a dark room. | The object to look at: a control, device, bezel or hero. No type on chrome. |
| **Glassy** | Silver Glass, Frosted Glass, Liquid Glass | Hides, diffuses or bends the scene behind. | Quiet technical blocks (Silver); layers over a live scene (Frosted); a lens or hero (Liquid). |
| Flat | no material | Nothing. | Charts, tables, long text, parents, and anything with no reason for a material. |

Each preset is defined by nine properties: roughness, metallicity, transmission, specular reflection, edge lighting, geometry, texture, shadow, and thickness. Read **only** the file for a family you are about to draw: [matte](references/matte.md), [polished](references/polished.md), [glassy](references/glassy.md). Each has construction recipes and fallbacks per renderer.

Starting points, not rules; an explicit request or approved baseline wins:

- Scientific figures, architectures: Matte Ceramic, Soft Clay, Silver Glass.
- Apps, dashboards: Matte Ceramic, Frosted Glass, Satin Metal.
- Hardware, industrial: Satin Metal, Mirror Chrome, Glossy Enamel.
- Presentations, branding: Matte Ceramic, Liquid Chrome, Liquid Glass.
- Charts, data visualization: Flat with selective accents.

Do not force a material onto content that gives no reason for one. Roles, pairings, geometry, lighting and density: [composition](references/composition.md). Neutral tokens and accent pairs when the project has no palette: [palettes](references/palettes.md).

## Any renderer, natively

Build with what the target edits: SVG paths and text, CSS on real controls, native slide shapes and text boxes, Figma layers, Canvas or shader code, a prompt for an image model. Do not rasterize an editable diagram, slide or interface to get a material. When a target cannot express a property, use the family file's fallback and say what was dropped. Do not install an engine.

Ready-made, both optional: `tools/matter_svg.py` (`surface(doc, material, shape)`, standard library only) and `assets/matter.css` (`class="m m-<preset>"`, with opaque and forced-colors fallbacks).

## Inspect, then report

Look at the rendered output, not the source. Can you read the values and trace each handoff? Does text fit in the real font? Is the focal object first? Is any face fighting its label? Repair and render again. Checklist and the regression scenes: [validation](references/validation.md).

Tell the recipient which materials were used where and why, what stayed editable, what is baked and needs rebaking after a move, and which fallback applied. If you could not render it, say so and describe the intended treatment, not a verified result.
