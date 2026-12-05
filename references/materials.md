# Building the material

To compare materials, follow one recognizable background edge through the component. **Silver** largely hides it. **Frosted** spreads it while retaining the broad scene color. **Optical** shifts its position near the curved rim while leaving much of the center transmissive. Lowering a rectangle's opacity does none of those jobs. A thin test line can help calibrate the effect; the finished diagram need not carry a pattern.

A useful way to think about one point on the face: sample the clean scene at a coordinate offset by the edge shape, with the chosen diffusion. Mix local detail with broad illumination, then add the body veil, inner shade, and reflected light. Draw the foreground last. Flat media can approximate those steps with registered layers; no particular shader is required.

## Layer stack, from back to front

**Essential** means the cue must survive the export, not that it needs a separate graphic object. **Restrained** means suppress it where it competes with the information. **Optional** means omit it unless it improves the result at its real size.

| Layer | Silver Glass | Frosted Glass | Optical Glass |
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

| Preset field | Silver | Frosted | Optical | What to tune in the output |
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
| `light_direction` | keep the Silver rim signature | follow broad illumination | follow the scene per object or shot | Screen-plane direction **toward the source**, clockwise from right: 0° right, 90° down. Use 0–360°, not a universal upper-left light. |
| `surface_roughness` | 0.40–0.90 | 0.55–1 | 0.05–0.45 | Higher values broaden/soften reflections. Roughness is not a request to blur foreground text. |
| `microtexture_intensity` | 0–0.005 | 0–0.015 | 0–0.02 | Fine grain amplitude. Default to zero if it cannot be resolved cleanly. |
| `corner_radius` | 0.06–0.25 s | 0.10–0.32 s | 0.10–0.32 s | Match geometry across comparisons; do not try to create depth by rounding more. |
| `shadow_softness` | 0–0.07 s | 0.015–0.12 s | 0.015–0.14 s | Spread/softness of the contact shadow, not its darkness. Usually omit the cast shadow for paper. |

Tune in order: scene and silhouette → transmission and veil → diffusion **or** displacement → thickness and light → foreground contrast. If the mode is wrong, fix the optical cue first. More glow will not turn Frosted into Optical.
