# Surface Design

One portable design skill for material-inspired surfaces. Layout and information come first; each surface then gets the finish its role needs. It currently ships plain surfaces and three glass materials: **Silver** holds technical labels steady on paper; **Frosted** diffuses the scene behind a working interface; **Optical** bends the scene through a shaped surface. This repository was previously named `glass-design`.

![Two silver sensors feed a frosted controller; it enables an optical pump to water the roots. A single change in background light reveals the materials.](examples/greenhouse.png)

In the [greenhouse diagram](examples/greenhouse.svg), the soil must be dry **and** the tank must contain water. Solid arrows lead to the roots; the dashed arrow is moisture feedback. In the [editable greenhouse slide](examples/greenhouse-handoff.pptx), move the pump to test its connections, then [refresh the glass](references/moving-a-pane.md) against its new background.

## Look, then build

- Start with [the skill](SKILL.md). Compare the [same shape in all three materials](examples/material-atlas.png); use [material construction and presets](references/materials.md) and the [renderer notes](references/renderers.md) when building your own. No installation is needed to view the plates.
- **Research figures:** compare the [meeting and talk slides](examples/inspection-editions.pptx) built from the same observations. The [figure guide](references/choosing-the-figure.md) covers the time cost, paired batches and what an unmatched comparison cannot tell you.
- **Silver:** open [the editable measurement diagram](examples/blocks.svg). Follow the solid forward path and dashed return on a white page.
- **Frosted:** try the [interface study](examples/tiles.html) or its [tile stylesheet](assets/glass.css). Use the [blur calibration panel](examples/blur-calibration.html) to compare a veil, native blur and a blurred copy over the same scene.
- **Optical:** follow one edge from a [clean scene into the glass](examples/optical-scenes.png). The [visual guide](references/visual-review.md) explains how to compare a render with a user-supplied reference locally, without distributing their artwork.
- **Light presentations:** open the [packing-time slide](examples/packing-study.pptx) or its [rendered preview](examples/packing-study.png). The [slide guide](references/light-slides.md) distinguishes the chart’s embedded data from its separate takeaway text.

## Install as a skill

Use the `surface-design/` folder with `SKILL.md` at its root. If your host takes skill archives, include `references/`, `examples/`, `assets/` and `tools/`. For an unpublished revision, install from the local checkout or its archive: a remote clone only contains published commits.

For agents that discover project-local skills under `.agents/skills`, run this from the **target project's root**:

```sh
mkdir -p .agents/skills
git clone https://github.com/mud-the-developer/surface-design.git .agents/skills/surface-design
```

For another host, place the same checkout in its documented skill directory, under the name `surface-design`. Reload skill discovery and check that the resolved `SKILL.md` is the one you just cloned. This skill replaces `glass-design`; do not load both, since they answer the same requests. If the host already loads either skill, test in a separate project or profile; do not overwrite a managed installation.

Example requests: “Make this measurement diagram readable at print size.” “Give the dashboard a diffusing panel and an opaque fallback.” “Match the refraction in this icon on the actual hero background.”
