# Matter Design

**Matte. Polished. Glassy.** Material-driven, visually expressive, structurally precise.

One portable design skill. Layout and information come first; each surface then gets the material its role needs, or none. Matte is the foundation, and Polished and Glassy are added where content and hierarchy call for them. This repository was previously named `glass-design`; its Silver Glass look is preserved as a preset of the Glassy family.

![Nine presets in three families, shown monochrome and with the default signature tints: Soft Clay, Matte Ceramic, Satin Metal; Soft Polished Metal, Liquid Chrome, Glossy Enamel; Silver Glass, Frosted Glass, Liquid Glass. Flat is the tenth, material-free option.](examples/matter/atlas-tints.png)

White porcelain, silver metal with warm reflections, neutral glass with cool optical edges: each family's color comes from its light, never from paint. `--tint-strength 0` (or `--m-tint-strength: 0`) is the fully monochrome fallback.

## Same content, three families

Each family scene keeps its content, layout, palette and type and changes only the materials. The board keeps everything and changes only the background. The content is illustrative.

| Scene | Renders | Source |
|---|---|---|
| Scientific architecture diagram | [matte, polished, glassy](examples/matter/architecture.png) | `tools/matter_svg.py`, editable SVG per family in `examples/matter/` |
| Technology slide | [matte, polished, glassy](examples/matter/slide.png) | same |
| App interface | [matte, polished, glassy](examples/matter/app.png) | [one HTML page](examples/matter/app.html) with `?family=matte`, `polished` or `glassy`, styled by [matter.css](assets/matter.css) |
| One board, four backgrounds | [Diffuse Haze, Silk Gradient, Clean Studio, Haze dark](examples/matter/board.png) | `tools/matter_svg.py`, `board-haze.svg`, `board-silk.svg`, `board-studio.svg`, `board-haze-dark.svg` |

How they were checked, and what was measured: [validation](references/validation.md).

## Read, then build

- Start with [the skill](SKILL.md). It loads a family file only when you draw that family: [matte](references/matte.md), [polished](references/polished.md), [glassy](references/glassy.md); plus [composition](references/composition.md), [backgrounds](references/backgrounds.md) and [palettes](references/palettes.md).
- **SVG:** `python3 tools/matter_svg.py --output-dir /tmp/matter --png` rebuilds the atlas and scenes (standard library; `--png` needs `rsvg-convert`). `--background haze|silk|studio` overrides the background of the atlas, architecture and slide scenes (each board is named after its mode); `--intensity 0..1` and `--tint-strength 0..1` apply to every scene. Import `surface`, `plate`, `slabs`, `stack`, `Shape` and `Doc` to draw your own.
- **HTML:** link [matter.css](assets/matter.css) and add `class="m m-matte-ceramic"` (or any preset) to a container. Set `data-background="haze|silk|studio"`, optionally `data-theme="dark"`, `--m-intensity` and `--m-tint-strength`, on the canvas element.

### Glass studies from the original skill

- **Silver Glass:** [the editable measurement diagram](examples/blocks.svg).
- **All three glasses in one diagram:** the [greenhouse loop](examples/greenhouse.svg) ([render](examples/greenhouse.png)) and its [editable slide](examples/greenhouse-handoff.pptx); [move a pane](references/moving-a-pane.md), then refresh its glass.
- **Frosted Glass:** the [interface study](examples/tiles.html) with its [tile stylesheet](assets/glass.css), and the [blur calibration panel](examples/blur-calibration.html).
- **Liquid Glass:** follow one edge from a [clean scene into the glass](examples/liquid-scenes.png). Raster [tuning, baking and calibration](references/glassy-raster.md) covers the Python renderer and the [same shape in all three glasses](examples/material-atlas.png).
- **Research figures and light slides:** the [figure guide](references/choosing-the-figure.md) with the [meeting and talk slides](examples/inspection-editions.pptx), and the [slide guide](references/light-slides.md) with the [packing-time slide](examples/packing-study.pptx).

## Install as a skill

Use the `matter-design/` folder with `SKILL.md` at its root. If your host takes skill archives, include `agents/`, `compat/`, `references/`, `examples/`, `assets/` and `tools/`.

For agents that discover project-local skills under `.agents/skills`, run this from the **target project's root**:

```sh
mkdir -p .agents/skills
git clone https://github.com/mud-the-developer/matter-design.git .agents/skills/matter-design
```

For another host, place the same checkout in its skill directory under the name `matter-design`, reload skill discovery and check that the resolved `SKILL.md` is the one you cloned. Do not overwrite a managed installation; test in a separate project or profile first.

Use `--contrast soft|balanced|sharp` for the vector examples, or `?family=glassy&contrast=soft` for the app. Balanced is the general default; the architecture and dense dashboard demonstrate Sharp.

### Coming from `glass-design`

For an explicit legacy invocation, install the entry **next to** `matter-design`. If an old installation is managed, migrate through its owner instead. For an unmanaged copy, first move the old folder outside skill discovery to a fresh backup directory:

```sh
(
  if test -e .agents/skills/glass-design; then
    backup=$(mktemp -d .agents/glass-backup.XXXXXX) && mv .agents/skills/glass-design "$backup/" || exit 1
  fi
  cp -R .agents/skills/matter-design/compat/glass-design .agents/skills/glass-design
)
```

The entry has no rules of its own: it sends the agent to `matter-design` with Silver Glass as the default material, and maps Plain to Flat and Optical Glass to Liquid Glass. Silver Glass now has a wider, darker lateral rim and a cool edge; tint strength 0 removes the color but not the new rim. The raster preset key `optical` in `references/presets.json` is now `liquid`.

Example requests: “Make this measurement diagram readable at print size.” “Restyle the dashboard; the controls should feel physical.” “Give this launch slide one polished metal hero object.” “Match the refraction in this icon on the actual hero background.”
