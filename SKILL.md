---
name: glass-design
description: Design Silver Glass for scientific figures and slides, Frosted Glass for readable interfaces and panels, and Optical Glass for refractive icons, hero art, and high-fidelity compositions. Select the material by role, preserve the source, and inspect the actual render. Not for prose or code-only changes.
---

# Glass Design

Start with the information that must survive a style change. For an interface, list each action, its name, and its states. For a figure, record the groups, labels, directions, values, units, and reading order. Keep explicit project style, language, and output requirements ahead of these defaults.

## Compose before styling

Reuse an approved layout when it answers the reader's question. Otherwise choose the form before the material:

| What does the reader need to know? | Form |
|---|---|
| What's next across projects? What should I remember about each one? | Align shared fields in a status table for scanning down a column. Use cards for a distinct takeaway per project. Add a small chart only when its comparison leads the discussion. |
| What improved, and at what cost? | Plot the measurements. Put gain and cost together, name the baseline and units, and say what was held constant. Keep glass off axes, marks and table cells. |
| Where does something change, and what crosses the boundary? | Group operations by where they happen. Label the handoff with what is actually sent and show what the receiver gets. Prefer editable shapes, connectors and labels in slides. |

See [worked examples and final-size checks](references/choosing-the-figure.md). Use a picture when it helps identify a device or action, not as evidence of a relationship. If a plain table or sentence answers the question, do not add a figure just to apply a material.

Fit the composition to the content. Tighten unused space without sacrificing label clearance, control targets, or the separation of unrelated groups. Use two type sizes by default: main labels and supporting detail. Allow a third for a genuine title; use weight and placement for the rest.

Start a diagram on a quiet field. If the glass needs a visible backdrop, carry one soft change in light behind several blocks: Silver hides the edge, Frosted spreads it, and Optical bends it at its rim. Keep arrows and labels sharper and higher in contrast. A plain page is fine for print; use repeating cubes, grids, or stripes only when requested, meaningful, or needed to test a material.

For a **light presentation**, start the slide itself with a pale blue-gray field and a faint mint texture ([backdrop and editable example](references/light-slides.md)). The diagram inside has its own backdrop. Do not texture a source photograph, plot, table or print figure to match the slide. If the texture competes with the contents, reduce it; an explicit background choice still wins.

## Select the surface by its job

| Mode | Prefer it for | What should be visible |
|---|---|---|
| **Silver Glass** | Scientific figures, research diagrams, technical illustrations, light slides | A stable, near-white silver body with quieter lateral rims and fine upper and lower gleams. Dark labels and real boundaries survive printing. |
| **Frosted Glass** | Functional controls, dashboards, information panels | The scene's color and broad light pass through; fine detail behind the surface diffuses. The foreground stays sharp. |
| **Optical Glass** | Hero compositions, premium controls, icon containers, branding | A scene feature bends through the curved edge. Transmission, internal shade, and broken highlights vary across the object and follow the light. There is no fixed bright or dark side. |

These are defaults, not restrictions. Follow explicit instructions first, then reuse the approved project mode. Mix modes only when it clarifies hierarchy: a quiet Frosted parent can hold one Optical control. Keep data fields and dense reading surfaces stable. Use the [material layers and presets](references/materials.md) to construct the chosen mode.

Reuse the user's confirmed accent palette across related designs. If a new accent choice matters and none is settled, ask once; neutral layout can proceed. For the skill's own paired accents, hold both main fills at perceptual lightness `0.80` in OKLCH (a color space separating lightness, chroma, and hue). Do not normalize an explicitly specified palette. Keep ink and boundaries independently readable; encode categories with a label, shape, or line pattern too. Color transmitted from the scene is not a new brand accent.

## Render, compare, and validate

**Select layout → establish visual hierarchy → select material → construct material layers → render → compare with references → refine → validate.**

Use the destination's native controls or editable vector and plotting tools. Reuse a graph or chart renderer only if it preserves the source; this skill does not install external engines. Keep existing values, units, labels, arrow directions, and group memberships. Never treat a visual reference as a source of technical claims or logos to copy.

Open the actual export whenever rendering is available. Compare at the intended size and smallest use; for reference matching, put the target and render side by side at the same scale. Check depth, backdrop interaction, edge lighting, tonal transitions, shadow softness, foreground sharpness, hierarchy, and mode identity. Reject a flat proxy, a uniform luminous outline, an unexplained reflection, or detail that vanishes at use size. Fix the failing layer and render again. If inspection was impossible, say so; source or preset inspection is not visual verification.

For Optical Glass, compare with the user's supplied targets first; otherwise use the [authored lighting studies and visual guide](references/visual-review.md). Load the [renderer notes](references/renderers.md) only for the destination at hand. Disclose baked or missing effects and what remains editable.
