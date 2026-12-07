# Read the renders

![Controlled material comparison on three backgrounds.](../examples/material-atlas.png)

Compare **within a background** first. The silhouette and icon are controls in this experiment, not new designs for each mode. Track one background feature as it crosses the boundary: Silver hides it while keeping the block edge legible; Frosted spreads it while retaining the broad field color; Optical bends it near the edge. Then compare **within a mode** on light, dark, and colored fields. On Optical, the reflecting side should respond to the illumination. Ink polarity may change for legibility; icon geometry should not.

## One background edge in a working diagram

![Irrigation loop: a single soft boundary crosses a silver soil probe, frosted controller and optical pump.](../examples/greenhouse.png)

Trace the solid signal and water paths first: the controller enables the pump only when the soil is dry and the tank has water. Water goes to the roots; the dashed return is moisture feedback to the soil probe, not another pipe. Then follow the **unstroked** boundary between the two background tones. It disappears behind the soil probe, widens below the logic symbol, and turns inward at the pump's lower corner. If you notice the scenery before the arrows, lower the difference between the tones. If the two transparent materials look alike, narrow the transition or move it toward a curved rim before changing the presets.

The [standalone vector drawing](../examples/greenhouse.svg) keeps the backdrop shape, text, icons and connectors editable. The glass faces and their casts are local raster samples, not live effects. [Move a pump in a presentation and refresh the sample](moving-a-pane.md) to check both the connector endpoints and the restored background edge.

For a **light presentation**, inspect the [worked slide](light-slides.md) separately from this diagram: the mint field should recede while the headline and editable values lead. Open the saved presentation, edit a long label and render it again; an image exported by the authoring script alone does not test the editor.

## Optical targets: compare at the same size

![Three authored lighting studies; each shows the unoccupied scene next to the same scene behind glass.](../examples/optical-scenes.png)

Compare the center, curved lip and least-lit corner with the clean scene. All three environments and glyphs on this public plate are drawn from scratch. When the user supplies a target, put **that original** beside the actual render at the same scale instead. Do not reuse its artwork or logos.

| Composition | What to look for |
|---|---|
| Single display | Follow the change in illumination into and around the face. The rim grows brighter in places and recedes in others; a reflection must not obscure the glyph. |
| Four peer tiles | Keep their geometry and spacing consistent. Their density, transmitted hue and rim response should follow the **local** backdrop, not four identical tinted fills. |
| Isolated bolt | Look for color carried through the body, a softly shaded inner edge and a slender, interrupted reflection. An emissive outline is not refraction. |

## Frosted Glass: measure blur against a veil

Open the [blur calibration](../examples/blur-calibration.html) directly in a browser. No server is needed. The clean control marks the same sample area without treating it. **Veil only** reduces contrast but does not diffuse. **Native backdrop blur** asks the browser to sample what is actually behind the pane; support for the CSS syntax does not prove it rendered. **Registered scene blur** blurs an aligned copy of the known scene, clips it to the pane, then adds the same veil. It cannot pick up other objects placed behind the pane; re-register the copy if the scene layout changes. Both render the foreground separately. An unavailable filter is reported and shown as opaque, not swapped for the other method.

1. **Hold other variables fixed.** Use the same browser, viewport, zoom and pixel ratio with opaque panes off. Hide sample ink and capture the renders at 25%, 50% and 75%. Use the same scene-relative coordinates in each sample. Look for a wider light–dark transition under the blurred panes as the edge moves; the scene immediately outside the outline should stay sharp.
2. **Separate fine detail from broad color.** In the pane interior, away from the outline and the moving edge, take a vertical pixel trace across several 8 CSS px stripe periods. Convert pixels to [relative luminance](https://www.w3.org/TR/WCAG22/#dfn-relative-luminance). For each dark stripe, compare its mean with the mean of the two neighboring light stripes to discount the broad gradient. Average the absolute differences and divide by the same measurement in **Veil only**. A working blur should measure well below the veil baseline. Separately average full stripe periods near the warm top and cool bottom, on the same side of the edge. Those mean colors should still differ in the blurred panes but match in the opaque pane. These are diagnostic comparisons, not universal pass thresholds.
3. **Check the foreground and fallbacks.** With ink visible, locate glyph strokes and letters on the bright side, dark side and across the edge. Use the solid ink color, not antialiased edges, and measure immediately adjacent background pixels or use the matching ink-hidden screenshot for the pixels under those strokes. Report the lowest local ratio, not the ratio against the average pane color. [WCAG 2.2](https://www.w3.org/WAI/WCAG22/Techniques/general/G18) uses 4.5:1 for ordinary text; [meaningful graphics](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html) generally need 3:1 against adjacent colors. This sample glyph is decorative, but the same local check is useful. Repeat at the smallest intended size and with opaque surfaces. Reduced transparency and more contrast turn off the treatments; forced colors hides the calibrated scene altogether. Local spot checks are not a conformance audit.

## Accept or repair

![Deliberate material failures contrasted with usable examples.](../examples/material-errors.png)

| Reject this result | Fix it before sign-off |
|---|---|
| Ordinary gray rectangle, chrome stripe, or molded-plastic bevel presented as Silver | Separate the real outline from a fine upper/lower gleam and slightly darker sides. Use one smooth internal field; keep connectors and labels unobstructed. |
| Sharp, merely dimmed background presented as Frosted | Diffuse an actual scene sample. Change the backdrop: color should change while fine detail softens inside the face. |
| Flat translucent card, uniform luminous border, or highlight on the unlit side presented as Optical | Trace the sampled feature, then isolate edge displacement, thickness and the incident light. Move the light or object; the rim should not remain a fixed stencil. |
| Heavy shadow, glow or grain competing with a glyph | Reduce the offending layer, not the label. Verify foreground contrast against the actual composite, both in the brightest region and in the fallback. |
| Beautiful at 400% zoom, featureless or busy at delivery size | Inspect at native display size and the smallest intended size. Simplify the edge lighting or enlarge/reflow the component; do not shrink labels to save a layout. |

**Application checks**

- **Silver:** Trace the [measurement diagram](../examples/blocks.svg) in grayscale: group membership, arrow endpoints and dashed return must survive. At 150 mm wide its smallest label is about 9.3 pt. Reflow for a narrower column rather than treating that proof as universal.
- **Frosted:** In the [functional study](../examples/tiles.html), switch the backdrop, navigate by keyboard and toggle opaque surfaces. Test the actual composite: aim for at least 3:1 for essential glyphs and control boundaries and 4.5:1 for ordinary text. Give actions a visible focus ring and a target of at least 44 × 44 CSS pixels where space allows. Show selection with an actual state and a second cue, not a brighter rim alone. Decorative peers are not tab stops.
- **Optical:** Check the center, the curved lip and the least-lit corner against the source at the same size. A desirable glint does not excuse a lost glyph. Inspect the export after a correction; record the consequential mismatch and what changed, or say why the render could not be inspected.

**Recreate the three material plates:** `python3 tools/render_materials.py --output-dir /tmp/glass-plates` needs Python, NumPy and Pillow 10.1 or newer. It uses no reference images or network access. To export the separate, static greenhouse example, open the linked vector drawing or run `rsvg-convert examples/greenhouse.svg -o /tmp/greenhouse.png` from the skill folder.

**Optional local comparison with the original three targets:** pass `--reference-dir /path/to/targets --output-dir /tmp/glass-private` to the same Python tool. This specific layout expects three 260 × 120 PNGs named `01-display.png`, `02-icon-row.png`, and `03-bolt.png`. Keep both directories outside the skill checkout. It masks each target's tiles, estimates the hidden backdrop from surrounding pixels, and draws new glyphs over that estimate. Unlike the public plate, `optical-reference-comparison.png` includes the supplied images; keep it local unless redistribution is cleared. For other targets, compare the export and original directly rather than applying these masks.
