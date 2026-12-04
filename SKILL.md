---
name: glass-design
description: Design readable glass controls and neutral-silver technical diagrams. Use for translucent icon tiles, toolbars, presentation graphics, or print figures when the structure, foreground, and fallback must stay legible. Do not restyle code-only changes or ordinary prose.
---

# Glass Design

Start with the information that must survive a style change. For an interface, list each action, its name, and its states. For a figure, record the groups, labels, directions, values, units, and reading order. Keep explicit project style, language, and output requirements ahead of these defaults.

## Glass over a changing background

Use this material for small controls, not as a filter over a whole screen. The perceived green, blue, or amber belongs to the scene **behind** the tile. The face itself is neutral: it lifts the darkest areas a little and quiets bright areas enough to hold a sharp glyph.

1. Lay out the glyphs before the glass. Use the same optical weight for peers, leave a clear inset around each mark, and use consistent gaps for a row. A larger standalone tile need not imply a selected state.
2. Build back to front: backdrop, neutral translucent face, fine directional rim, foreground. Use a little backdrop blur on the surface only. Keep the top/left reflection fine and let part of the opposite edge recede. Avoid a uniform neon outline, a solid blue tile, or a shadow on every glyph.
3. Use a plain high-contrast glyph with no blur. If it is an action, use a named native control with a visible keyboard focus ring and a target at least 44 by 44 CSS pixels where space allows. For selection, use an actual state with a second cue such as a check, not a brighter rim alone. A decorative tile should not receive keyboard focus.
4. Start with an opaque face. Add backdrop filtering only where supported. Honor a user's opaque or high-contrast preference and keep system colors in forced-colors mode. Verify the mark over both the darkest and lightest regions; aim for at least 3:1 for an essential glyph or boundary and 4.5:1 for normal text. If the backdrop defeats contrast, strengthen the neutral face rather than thickening the glyph.

[Tile stylesheet](assets/glass.css) · [Live material study](examples/tiles.html). The three compositions are scale and background studies, not vendor identities or application states.

## Silver on paper or slides

Use a white or light neutral canvas. Draw actual groups as quiet containers, place their member blocks, then route each connection to its intended endpoint. Separate a return path from the forward flow. Leave space for long labels before adding any shading. Use one main type size and one smaller annotation size unless a title needs a third.

For paper, prefer opaque faces, editable text, dark connectors, and no blur. For projection, a restrained neutral gradient or rim is useful if it separates a block from its parent. Do not put glare or a gradient behind quantitative marks. The [editable diagram](examples/blocks.svg) shows a forward path, a group boundary, and a labeled return path as distinct things.

When accents are wanted, choose **one pair** for the job. Keep both main fills at lightness `0.80` in OKLCH (a color space with separate lightness, chroma, and hue). For example, `oklch(80% 0.08 245)` and `oklch(80% 0.08 80)` give a cool/warm pair. These are options, not selected branding. Keep ink and functional boundaries independently dark. Pair color with shape, line pattern, or a direct label: equal-lightness fills are not a reliable distinction in grayscale.

## Deliver and check

Use the destination's native controls or editable vector and plotting tools. Reuse a graph or chart renderer only if it preserves the source; this skill does not install external engines. Keep existing values, units, labels, arrow directions, and group memberships. Never treat a visual reference as a source of technical claims or logos to copy.

Inspect the actual output at its smallest intended size. For controls, test keyboard focus, zoom, light and dark backdrops, and the opaque fallback. For diagrams, trace each arrow, check label clearance and inspect the final export in grayscale. Deliver the editable source where useful; for a complex figure, explain its reading order outside the graphic. Say which states and formats you actually checked.
