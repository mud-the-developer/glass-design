# Glass Design

One portable design skill, three materials: **Silver** holds technical labels steady on paper; **Frosted** diffuses the scene behind a working interface; **Optical** bends the scene through a shaped surface. The layout and the information come first.

![Two silver sensors feed a frosted controller; it enables an optical pump to water the roots. A single change in background light reveals the materials.](examples/greenhouse.png)

In the [editable greenhouse diagram](examples/greenhouse.svg), follow the solid arrows to the roots and the dashed moisture feedback back to the soil probe. The soil must be dry **and** the tank must contain water. All three materials share one continuous background edge; it is not a second flow line.

## Look, then build

- Start with [the skill](SKILL.md). Compare the [same shape in all three materials](examples/material-atlas.png); use [material construction and presets](references/materials.md) and the [renderer notes](references/renderers.md) when building your own. No installation is needed to view the plates.
- **Research figures and summaries:** [choose a table, cards, a plot or a diagram](references/choosing-the-figure.md) based on what the reader must compare. The fictional inspection example pairs a detection gain with its time cost.
- **Silver:** open [the editable measurement diagram](examples/blocks.svg). Follow the solid forward path and dashed return on a white page.
- **Frosted:** open [the local interface study](examples/tiles.html) or use its [tile stylesheet](assets/glass.css). Change the backdrop, try the keyboard, then toggle **Opaque surfaces**. The [first-edition preview](examples/tiles-preview.png) is preserved for comparison.
- **Optical:** follow one edge from a [clean scene into the glass](examples/optical-scenes.png). The [visual guide](references/visual-review.md) explains how to compare a render with a user-supplied reference locally, without distributing their artwork.
- **Light presentations:** open the [editable packing-time slide](examples/packing-study.pptx) or its [rendered preview](examples/packing-study.png). The [backdrop recipe and slide guide](references/light-slides.md) explain how to reproduce it and which parts stay editable.

## Install as a skill

Use the `glass-design/` folder with `SKILL.md` at its root. If your host takes skill archives, include `references/`, `examples/`, `assets/` and `tools/`. For an unpublished revision, install from the local checkout or its archive: a remote clone only contains published commits.

For agents that discover project-local skills under `.agents/skills`, run this from the **target project's root**:

```sh
mkdir -p .agents/skills
git clone https://github.com/mud-the-developer/glass-design.git .agents/skills/glass-design
```

For another host, place the same checkout in its documented skill directory, under the name `glass-design`. Reload skill discovery and check that the resolved `SKILL.md` is the one you just cloned. If the host already loads another skill with this name, test in a separate project or profile; do not overwrite a managed installation.

Example requests: “Make this measurement diagram readable at print size.” “Give the dashboard a diffusing panel and an opaque fallback.” “Match the refraction in this icon on the actual hero background.”
