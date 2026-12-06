# Light presentations

![Packing-time example with editable data and type on a pale mint field.](../examples/packing-study.png)

[Open the editable slide](../examples/packing-study.pptx). This is a fictional packing experiment: 80 seconds on a conventional bench versus 60 seconds with a divided tray. The bars share a zero; the saving is 20 seconds, or 25% of the original time. It is a worked example of reading order, not a claim about a real experiment.

## The slide and the figure are separate surfaces

Use the [authored mint backdrop](../examples/light-slide-backdrop.png) for a light slide; set the slide's own solid fill to `#E1E6E9` so it stays light if the image is omitted. The texture should read as a slight change of light, not a pattern. In the recipe, two broad, warped folds fade across the field. The mint shadow changes red and blue more than green; a narrow soft return of light softens each fold. A small seeded dither suppresses visible bands. No source photograph or meeting-deck artwork is needed.

Judge the assembled slide, not the empty texture. If the field draws attention before the numbers, reduce its strength. A 99th-percentile color distance of about seven CIE76 units from the base is a useful reference for this particular pale field, not a requirement for every slide. Keep a chart or photograph on its own background. A diagram illustrating glass can still use a single traceable light/dark boundary inside its frame.

A research-meeting deck used Silver for ordinary values, Frosted for short notes, an Optical headline number, and plain cards for a dense summary. Those choices helped *that deck*; neither “one Optical per slide” nor “white summaries only” is a general rule. Equal-status values may deserve the same treatment.

## Keep the card editable

Bake the material from what is directly behind the card. Put the body into a native rounded rectangle as a stretched picture **fill**, not as a picture of a card with its text. Its corner radius matches the bake: the preset fraction times the shorter side, or an explicit radius. Do not impose a fixed point-size ceiling. Put the separate contact-shadow image behind the rectangle; omit an outline or theme shadow that would blur the type. Text, numbers and marks stay native and sharp. Moving or resizing the card requires a new bake; changing its text does not.

A rounded rectangle already reserves approximately `r × (1 − 1/√2)` on each side for text. Add only the extra padding desired beyond that inset. Do not rely on automatic text shrinking. Reopen the saved slide in the intended viewer, replace a short note with longer text, and check the exported glyphs against those insets using the actual and a wider substitute font. An office-engine render is not a phone or PowerPoint compatibility test.

## Reproduce

Viewing the slide or backdrop needs no Python packages. From the skill folder, using Python with NumPy and Pillow 10.1 or newer:

```sh
python3 tools/light_backdrop.py --output /tmp/light-slide-backdrop.png
```

The reference is a 1920 × 1080 PNG. The slide uses it at exactly two pixels per point and samples the same image for each material. To rebuild the example, use the checked-in reference, or regenerate it at `examples/light-slide-backdrop.png`. Only the slide example builder additionally needs `python-pptx` 1.0.2:

```sh
python3 tools/build_slide.py --output /tmp/packing-study.pptx
```

Use the [material construction guide](materials.md#rendering-a-pane-without-flattening-its-text) when drawing panes outside a presentation.
