# Glassy in raster: tuning, baking and calibration

A deep dive for the optional Python renderer (`tools/render_materials.py`), which bakes Silver, Frosted and Liquid Glass faces as pixels for slides and static figures. Read [glassy.md](glassy.md) first; come here only to tune presets, bake a pane or calibrate blur. The preset key `liquid` was named `optical` before the Matter Design refactor.

To compare materials, follow one recognizable background edge through the component. **Silver** largely hides it. **Frosted** spreads it while retaining the broad scene color. **Liquid** shifts its position near the curved rim while leaving much of the center transmissive. Lowering a rectangle's opacity does none of those jobs. A thin test line can help calibrate the effect; the finished diagram need not carry a pattern.

A useful way to think about one point on the face: sample the clean scene at a coordinate offset by the edge shape, with the chosen diffusion. Mix local detail with broad illumination, then add the body veil, inner shade, and reflected light. Draw the foreground last. Flat media can approximate those steps with registered layers; no particular shader is required.

For a rectangular pane, the **shorter side** sets rim width, shadow softness, diffusion, displacement and the default corner radius. The center-to-edge light and thickness fields follow each axis separately. Do not stretch a rendered square: the rim along the long dimension will thicken and its backdrop will no longer register. Use the chosen radius directly; there is no fixed slide-point cap.

## Layer stack, from back to front

**Essential** means the cue must survive the export, not that it needs a separate graphic object. **Restrained** means suppress it where it competes with the information. **Optional** means omit it unless it improves the result at its real size.

| Layer | Silver Glass | Frosted Glass | Liquid Glass |
|---|---|---|---|
| 1. Environment and illumination | **Essential:** establish the white page or light slide. | **Essential:** identify the backdrop and its lightest region. | **Essential:** identify the light source, bright bands and colored neighbors. |
| 2. Background sampling and transmission | **Restrained:** opaque for print; keep data out of the material. | **Essential:** transmit broad changes in hue and luminance. | **Essential:** sample the actual environment or a registered clean copy. Vary transmission across the face. |
| 3. Refraction or diffusion | **Restrained:** no displaced labels, lines or data. | **Essential:** diffuse fine detail without erasing the broad scene. | **Essential:** offset the sampled scene across a curved thickness profile; keep the interior clearer than the edge. |
| 4. Tint and surface density | **Essential:** neutral near-white body. | **Essential:** a light- or dark-adapted veil for usable contrast. | **Essential:** light density in the core, more at grazing edges; allow a little nearby color to bleed into the glass. |
| 5. Internal shading and depth | **Essential:** one smooth, shallow tonal transition. | **Restrained:** soft shading, not a second panel inside the first. | **Essential:** a soft inner shade separates the transmitting center from the thickness of the edge. |
| 6. Edge thickness and optical rims | **Essential:** slim luminous upper/lower edges and slightly darker sides, separate from the functional outline. | **Essential:** a fine, partly reflective boundary. | **Essential:** a nonuniform rim that changes around the contour with the incident light. |
| 7. Directional specular reflections | **Restrained:** no chrome stripe, molded bevel, or hot spot over a label. | **Restrained:** one broad, low-intensity reflection. | **Essential:** localized reflections; leave part of the perimeter quiet. Changing the light should move the highlight. |
| 8. Microtexture | **Optional:** normally absent, especially in print. | **Optional:** very fine grain, never a substitute for diffusion. | **Optional:** restrained, surface-bound grain. Turn it off if it flickers, bands, or dirties the icon. |
| 9. Sharp foreground | **Essential:** text, ports, axes and arrows stay editable where possible. | **Essential:** content, state and focus are outside the blurred layer. | **Essential:** composite icons and type after all displacement, shading and grain. |

## Tuning controls

The [machine-readable presets](presets.json) are starting points, not measured optical constants. The table gives working intervals. Let the final-size render override a number. Lengths are fractions of the shorter component side **s**: `0.02` is two drawing units on a 100-unit tile. Other strengths are normalized 0–1 artist controls. Native blur sliders, physical units, and color pipelines are not interchangeable.

| Preset field | Silver | Frosted | Liquid | What to tune in the output |
|---|---|---|---|---|
| `transmission` | 0–0.15 | 0.55–0.95 | 0.75–1 | Amount of local scene detail retained versus broad ambient light **before** the veil. |
| `opacity` | 0.85–1; print 1 | 0.18–0.65 | 0.03–0.35 | Coverage of the body tint, not opacity of the whole object. It is not `1 − transmission`. |
| `diffusion` | 0–0.025 s | 0.04–0.18 s | 0–0.05 s | Effective sampling-blur radius. Widen it if Frosted still shows sharp backdrop lines. |
| `refraction_strength` | 0 for print | 0–0.02 s | 0.03–0.18 s | Lateral displacement budget. Follow a line crossing the rim; do not double the whole image. |
| `material_tint` | neutral near-white | neutral veil, light or dark | weak effective scene-related bias | The sRGB swatch is mixed into the body, not painted over it. Even a deep slate swatch should contribute little: if a warm backdrop still reads blue, reduce the tint's contribution. |
| `rim_thickness` | 0.005–0.035 s | 0.005–0.035 s | 0.01–0.075 s | Width of the edge treatment, distinct from an accessibility or connector boundary. |
| `rim_luminance` | 0.15–0.60 | 0.10–0.50 | 0.15–0.90 | Reflection strength relative to the scene, not an absolute white border. |
| `internal_shading` | 0.04–0.22 | 0.03–0.22 | 0.08–0.40 | Amount of inner shade. Keep the central reading field quiet. |
| `specular_intensity` | 0.02–0.25 | 0.04–0.30 | 0.18–0.85 | Strength of localized highlights. Lower it before sacrificing a mark's contrast. |
| `light_direction` | keep the Silver rim signature | follow broad illumination | follow the scene per object or shot | Direction **toward the source**, clockwise from screen right (90° down). An explicit angle wins; otherwise read the local clean scene, falling back to the preset if it gives no reliable direction. |
| `surface_roughness` | 0.40–0.90 | 0.55–1 | 0.05–0.45 | Higher values broaden/soften reflections. Roughness is not a request to blur foreground text. |
| `microtexture_intensity` | 0–0.005 | 0–0.015 | 0–0.02 | Fine grain amplitude. Default to zero if it cannot be resolved cleanly. |
| `corner_radius` | 0.06–0.25 s | 0.10–0.32 s | 0.10–0.32 s | Match geometry across comparisons; do not try to create depth by rounding more. |
| `shadow_softness` | 0–0.07 s | 0.015–0.12 s | 0.015–0.14 s | Spread/softness of the contact shadow, not its darkness. Usually omit the cast shadow for paper. |

Tune in order: scene and silhouette → transmission and veil → diffusion **or** displacement → thickness and light → foreground contrast. If the mode is wrong, fix the optical cue first. More glow will not turn Frosted into Liquid.

## Rendering a pane without flattening its text

The optional Python renderer takes `(x, y, width, height)` in integer image pixels, not `(center_x, center_y, side)`. A square is just a box with equal sides. Supply the clean scene as an RGB array of floats from 0 to 1. If the pane sits on an opaque group panel, paint that panel into the clean scene first; do not sample a finished neighboring card or its text.

```python
layers = surface_layers(scene, (80, 50, 360, 140), 'liquid', presets['liquid'])
```

`layers.body` is the unmasked, scene-colored face at the box size. In a vector editor use it as the native rounded shape's picture fill; in a raster composite clip it once with `layers.mask`. Place `CAST_COLOR` at `layers.shadow_origin` using `layers.shadow_alpha` for opacity, **behind** the face. `surface(...)` gives the finished composite instead. Both accept `radius=` in pixels and `illuminated_from=` in degrees; omitting the angle requests scene lighting, not a fixed upper-left light.

## Read the raster renders

![Controlled material comparison on three backgrounds.](../examples/material-atlas.png)

Compare **within a background** first. The silhouette and icon are controls in this experiment, not new designs for each mode. Track one background feature as it crosses the boundary: Silver hides it while keeping the block edge legible; Frosted spreads it while retaining the broad field color; Liquid bends it near the edge. Then compare **within a mode** on light, dark, and colored fields. On Liquid, the reflecting side should respond to the illumination. Ink polarity may change for legibility; icon geometry should not.

## One background edge in a working diagram

![Irrigation loop: a single soft boundary crosses a silver soil probe, frosted controller and liquid pump.](../examples/greenhouse.png)

Trace the solid signal and water paths first: the controller enables the pump only when the soil is dry and the tank has water. Water goes to the roots; the dashed return is moisture feedback to the soil probe, not another pipe. Then follow the **unstroked** boundary between the two background tones. It disappears behind the soil probe, widens below the logic symbol, and turns inward at the pump's lower corner. If you notice the scenery before the arrows, lower the difference between the tones. If the two transparent materials look alike, narrow the transition or move it toward a curved rim before changing the presets.

The [standalone vector drawing](../examples/greenhouse.svg) keeps the backdrop shape, text, icons and connectors editable. The glass faces and their casts are local raster samples, not live effects. [Move a pump in a presentation and refresh the sample](moving-a-pane.md) to check both the connector endpoints and the restored background edge.

For a **light presentation**, inspect the [worked slide](light-slides.md) separately from this diagram: the mint field should recede while the headline and editable values lead. Open the saved presentation, edit a long label and render it again; an image exported by the authoring script alone does not test the editor.

## Liquid targets: compare at the same size

![Three authored lighting studies; each shows the unoccupied scene next to the same scene behind glass.](../examples/liquid-scenes.png)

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
| Flat translucent card, uniform luminous border, or highlight on the unlit side presented as Liquid | Trace the sampled feature, then isolate edge displacement, thickness and the incident light. Move the light or object; the rim should not remain a fixed stencil. |
| Heavy shadow, glow or grain competing with a glyph | Reduce the offending layer, not the label. Verify foreground contrast against the actual composite, both in the brightest region and in the fallback. |
| Beautiful at 400% zoom, featureless or busy at delivery size | Inspect at native display size and the smallest intended size. Simplify the edge lighting or enlarge/reflow the component; do not shrink labels to save a layout. |

**Application checks**

- **Silver:** Trace the [measurement diagram](../examples/blocks.svg) in grayscale: group membership, arrow endpoints and dashed return must survive. At 150 mm wide its smallest label is about 9.3 pt. Reflow for a narrower column rather than treating that proof as universal.
- **Frosted:** In the [functional study](../examples/tiles.html), switch the backdrop, navigate by keyboard and toggle opaque surfaces. Test the actual composite: aim for at least 3:1 for essential glyphs and control boundaries and 4.5:1 for ordinary text. Give actions a visible focus ring and a target of at least 44 × 44 CSS pixels where space allows. Show selection with an actual state and a second cue, not a brighter rim alone. Decorative peers are not tab stops.
- **Liquid:** Check the center, the curved lip and the least-lit corner against the source at the same size. A desirable glint does not excuse a lost glyph. Inspect the export after a correction; record the consequential mismatch and what changed, or say why the render could not be inspected.

**Recreate the three material plates:** `python3 tools/render_materials.py --output-dir /tmp/glass-plates` needs Python, NumPy and Pillow 10.1 or newer. It uses no reference images or network access. To export the separate, static greenhouse example, open the linked vector drawing or run `rsvg-convert examples/greenhouse.svg -o /tmp/greenhouse.png` from the skill folder.

**Optional local comparison with the original three targets:** pass `--reference-dir /path/to/targets --output-dir /tmp/glass-private` to the same Python tool. This specific layout expects three 260 × 120 PNGs named `01-display.png`, `02-icon-row.png`, and `03-bolt.png`. Keep both directories outside the skill checkout. It masks each target's tiles, estimates the hidden backdrop from surrounding pixels, and draws new glyphs over that estimate. Unlike the public plate, `liquid-reference-comparison.png` includes the supplied images; keep it local unless redistribution is cleared. For other targets, compare the export and original directly rather than applying these masks.
