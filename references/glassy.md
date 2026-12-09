# Glassy

Glass is defined by what it does to the scene behind it. Follow one background feature through the surface: **Silver Glass** hides it, **Frosted Glass** spreads it, **Liquid Glass** bends it at the rim. Lowering a rectangle's opacity does none of these. Tint alone is not glass.

![Material atlas: the Glassy column shows Silver Glass, Frosted Glass and Liquid Glass over the same trace.](../examples/matter/atlas.png)

## The three presets

Lengths are fractions of the shorter side **s**. "Physical" names what real glass does; "drawn as" is the approximation used by `tools/matter_svg.py` and `assets/matter.css`.

| Property | Silver Glass | Frosted Glass | Liquid Glass |
|---|---|---|---|
| Roughness | Medium on a back-silvered pane: a broad, soft face with no image in it. | High on the surface: the scene behind is diffused. | Near zero: clear and wet. |
| Metallicity | A silver backing behind the glass, read as neutral near-white. The face is not chrome. | None. | None. |
| Optical transmission | None in print; at most 15% in the raster preset. Safe over anything. | High for broad color and light, none for fine detail. Physical: scattering. Drawn as: a blurred, clipped copy of the clean scene (radius 0.05 s, at least 3 px) under a veil of white 58% to 36%. | Highest. The centre shows the scene nearly unchanged. |
| Specular reflection | None on the face. No stripe, no hot spot over a label. | One broad, weak reflection at most. | One slender corner streak on the lit side; part of the perimeter stays quiet. |
| Edge lighting | **The signature:** an inset 1.6 px rim that is bright at the top (`#FFFFFF`, `#F4F4F4` at 12%) and bottom (`#EDEDED` at 89%, `#FBFBFB`) and darker along the sides (`#A6A6A6` from 36 to 64%), separate from the functional outline `#676767`. | Fine white rim, 95% at the top to 35% at mid-height, plus a hairline `#5B6470` at 28%. | Nonuniform rim: white at the lit corner and its opposite, almost absent between. Inner shade on the far side (0.07 s, 22%), inner light on the near side (0.05 s, 55%). |
| Geometry and curvature | Flat pane. Radius 0.16 s. | Flat pane with a soft edge. Radius 0.22 s. | Convex lens with a thick, rounded lip 0.11 s wide. Radius 0.26 s. |
| Surface texture | None. | None. Grain is not a substitute for diffusion. | None. |
| Shadow behavior | Faint ambient shadow (0.03 s, 10%), usually omitted on paper. | Soft ambient shadow (0.04 s, 13%). | Soft cast (0.06 s, 16%). A colored caustic is out of scope. |
| Thickness and depth | Thin; the rim is the only depth cue. | Thin sheet floating above the scene. | Thick. Physical: refraction through a curved profile. Drawn as: the scene copy scaled 1.05 in the centre and 0.80 inside the lip, so a line crossing the rim visibly steps inward. |

Silver Glass face: `#F7F7F7`, `#EFEFEF` 38%, `#DEDEDE` 80%, `#E9E9E9`.

## Silver Glass, the signature

Silver Glass is the look this skill began with and the default whenever a request arrives under the old `glass-design` name.

- Darker lateral rims, bright upper and lower rims. If all four sides match, it is an outlined box.
- One controlled silver gradient on the face, shallow enough for primary ink to reach 7:1 everywhere it is used.
- Parents stay restrained: a flat `#F1F1F1` to `#DCDCDC` panel with no rim of its own. Only the blocks inside carry the signature.
- No chrome stripe, molded bevel, glow or cast shadow on paper.
- Connectors meet the functional outline, not the rim.

Working example: [measurement diagram](../examples/blocks.svg). In grayscale, group membership, arrow endpoints and the dashed return must survive.

## Transmission needs a scene

- Frosted and Liquid Glass need detail **under that face**: a change of light, a colored neighbor, a trace. Over a blank page they are a white box; use Silver Glass or Matte Ceramic there.
- Sample the **clean** scene: canvas, opaque parents, backdrop shapes. Never a finished neighbor or its text.
- Place purposeful local features (circuit traces, pads, accent controls) under transmitting faces rather than slashing a global diagonal wave across the canvas. If the reader notices the scenery before the arrows, lower its contrast.
- Text, icons, state and focus rings sit above the effect and are never blurred or displaced.
- Emphasize key text with type or a quiet boundary, not refraction. Keep rules and neighboring text clear of a rim. Frame a claim and its limit together so no rim falls between them.

## Build it

| Renderer | Construction | Falls back to |
|---|---|---|
| SVG | Give `surface(doc, preset, shape, backdrop=id)` a clean scene group. Frosted blurs a clipped copy; Liquid scales two clipped copies (1.05 inside, 0.80 at the lip) before adding shade and nonuniform rim light. Silver needs only the face, outline and inset rim. | Without `backdrop`, use a fully opaque face and retain the rim. Disclose the loss of transmission. |
| HTML and CSS | `m-silver-glass` is a gradient border plus face. `m-frosted-glass` and `m-liquid-glass` start opaque and add `backdrop-filter` inside `@supports`. The Liquid lip is a masked ring with stronger blur: CSS cannot bend the backdrop, so this stands in for refraction. For a known image, align a second copy and warp it in SVG or Canvas. | Opaque face under `prefers-reduced-transparency`, `prefers-contrast: more`, `forced-colors`, `data-matter-effects="opaque"`, or no filter support. All in the stylesheet. |
| Canvas, WebGL | Draw the scene to an offscreen texture. Frosted samples a blurred level. Liquid reads `position + normal × offset(thickness)` from the clean texture, with the normal from the rounded-box distance field. Composite glyphs last, unwarped. | Read from the clean background, never from a frame that already contains the object. |
| Figma, vector tools | Silver: gradient fill, outline, separate inset gradient stroke. Frosted: translucent fill over a background blur, content above. Liquid: the tool's glass effect if it has one; otherwise duplicate the clean backdrop, clip to the silhouette, scale the copy inside an edge mask, add gradient strokes and inner shadow. | A masked copy is a snapshot: register it again after moving the component. |
| PPTX | Silver: native rounded rectangle with gradient fill and line; text stays in the shape. Frosted or Liquid: bake the face with `tools/render_materials.py` and use it as the shape's picture fill; see [raster tuning and baking](glassy-raster.md) and [moving a pane](moving-a-pane.md). | A baked face is not live. Silver Glass or Matte Ceramic if rebaking is not acceptable. |
| Image model | "clear glass tile with a thick rounded rim, the line behind it bends at the edge, soft daylight, neutral gray scene, no rainbow dispersion, no color fringe". Ask for no lettering; add labels in an editor. | Not applicable: regenerate. |

Slides on a pale field: [light slides](light-slides.md).

## Reject

- A gray rectangle, chrome stripe or molded bevel presented as Silver Glass.
- A sharp, merely dimmed background presented as Frosted Glass. Change the backdrop: color should follow, fine detail should soften.
- A flat translucent card, a uniform luminous border or a highlight on the unlit side presented as Liquid Glass.
- Rainbow or chromatic fringes at the rim.
- Shadow, glow or grain that competes with a glyph. Reduce the layer, not the label.
