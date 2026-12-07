# Moving a glass node in a slide

![The tank and soil sensors feed the controller. A solid enable signal goes to the pump, which supplies the roots. A dashed feedback arrow returns to the soil probe.](../examples/greenhouse-handoff.png)

**Read the loop.** The controller needs both dry soil and water in the tank. The arrow from the controller to the pump carries the enable command; from the pump to the roots it carries water. Moisture changes the next soil reading. The dashed feedback arrow is not a pipe. One soft change in background light passes behind the controller and pump; it is not another connection.

**Try the edit.** Build the slide with the same Python environment as the [packing example](light-slides.md):

```sh
python3 tools/build_handoff.py --output greenhouse.pptx
```

Open it in a slide editor. Select the **Pump** shape by its border, move it diagonally while keeping it within the diagram field, and save a copy as `moved.pptx`. Both solid arrows touching the pump should follow it: the incoming command still ends at the pump and the outgoing water arrow still ends at the roots. If the endpoints detach, that editor has not preserved the handoff. This is distinct from checking that the lines can be selected.

**Repair the surface, not the text.** A baked face samples the backdrop at a fixed location; it cannot follow an editor drag. Its contact shadow is a separate picture. Check the moved copy, then write a refreshed deck:

```sh
python3 tools/build_handoff.py --check moved.pptx
python3 tools/build_handoff.py --refresh moved.pptx --output repaired.pptx
python3 tools/build_handoff.py --check repaired.pptx
```

The first command returns a nonzero status and names stale panes. Refresh compares each pane to the clean, embedded background, updating mismatched fills or shadows without replacing shape text. Reopen the output and check both the arrows and the background edge. Editing a node’s text alone needs no refresh.

This tool is for this example’s first slide, original named shapes and unrotated panes on the full-slide background. It is not a general slide repair tool. Decorations and connectors must stay independent; do not group the moving node with the slide background. An editor that flattens or renames these objects may not support this workflow.
