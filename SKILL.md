---
name: matter-design
description: Design or restyle scientific figures, architecture diagrams, charts, slides, interfaces, dashboards, hardware visuals, icons and brand artwork. Choose Matte, Polished, Glassy or Flat surfaces by role. Not for prose or code-only changes.
---

# Matter Design

**Soft Materials. Sharp Information. Subtle Atmosphere.**

Matte is the foundation. Polished and Glassy are added, alone or together, where content, context and hierarchy call for them. The look sits between refined vector graphics, editorial design, tactile UI and minimalist industrial design: dimensional but not photoreal, expressive but not decorative.

- **Matte Foundation:** most surfaces are diffuse and quiet.
- **Material Fidelity:** each preset is recognizable without its label.
- **Diffuse Atmosphere:** the canvas carries broad, soft light, never grain or drama.
- **Sharp Information:** text, data, connectors and icons stay crisp, flat and above every effect.
- **Minimal Geometry:** simple silhouettes, shallow depth, crisp edges.
- **Adaptive Composition:** the layout follows the content, not a template.

Follow the requested style, language and output format. Reuse choices already settled in the project or conversation. Preserve interface actions, labels and states; in figures, preserve values, units, groups, arrow directions and reading order. A visual reference guides appearance; it is not evidence for a claim or permission to copy a logo.

## Workflow

1. **Understand** the content and what the audience must see first. If text suffices and no visual was asked for, write a sentence or a plain table.
2. **Identify** the objects and their relationships: peers, groups, flows, the focal one.
3. **Lay out** form, grouping, reading order and connectors. It must work with every surface Flat.
4. **Choose materials**: one dominant, at most one complement, by role.
5. **Configure** the other axes, each on its own.
6. **Implement** in the target's native, editable primitives.
7. **Render and inspect** at delivery size and at the smallest intended size.
8. **Correct** what the render shows, render again, then report.

Ask only when a wrong guess would change the deliverable; otherwise choose, proceed and state the choice.

## Structure before material

- Information contrast is separate from material contrast. On the composite: at least **7:1 primary text, 4.5:1 secondary text, 3:1 essential graphics and boundaries**. Use darker ink, not thick dark outlines on sculpted surfaces. Contrast mode: Balanced by default, Soft for expressive work, Sharp for scientific diagrams and dense interfaces.
- Three levels: a quiet background and parents; distinguishable functional components; selectively expressive focal objects. Put a stable opaque plate under text where the ground varies.
- White, neutral gray and silver. One or two accents, each with a meaning; a project palette or brand is kept as given.
- **Signature tints** are material temperature, not accents: Matte is porcelain white, Polished is silver with champagne reflected light, Glassy is neutral with ice-blue optical edges. The color sits only in light, edges and thick regions, never as a fill. One strength setting, subtle by default; 0 is the monochrome fallback for publication, print and brand palettes. See [palettes](references/palettes.md).
- **Pictures First**: draw semantic objects, not identical rounded cards. A camera body with a lens, a floating two-plate module with a die, fanned cards for a registry, stacked platters for storage, icon tiles.
- **Minimal 2.5D**: orthographic or subtle axonometric views, shallow depth, soft local contact shadows. No photoreal hardware, thick platforms, dramatic perspective, toy look, heavy bevels or glows.
- Two type sizes, three at most. Charts stay flat and precise.
- No Bento grids, generic dashboards, heavy shadows or clutter. Never prism, iridescent, holographic, rainbow, chromatic dispersion or neon.

## Background

Three modes: **Diffuse Haze** (default; a base tone and broad overlapping light fields), **Silk Gradient** (directional, for covers and hero pages) and **Clean Studio** (one solid neutral, for print, dense interfaces and controlled tests). Each has a light and a dark theme; intensity is set on its own. Keep luminance stable behind information and put variation at the edges. Construction per renderer: [backgrounds](references/backgrounds.md).

## Materials

| Family | Presets | Light does this | Use it for |
|---|---|---|---|
| **Matte** | Soft Clay, Matte Ceramic, Satin Metal | Scatters. No reflection, no view through. | The base of most work: nodes, panels, parts. Safe under text. |
| **Polished** | Soft Polished Metal, Liquid Chrome, Glossy Enamel | Reflects a broad soft light; mid-gray shade, no black bands. | The object to look at: a control, device, bezel or hero. No type on metal. |
| **Glassy** | Silver Glass, Frosted Glass, Liquid Glass | Hides, diffuses or bends the scene behind. | Quiet technical blocks (Silver); layers over a scene (Frosted); a lens or hero (Liquid). |
| Flat | no material | Nothing. | Charts, tables, long text, parents, anything with no reason for a material. |

Materials go on the objects themselves. Read **only** the file for a family you are about to draw: [matte](references/matte.md), [polished](references/polished.md), [glassy](references/glassy.md). Each defines its presets by nine properties and gives recipes and fallbacks per renderer.

Roles, pairings, starting points by kind of work, 2.5D objects, geometry and lighting: [composition](references/composition.md). Neutral tokens and accents when the project has none: [palettes](references/palettes.md).

## Configure

Ten axes are chosen independently: content, layout, geometry, material, background mode, atmospheric intensity, lighting and reflection, palette, information contrast, typography and density. Production work adapts layout to content; controlled tests may share one layout.

## Any renderer, natively

Build with what the target edits: SVG paths and text, CSS on real controls, native slide shapes and text boxes, Figma layers, Canvas or shader code, a prompt for an image model. Do not rasterize an editable diagram, slide or interface to get a material. When a target cannot express a property, use the family file's fallback and say what was dropped. Do not install an engine.

Ready-made, both optional: `tools/matter_svg.py` (`surface`, `plate`, `slabs`, `stack`, `atmosphere`; standard library only) and `assets/matter.css` (`class="m m-<preset>"`, with opaque and forced-colors fallbacks).

## Inspect, then report

Look at the rendered output, not the source. Can you read the values and trace each handoff? Does text fit in the real font? Is the focal object first? Is any face or field fighting its label? Repair and render again. Checklist and regression scenes: [validation](references/validation.md).

Tell the recipient which materials and background were used where and why, what stayed editable, what is baked and needs rebaking after a move, and which fallback applied. If you could not render it, say so and describe the intended treatment, not a verified result.
