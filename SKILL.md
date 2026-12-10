---
name: matter-design
description: Design or restyle scientific figures, architecture diagrams, charts, slides, interfaces, dashboards, hardware visuals, icons and brand artwork. Choose Matte, Polished, Glassy or Flat surfaces by role. Not for prose or code-only changes.
---

# Matter Design

**Matte. Polished. Glassy.**

Distinct Materials. Minimal Forms. Sharp Information.

A material design system: three material families, each with its own color and its own way of handling light, on simple modern geometry. It is not a 2.5D illustration style, a skeuomorphic UI kit or a set of decorated rounded rectangles.

Follow the requested style, language and output format. Reuse choices already settled in the project or conversation. Preserve interface actions, labels and states; in figures, preserve values, units, groups, arrow directions and reading order. A visual reference guides appearance; it is not evidence for a claim or permission to copy a logo.

## Principles

1. **Material identity.** Each family is recognizable without a label, by color and by surface behavior.
2. **Minimal geometry.** Circles, capsules, thin plates, clean silhouettes. Depth only where it informs.
3. **Semantic form.** A shape says what the thing is: a processor, a lens, a sequence of tokens.
4. **Information clarity.** Text, data, icons and connectors stay flat, sharp and above every effect.
5. **Purposeful material.** A surface gets a material when the material says something. The rest stays Flat.

## Workflow

1. **Understand** the content and what the audience must see first. If text suffices and no visual was asked for, write a sentence or a plain table.
2. **Lay out** form, grouping, reading order and connectors. It must work with every surface Flat.
3. **Choose forms**: the semantic object for each thing, and its treatment (Planar, Shallow Relief, Spatial).
4. **Choose materials** by role. Decide what the composition is: matte-dominant, polished-dominant, glassy-dominant or hybrid.
5. **Build** in the target's native, editable primitives.
6. **Render and inspect** at delivery size and at the smallest intended size. Correct what the render shows, render again, then report.

Ask only when a wrong guess would change the deliverable; otherwise choose, proceed and state the choice.

## Materials

| Family | Identity | Light does this | Presets | Typical roles |
|---|---|---|---|---|
| **Matte** | Porcelain white | Scatters. No reflection, no view through. | Soft Clay, Matte Ceramic, Satin Metal | Bodies, panels, parts; safe under text |
| **Polished** | Champagne silver | Reflects one large soft light: warm where lit, neutral in shade, no black bands. | Soft Polished Metal, Liquid Chrome, Glossy Enamel | The object to look at or to touch. No type on metal. |
| **Glassy** | Ice blue | Hides, diffuses or bends the scene: near-neutral centre, cool lateral edges, bright upper and lower rims. | Silver Glass, Frosted Glass, Liquid Glass | Panes and technical blocks (Silver); layers over a scene (Frosted); lenses and optics (Liquid) |
| Flat | none | Nothing. | | Charts, tables, long text, parents, anything with no reason for a material |

- The family color is part of the material, placed where that material holds color: across Matte bodies, in the lit midtones and edges of Polished, in the edges and thick regions of Glassy. It is never one overlay. Semantic accents, brand colors and states are separate and keep their own meaning.
- One setting scales it: tint strength 1 is the identity, 0 is the monochrome fallback for publication, print and brand palettes. Details: [palettes](references/palettes.md).
- Soft Polished Metal is the standard metal; Liquid Chrome is the expressive one, used sparingly.
- Read **only** the file for a family you are about to draw: [matte](references/matte.md), [polished](references/polished.md), [glassy](references/glassy.md).

## Form

| Treatment | What it is | Use it for |
|---|---|---|
| **Planar** | Front-facing; no cast shadow, no curvature shade. Material shows in color, edge and reflection. | Interfaces, dense diagrams, icons, anything small. The default. |
| **Shallow Relief** | The same form with a short shadow and subtle edge shade. | Focal objects, controls, material distinction at larger sizes |
| **Spatial** | Layers or an axonometric view. | Only when depth is the information: layered structure, optical paths, hardware |

Draw the thing, not a labeled card: processors, cameras and sensors, lenses and apertures, tokens, matrices, networks, displays, stores, and plain circles, capsules, plates and rings. No form is universal; a stacked block is not a default. Objects, roles, composition types and starting points: [composition](references/composition.md).

## Information

- On the composite: at least **7:1 primary text, 4.5:1 secondary text, 3:1 essential graphics and functional boundaries**. Use darker ink, not thick outlines on materials.
- Two type sizes, three at most. Charts and tables are flat and precise.
- No text or data on a reflective, refractive or textured face. Labels sit beside it or on a stable plate.
- Connectors are plain lines that end on a functional outline. A reflection or a ray must never read as one.
- One or two accents, each with a meaning, encoded a second way (shape, dash, label).
- Never prism, iridescent, holographic, rainbow, chromatic dispersion or neon.

## Background

Three modes: **Diffuse Haze** (default; a neutral base with broad, soft light fields), **Silk Gradient** (directional, for covers) and **Clean Studio** (one solid neutral, for print, dense interfaces and controlled tests). The canvas stays neutral so the warm and cool families read. Construction, themes and intensity: [backgrounds](references/backgrounds.md).

## Any renderer, natively

Build with what the target edits: SVG paths and text, CSS on real controls, native slide shapes and text boxes, Figma layers, Canvas or shader code, a prompt for an image model. Do not rasterize an editable diagram, slide or interface to get a material. When a target cannot express a property, use the family file's fallback and say what was dropped. Do not install an engine.

Ready-made, both optional: `tools/matter_svg.py` (`surface`, `obj`, `layers`, `atmosphere`; standard library only) and `assets/matter.css` (`class="m m-<preset>"`, `data-relief`, with opaque and forced-colors fallbacks).

## Inspect, then report

Look at the rendered output, not the source, at full and reduced size. Can you read the values and trace each handoff? Is each material recognizable without its label, and still in grayscale? Is the focal object first? Is any face fighting its label? Repair and render again. Checklist and reference set: [validation](references/validation.md).

Tell the recipient which materials and background were used where and why, what stayed editable, what is baked and needs rebaking after a move, and which fallback applied. If you could not render it, say so and describe the intended treatment, not a verified result.
