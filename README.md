# Matter Design

**Matte. Polished. Glassy.** Distinct Materials. Minimal Forms. Sharp Information.

One portable design skill built on three material families, each with its own color and its own way of handling light: porcelain-white Matte, champagne-silver Polished and ice-blue Glassy. Forms are simple and mostly planar; text, data and connectors stay flat and sharp. This repository was previously named `glass-design`; its Silver Glass look is preserved as a preset of the Glassy family.

![Nine presets in three families, monochrome on the left and in their material colors on the right: Soft Clay, Matte Ceramic, Satin Metal; Soft Polished Metal, Liquid Chrome, Glossy Enamel; Silver Glass, Frosted Glass, Liquid Glass. Flat is the tenth, material-free option.](examples/matter/materials-tints.png)

The color belongs to the material and sits where that material holds it. `--tint-strength 0` (or `--m-tint-strength: 0`) is the monochrome fallback.

## Reference set

Each reference solves a different job; none is a template. The content is illustrative.

| Reference | Composition | Source |
|---|---|---|
| [Material board](examples/matter/materials.png) | Controlled test: nine presets, identical geometry | `tools/matter_svg.py`, [SVG](examples/matter/materials.svg) |
| [Object library](examples/matter/objects.png) | Controlled test: planar and shallow-relief semantic objects | [SVG](examples/matter/objects.svg) |
| [Architecture diagram](examples/matter/architecture.png) | Hybrid: porcelain devices, one polished processor, glass cloud services | [SVG](examples/matter/architecture.svg) |
| [Editorial slide](examples/matter/slide.png) | Polished-dominant: one number, one object, one flat chart | [SVG](examples/matter/slide.svg) |
| [Imaging path](examples/matter/optics.png) | Glassy-dominant: aperture plates, a lens and a filter acting on rays | [SVG](examples/matter/optics.svg) |
| [App interface](examples/matter/app.png) | Matte-dominant: a functional page, planar, with flat data | [HTML](examples/matter/app.html), styled by [matter.css](assets/matter.css) |

All six on one sheet: [overview](examples/matter/overview.png).

How they were checked, what was measured and what the limits are: [validation](references/validation.md).

## Read, then build

- Start with [the skill](SKILL.md). It loads a family file only when you draw that family: [matte](references/matte.md), [polished](references/polished.md), [glassy](references/glassy.md); plus [composition](references/composition.md), [backgrounds](references/backgrounds.md) and [palettes](references/palettes.md).
- **SVG:** `python3 tools/matter_svg.py --output-dir /tmp/matter --png` rebuilds the references (standard library; `--png` needs `rsvg-convert`). `--contrast soft|balanced|sharp`, `--background haze|silk|studio`, `--intensity 0..1` and `--tint-strength 0..1` override one axis each. Import `Doc`, `Shape`, `surface`, `obj` and `layers` to draw your own.
- **HTML:** link [matter.css](assets/matter.css) and add `class="m m-matte-ceramic"` (or any preset) to an element. Set `data-relief="planar"` where depth says nothing, and `data-background="haze|silk|studio"`, optionally `data-theme="dark"`, `--m-intensity` and `--m-tint-strength`, on the canvas element.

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

The entry has no rules of its own: it sends the agent to `matter-design` with Silver Glass as the default material, and maps Plain to Flat and Optical Glass to Liquid Glass. Silver Glass is now ice blue at its lateral edges; tint strength 0 gives the neutral look back, with the darker lateral rim kept. The raster preset key `optical` in `references/presets.json` is now `liquid`.

Example requests: “Make this measurement diagram readable at print size.” “Restyle the dashboard; the controls should feel physical.” “Give this launch slide one polished metal hero object.” “Match the refraction in this icon on the actual hero background.”
