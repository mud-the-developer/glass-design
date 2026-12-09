# Glassy

Glass is defined by what it does to the scene behind it. Follow one background feature through the surface: **Silver Glass** hides it, **Frosted Glass** spreads it, **Liquid Glass** bends it at the rim. Lowering a rectangle's opacity does none of these. Tint alone is not glass.

The family is **neutral glass with cool optical edges**. The central face stays neutral and, where it transmits, translucent. A restrained ice blue appears only where glass is optically thick: lateral rims, curved boundaries, inner contours and internal shade. It is never a blue fill, and at tint strength 0 the family is pure gray: see [palettes](palettes.md#signature-tints).

![Material atlas: the Glassy column shows Silver Glass, Frosted Glass and Liquid Glass over the same trace.](../examples/matter/atlas.png)

## The three presets

Lengths are fractions of the shorter side **s**; shadow opacities are for Balanced contrast. "Physical" names what real glass does; "drawn as" is the approximation used by `tools/matter_svg.py` and `assets/matter.css`.

| Property | Silver Glass | Frosted Glass | Liquid Glass |
|---|---|---|---|
| Roughness | Medium on a back-silvered pane: a broad, soft face with no image in it. | High on the surface: the scene behind is diffused. | Near zero: clear and wet. |
| Metallicity | A silver backing behind the glass, read as neutral near-white. The face is not chrome. | None. | None. |
| Optical transmission | None in print; at most 15% in the raster preset. Safe over anything. | High for broad color and light, none for fine detail. Physical: scattering. Drawn as: a blurred, clipped copy of the clean scene (0.045 s, at least 3 px) under a light veil, white 46% to 24%. | Highest. Physical: refraction. Drawn as: the clean scene scaled 1.04 in the centre, so it reads magnified. |
| Specular reflection | None on the face. No stripe, no hot spot over a label. | One broad, weak inner glow (white, 70%, blur 0.02 s) offset toward the light, over a cool internal shade around the edge (50%, blur 0.035 s). | Two short white strokes on the lit top-left corner and its opposite; the rest of the perimeter stays quiet. |
| Edge lighting | **The signature:** a 2.2 px rim inset 1.6 px that is bright at the top (`#FFFFFF`, `#F4F4F4` at 12%) and bottom (`#EDEDED` at 89%, `#FBFBFB`) and dark (`#7C7C7C`, cool at default strength) along the sides (34 to 66%), separate from the functional outline `#676767` at 1.15 px. A faint cool internal shade (0.07 s, 42%) marks where the pane thickens. The outline is the same in every contrast mode. | 1.6 px rim, white at the top and bottom, cool gray at mid-height, plus a gray hairline at 50%. | Double contour where the lip meets the centre (cool gray at 55% and white at 80%). The lip itself is cool at its middle. Outer rim lit at the top-left and bottom-right corners, cool gray between. Inner shade on the far side (0.05 s, 22%). |
| Geometry and curvature | Flat pane. Radius 0.18 s. | Flat pane with a soft edge. Radius 0.22 s. | Convex lens with a rounded lip 0.075 s wide (at least 4 px). Radius 0.26 s. |
| Surface texture | None. | None. Grain is not a substitute for diffusion. | None. |
| Shadow behavior | None. It is a pane, not an object on paper. | Soft ambient shadow (0.045 s, 12%). | Soft cast (0.06 s, 14%). A colored caustic is out of scope. |
| Thickness and depth | Thin; the rim is the only depth cue. | Thin sheet floating above the scene. | Thick. Drawn as: the scene copy scaled 0.84 and slightly blurred inside the lip, so a line crossing the rim visibly steps inward. |

Silver Glass face: `#F7F7F7`, `#EFEFEF` 38%, `#DEDEDE` 80%, `#E9E9E9`.

## Silver Glass, the signature

Silver Glass is the look this skill began with and the default whenever a request arrives under the old `glass-design` name.

- Darker lateral rims, bright upper and lower rims. If all four sides match, it is an outlined box.
- One controlled silver gradient on the face, shallow enough for primary ink to reach 7:1 everywhere it is used.
- Parents stay restrained: a quiet Secondary Surface plate (`#F3F4F6`, hairline `#C3C8CF`) with no rim of its own. Only the blocks inside carry the signature.
- No chrome stripe, molded bevel, glow or cast shadow.
- Connectors meet the functional outline, not the rim.

Working example: [measurement diagram](../examples/blocks.svg). In grayscale, group membership, arrow endpoints and the dashed return must survive.

## Transmission needs a scene

- Frosted and Liquid Glass need detail **under that face**: a change of light, a colored neighbor, a trace. Over a blank page they are a white box; use Silver Glass or Matte Ceramic there.
- Sample the **clean** scene: atmosphere, opaque parents, backdrop shapes. Never a finished neighbor or its text. The [background](backgrounds.md) is drawn inside the scene group, so Frosted shows its fields as a soft shift of tone. Frosted must visibly diffuse; if it reads as an opaque ceramic tile, the scene behind it is too plain.
- A smooth field gives Liquid Glass nothing to bend. Place purposeful local features (traces, pads, accent controls) under it rather than a global pattern. If the reader notices the scenery before the arrows, lower its contrast.
- Text, icons, state and focus rings sit above the effect and are never blurred or displaced.
- Emphasize key text with type or a quiet boundary, not refraction. Keep rules and neighboring text clear of a rim. Frame a claim and its limit together so no rim falls between them.

## The turned edge

Glass plates are thin. On a plate with thickness (`plate()`, `slabs()`; tones in `WALL`), Silver Glass turns as an opaque band in its rim colors (dark and cool at both ends, `#F7F7F7` between) with the `#676767` contour. Frosted and Liquid Glass turn as translucent white bands that end cool, with a gray contour, and in `slabs()` and `stack()` each upper plate samples the scene plus the plates beneath, so the lower plate shows through the upper one.

## Build it

| Renderer | Construction | Falls back to |
|---|---|---|
| SVG | Give `surface(doc, preset, shape, backdrop=id)` a clean scene group. Frosted blurs a clipped copy under the veil; Liquid scales two clipped copies (1.04 inside, 0.84 in the lip) before adding shade, contours and corner light. Silver needs only the face, outline and inset rim. | Without `backdrop`, use a fully opaque face and retain the rim. Disclose the loss of transmission. |
| HTML and CSS | `m-silver-glass` is a gradient border plus face and a 1.15 px `#676767` ring. `m-frosted-glass` and `m-liquid-glass` start opaque and add `backdrop-filter` inside `@supports`. The Liquid lip is a masked ring with stronger blur: CSS cannot bend the backdrop, so this stands in for refraction. For a known image, align a second copy and warp it in SVG or Canvas. | Opaque face under `prefers-reduced-transparency`, `prefers-contrast: more`, `forced-colors`, `data-matter-effects="opaque"`, or no filter support. All in the stylesheet. |
| Canvas, WebGL | Draw the scene to an offscreen texture. Frosted samples a blurred level. Liquid reads `position + normal × offset(thickness)` from the clean texture, with the normal from the rounded-box distance field. Composite glyphs last, unwarped. | Read from the clean background, never from a frame that already contains the object. |
| Figma, vector tools | Silver: gradient fill, outline, separate inset gradient stroke. Frosted: translucent fill over a background blur, content above. Liquid: the tool's glass effect if it has one; otherwise duplicate the clean backdrop, clip to the silhouette, scale the copy inside an edge mask, add gradient strokes and inner shadow. | A masked copy is a snapshot: register it again after moving the component. |
| PPTX | Silver: native rounded rectangle with gradient fill and line; text stays in the shape. Frosted or Liquid: bake the face with `tools/render_materials.py` and use it as the shape's picture fill; see [raster tuning and baking](glassy-raster.md) and [moving a pane](moving-a-pane.md). | A baked face is not live. Silver Glass or Matte Ceramic if rebaking is not acceptable. |
| Image model | "clear glass tile with a thick rounded rim, the line behind it bends at the edge, soft daylight, neutral gray scene, no rainbow dispersion, no color fringe". Ask for no lettering; add labels in an editor. | Not applicable: regenerate. |

The mint backdrop in [light slides](light-slides.md) belongs to that one example deck; the default canvas is in [backgrounds](backgrounds.md).

## Reject

- A gray rectangle, chrome stripe, molded bevel or cast shadow presented as Silver Glass.
- A sharp, merely dimmed background, or an opaque white tile, presented as Frosted Glass. Change the backdrop: color should follow, fine detail should soften.
- A flat translucent card, a uniform luminous border or a highlight on the unlit side presented as Liquid Glass.
- Prism, iridescent, rainbow or chromatic fringes at the rim.
- Shadow, glow or grain that competes with a glyph. Reduce the layer, not the label.
