# Glassy

**Ice blue.** Glass is defined by what it does to the scene behind it. Follow one background feature through the surface: **Silver Glass** hides it, **Frosted Glass** diffuses it, **Liquid Glass** bends it at the rim. Lowering a rectangle's opacity does none of these, and a blue fill is not glass.

![Material board: the Glassy column shows Silver Glass, Frosted Glass and Liquid Glass over the same trace.](../examples/matter/materials.png)

## Color

Highlight `#F9FCFF`, transmitted `#E5EFF7`, edge `#B6CEDF`, deep edge `#8EA9BD`, rim line `#5F7C91`. The centre stays near neutral and, where it transmits, translucent. The ice blue gathers where glass is optically thick: lateral edges, the lip, inner contours and internal shade. See [palettes](palettes.md#material-color).

## The family signature

All three share it, and it is what separates glass from a pale card:

- **Cool lateral edges**, darker than the face, fading inward.
- **Bright upper and lower rims.** If all four sides match, it is an outlined box.
- **A near-neutral centre** that never competes with what is on or behind it.
- **Optical depth from thickness**, not from a drop shadow.

## The three presets

Lengths are fractions of the shorter side **s**. Exact stops are the recipes in `tools/matter_svg.py` and `assets/matter.css`.

| Property | Silver Glass | Frosted Glass | Liquid Glass |
|---|---|---|---|
| Transmission | None: a back-silvered pane. Safe over anything. | Broad color and light pass and a shape stays legible; fine detail does not. Drawn as a blurred, clipped copy of the clean scene (0.024 s, at least 2 px) under a milky veil. | Clear. The flat centre shows the clean scene where it is, so a path keeps its position. Only the lip bends it: there the scene is scaled toward the centre, moving a line by at most half the lip width. |
| Face | One pale silver gradient, shallow enough for primary ink at 7:1 | The veil: white at the top to a trace of ice at the bottom, whitest toward the light | Nearly nothing: a faint ice wash |
| Lateral edges | The signature: cool density about 0.1 s wide on each side, fullest at mid height and gone at the corners, lighter on the lit side; plus a rim band that is dark and cool along the sides (32 to 70% of the height) | A denser lip (0.045 s), lit toward the light and ice blue away from it; the outer rim is cool at mid-height | A rounded lip (0.09 s), lit toward the light with one glint on the lit corner, ice blue away from it, with a soft caustic on the far inner edge |
| Upper and lower rims | The rim band turns white above, brightest at the lit corner, with a quieter reflex below and a crisp white line just inside | White | White |
| Outline | One functional outline in the rim-line color, the same in every contrast mode | A thin cool contour | A thin cool contour; no nested outlines |
| Geometry | Flat pane: radius 0.18 s | Flat sheet with a soft edge: radius 0.22 s | Thick slab: radius 0.26 s |
| Shallow Relief adds | Nothing: a pane casts no shadow | A faint ambient shadow | A soft cast shadow |
| Planar keeps | Everything | Diffusion, veil, lip, rims | Refraction, lip, rims |

## Silver Glass, the signature

Silver Glass is the look this skill began with and the default whenever a request arrives under the old `glass-design` name.

- Cool, darker lateral rims; bright upper and lower rims.
- One controlled face gradient; ink reaches 7:1 everywhere on it.
- Parents stay restrained: a quiet Secondary Surface plate with a hairline and no rim of its own. Only the blocks inside carry the signature.
- No chrome stripe, molded bevel, glow or cast shadow.
- Connectors meet the functional outline, not the rim.

Working example in the original neutral look: [measurement diagram](../examples/blocks.svg).

## Transmission needs a scene

- Frosted and Liquid Glass need detail **under that face**: a change of light, a colored neighbor, a trace, a ray. Over a blank page they are a pale box; use Silver Glass or Matte Ceramic there.
- Sample the **clean** scene: atmosphere, opaque parents, backdrop shapes. Never a finished neighbor or its text. The [background](backgrounds.md) is drawn inside the scene group, so Frosted shows its fields as a soft shift of tone.
- A smooth field gives Liquid Glass nothing to bend. Place purposeful local features under it. In the optics reference the rays themselves are the feature: the aperture plates stop the outer ones, the lens lip kinks the rest slightly and the filter blurs them. Refraction is a decorative cue: it never moves a path that carries meaning by more than half a lip width.
- Text, icons, state and focus rings sit above the effect and are never blurred or displaced.
- A ray or trace seen through glass is scenery. A connector that carries a relationship is drawn above the glass, as plain ink.

## Build it

| Renderer | Construction | Falls back to |
|---|---|---|
| SVG | Give `surface(doc, preset, shape, backdrop=id)` a clean scene group. Frosted blurs a clipped copy under the veil; Liquid places the clean scene unmoved in the centre and a second clipped copy, scaled slightly toward the centre, in the lip, before lip light, shade, glint and caustic. Silver needs only the face, lateral density (two slivers of the outline), rim band and outline. For real layers use `layers()`: each plate samples the scene plus the plates beneath it. | Without `backdrop`, an opaque pale face with the rims. Disclose the loss of transmission. |
| HTML and CSS | `m-silver-glass` is a gradient border (rim band) plus two lateral ellipses of density, face and outline. `m-frosted-glass` and `m-liquid-glass` start opaque and add `backdrop-filter` inside `@supports` (Frosted: 10 px, `--m-blur`); their rim is a border, white above and below and cool on the sides. The Liquid lip is a masked ring with stronger blur: CSS cannot bend or displace the backdrop, so this stands in for refraction. | Opaque face under `prefers-reduced-transparency`, `prefers-contrast: more`, `forced-colors`, `data-matter-effects="opaque"`, or no filter support. All in the stylesheet. |
| Canvas, WebGL | Draw the scene to an offscreen texture. Frosted samples a blurred level. Liquid reads `position + normal × offset(thickness)` from the clean texture, with the normal from the rounded-box distance field; tint by thickness toward the edge color. Composite glyphs last, unwarped. | Read from the clean background, never from a frame that already contains the object. |
| Figma, vector tools | Silver: gradient fill, outline, a separate inset gradient stroke (white, cool, white), two blurred lateral shapes for the density. Frosted: translucent fill over a background blur. Liquid: the tool's glass effect if it has one; otherwise duplicate the clean backdrop, clip, scale the copy inside an edge mask, add gradient strokes. | A masked copy is a snapshot: register it again after moving the component. |
| PPTX | Silver: native rounded rectangle with gradient fill and line; text stays in the shape. Frosted or Liquid: bake the face with `tools/render_materials.py` and use it as the shape's picture fill; see [raster tuning and baking](glassy-raster.md) and [moving a pane](moving-a-pane.md). | A baked face is not live. Silver Glass or Matte Ceramic if rebaking is not acceptable. |
| Image model | "clear glass tile with a thick rounded rim, faint ice-blue edges, near-colorless centre, the line behind it bends at the edge, soft daylight, neutral gray scene, no rainbow dispersion, no color fringe". Ask for no lettering. | Not applicable: regenerate. |

At tint strength 0 the ice tones become equal-luminance grays: the original neutral glass. The raster pipeline and the mint backdrop in [light slides](light-slides.md) belong to the earlier glass studies and are neutral.

## Reject

- A uniformly blue translucent card, a blue-gray plastic look, or a blue outline with nothing else.
- A gray rectangle, chrome stripe, molded bevel or cast shadow presented as Silver Glass.
- A sharp, merely dimmed background, or an opaque white tile, presented as Frosted Glass.
- A flat translucent card, a uniform luminous border or a highlight on the unlit side presented as Liquid Glass.
- Prism, iridescent, rainbow or chromatic fringes at the rim.
- Shadow, glow or grain that competes with a glyph. Reduce the layer, not the label.
