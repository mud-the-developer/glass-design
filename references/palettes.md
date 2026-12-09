# Palettes

Color is decided apart from material. A project palette or brand color always wins: keep its values, and let the material supply only light and shade around them. The tokens below are for work that arrives with no palette.

## Neutral base

The canvas is a background mode with its own construction, intensity and dark theme: [backgrounds](backgrounds.md). Material faces stay light in both themes, so ink on a surface is always Primary Ink; only text, connectors and plates that sit directly on the canvas take the dark values. Shadows, highlights and transparency change the color beside a mark: check the export, not just this table.

| Token | Light | Dark canvas | Use |
|---|---|---|---|
| Atmospheric Highlight | `#FAFBFC` | `#30353C` | Light fields; the Clean Studio canvas in light |
| Atmospheric Base | `#F0F2F5` | `#1D2024` | Base tone of the canvas; Clean Studio in dark |
| Atmospheric Haze | `#E4E8ED` | `#191B1F` | Mid fields between light and shade |
| Atmospheric Depth | `#D7DDE4` | `#111316` | Shade fields |
| Primary Surface | `#FFFFFF` | unchanged | Chart, text plate, foremost face |
| Secondary Surface | `#F3F4F6` | `#2A2E34` | Parent, quiet group or inset |
| Material Depth | `#C3C8CF` | `#4A515A` | Parent hairline, contact tone, nonfunctional separators |
| Structural Edge | `#707780` | unchanged | Functional silhouette, not a glint |
| Secondary Ink | `#454A52` | `#B9BFC7` | Units, descriptions, secondary labels |
| Primary Ink | `#17191C` | `#F3F4F6` | Headings, values, primary labels |

**Contrast modes.** Balanced is the default. Separate information contrast from material contrast: modes tune connector weight, Flat/chart structural frames, subtle parent hairlines and material contact-shadow crispness — never wrap every sculpted surface in a uniform thick dark outline. Soft uses lighter structural hairlines for expressive compositions; Sharp strengthens connectors, Flat technical frames and material contact shadows for diagrams and dense interfaces. Never soften essential ink. Control roughness, light direction/intensity, canvas luminance, structural edge and information contrast separately. A change of mode does not change the material, geometry, type size or data.

Matte: diffuse lighting, tactile volume and controlled contact shadows without hard dark wireframes. Polished: one calm painted studio reflection, labels beside the object, no stacked borders or bevel bands. Glassy: optical depth, controlled transmission, darker lateral rims and crisp upper/lower highlights; keep a fine functional edge separate from the optical rim and put a stable plate under labels on changing backgrounds.

## Signature tints

Each family has a color temperature that comes from how the material handles light. It is not paint and not an accent.

| Family | Identity | Where the color sits | Where it never sits |
|---|---|---|---|
| Matte | Porcelain white | Nowhere: white faces, neutral diffuse shading, gray ambient occlusion | - |
| Polished | Silver with champagne reflected light | Broad reflected light, edge highlights, floor bounce, the highlight of a turned edge | Body, shaded regions, outlines |
| Glassy | Neutral glass with ice-blue optics | Lateral rims, optical edges, inner contours, thick regions and internal shade | The central face |

- **Layers.** Every material is built from separate layers: base surface, diffuse shading, specular reflection, localized tint, edge highlights, optical thickness or transmission, contact shadow. Only the reflection, edge and thickness layers carry the tint.
- **Strength.** One setting from 0 to 1, default 0.5: `Doc(tint_strength=)`, `--tint-strength` on the command line, `--m-tint-strength` in CSS. Raising it warms or cools the same layers; it never recolors a body.
- **Monochrome fallback.** Strength 0 gives pure neutral grays. Use it for scientific publication, print and any brand palette the tint would compete with. Print and `forced-colors` styles are monochrome regardless.
- **Not an accent.** Tints carry no meaning. Project color mappings, data encodings and interaction states keep their own colors, and a caller's body color (`tint=`, `--m-tint`) is never shifted.
- A material must stay recognizable in grayscale by its surface behavior: opaque materials hide a line behind them, Frosted Glass diffuses it, Liquid Glass shows and bends it.

## Accents

Use an accent only where it means something: the focal value, one category, a state. One accent is normal; two when the content has two kinds of thing. Encode the same meaning a second way (shape, dash, label), because color fails in grayscale and for many readers.

The ten pairs sit at OKLCH lightness 0.80, so the two fills weigh the same on a light ground and both take dark ink. Do not shift a supplied palette to match that lightness.

| # | Primary (circle, solid line) | Secondary (diamond, dashed line) |
|---|---|---|
| 01 | Blue `#80C5FF` | Amber `#EAB532` |
| 02 | Cyan `#37D2F2` | Coral `#FFA383` |
| 03 | Lavender `#C9ACFF` | Lime `#BBC93C` |
| 04 | Violet `#B6B4FF` | Mint `#6AD895` |
| 05 | Sky `#60CCFC` | Apricot `#FBA952` |
| 06 | Orchid `#E8A0EC` | Gold `#DCBC33` |
| 07 | Periwinkle `#A4BBFF` | Seafoam `#49D9B9` |
| 08 | Aqua `#43D5DC` | Rose `#FDA1A0` |
| 09 | Mauve `#D3AAF3` | Chartreuse `#A0D06B` |
| 10 | Powder Blue `#97C1F7` | Peach `#F2AB83` |

- Reuse the accent a project already approved. If a new accent matters and none exists, ask once; otherwise take pair 01, which the examples use.
- An accent fill needs a darker outline or mark of the same hue for 3:1 against the surface (`#1C4B70` with Blue).
- Text is ink, not accent.

## Color and material

- **Matte**: Ceramic and Clay take a project color as the face color; keep it light enough for dark ink, or switch the ink to white and check contrast. Matte has no family tint.
- **Polished**: only Glossy Enamel takes a body color. Metal bodies stay neutral gray; the champagne temperature is in reflected light only.
- **Glassy**: glass bodies stay neutral; the ice-blue temperature is in edges and thick regions only. Frosted and Liquid Glass show the color behind them; that is the scene, not a new accent. An accent control under clear glass keeps its meaning.
- Excluded everywhere: prism, iridescent, holographic and rainbow effects, neon glows, and chromatic fringes at glass edges.
