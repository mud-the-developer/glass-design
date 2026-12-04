# Glass Design

One agent skill for two related jobs: making glass controls readable over a changing background, and drawing technical figures that still read on white paper.

![Three material studies: a single display tile, four smaller glyph tiles, and a single signal tile on different backdrops.](examples/tiles-preview.png)

## Try it

- Open [the tile study](examples/tiles.html) locally in a browser. Toggle **Opaque surfaces** to compare the same glyphs with and without backdrop sampling. The page uses no network resources.
- Open [the editable paper diagram](examples/blocks.svg) in a browser or vector editor. Its labels are text, its arrows are paths, and its feedback loop uses a dashed line, not a second color.
- Read [the skill instructions](SKILL.md) or use [the tile stylesheet](assets/glass.css) in an existing interface. No package install or build step is required.

## Install as a skill

For agents that discover project-local skills under `.agents/skills`, run this from the **target project's root**:

```sh
mkdir -p .agents/skills
git clone https://github.com/mud-the-developer/glass-design.git .agents/skills/glass-design
```

For another host, place the same checkout in its documented skill directory, under the name `glass-design`. Reload skill discovery and check that the resolved `SKILL.md` is the one you just cloned. If the host already loads another skill with this name, test in a separate project or profile; do not overwrite a managed installation.

Example requests: “Make these toolbar actions readable over a photo, including an opaque version.” “Redraw this dependency diagram for print without changing any arrows.”
