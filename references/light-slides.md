# Light presentations

![Packing time: 80 seconds on a conventional bench and 60 seconds with a divided tray. The tray saves 20 seconds, or 25%.](../examples/packing-study.png)

[Open the editable slide](../examples/packing-study.pptx). This is a fictional packing experiment: 80 seconds on a conventional bench versus 60 seconds with a divided tray. The bars share a zero; the saving is 20 seconds, or 25% of the original time. It is a worked example of reading order, not a claim about a real experiment.

The slide has a title placeholder. The order of content objects is title, experiment context, comparison, summary cards, then interpretation. The clean backdrop, plot backing and contact shadows are decorative; the chart has alternative text, and the speaker notes describe the comparison and its conditions.

## Edit the comparison

The two bars, category labels and value labels belong to a native chart backed by an embedded worksheet. In ONLYOFFICE Desktop Editors, right-click the chart and choose **Edit data**. On `Sheet1`, change `B3` (the divided-tray time) from `60` to `68`, press Enter, and close the Chart Editor. Save a copy and reopen it to check that the tray bar reads `68 s`.

Editing a cell changes the chart, not the slide title, cards, chart alternative or speaker notes. Revise those separately and check the axis bounds, or rebuild the slide as shown below to get 12 seconds saved and a 15% reduction. In the tested ONLYOFFICE chart-edit and save workflow, the decorative markers and chart alternative did not survive. Keep the original or rebuilt PPTX and check those fields in any edited copy you distribute.

In LibreOffice Impress 26.8, activate the chart and open **Data Table**. The edited value remained editable after saving and reopening the presentation, but Impress removed the embedded worksheet and chart alternative. It retained all five decorative markers. Rebuild from the source values if recipients need the worksheet or an up-to-date summary.

For a keyboard check of the **original** slide in Impress with the Orca screen reader, tab to the title and press **F2** to hear its text. The chart selection announced its alternative twice; its data table exposed both categories and values. Object navigation also announced the backdrop, plot backing and three shadows despite their decorative markers. Do not assume that marking an object decorative makes the editor skip it.

## The slide and the figure are separate surfaces

The [authored mint backdrop](../examples/light-slide-backdrop.png) with its dither is the asset of this one example deck, not the general background recipe; for the default canvas see [backgrounds](backgrounds.md). Set the slide's own solid fill to `#E1E6E9` so it stays light if the image is omitted. The texture should read as a slight change of light, not a pattern. In the recipe, two broad, warped folds fade across the field. The mint shadow changes red and blue more than green; a narrow soft return of light softens each fold. A small seeded dither suppresses visible bands. No source photograph or meeting-deck artwork is needed.

Judge the assembled slide, not the empty texture. If the field draws attention before the numbers, reduce its strength. A 99th-percentile color distance of about seven CIE76 units from the base is a useful reference for this particular pale field, not a requirement for every slide. Keep a chart or photograph on its own background. A diagram illustrating glass can still use a single traceable light/dark boundary inside its frame.

An approved research-meeting deck keeps its opening, chronology and next-action line plain and frames one piece of evidence on each research page: a Liquid Glass card behind a headline number, or a Frosted pane for a finding and its limit, with the plot on its own white field. When the presenter questioned a Silver chart mount next to a Frosted finding, the chart mount took the Frosted finish too. Those choices were approved for *that deck*; neither “one Liquid per slide” nor “white summaries only” is a general rule.

## Keep the card editable

Bake the material from what is directly behind the card. Put the body into a native rounded rectangle as a stretched picture **fill**, not as a picture of a card with its text. Its corner radius matches the bake: the preset fraction times the shorter side, or an explicit radius. Do not impose a fixed point-size ceiling. Put the separate contact-shadow image behind the rectangle; omit an outline or theme shadow that would blur the type. Text, numbers and marks stay native and sharp. Moving or resizing the card requires a new bake; changing its text does not.

A rounded rectangle already reserves approximately `r × (1 − 1/√2)` on each side for text. Add only the extra padding desired beyond that inset. Do not rely on automatic text shrinking. Reopen the saved slide in the intended viewer, replace a short note with longer text, and check the exported glyphs against those insets using the actual and a wider substitute font. An office-engine render is not a phone or PowerPoint compatibility test.

## Reproduce

Viewing the slide or backdrop needs no Python packages. From the skill folder, using Python with NumPy and Pillow 10.1 or newer:

```sh
python3 tools/light_backdrop.py --output /tmp/light-slide-backdrop.png
```

The reference is a 1920 × 1080 PNG. The slide uses it at two pixels per point and samples the same image for each material. Use the checked-in backdrop or regenerate it at `examples/light-slide-backdrop.png`. The slide builder also needs `python-pptx` 1.0.2 with its XlsxWriter dependency for the embedded worksheet:

```sh
python3 tools/build_slide.py --output /tmp/packing-study.pptx
python3 tools/build_slide.py --tray-seconds 68 --output /tmp/packing-study-68.pptx
```

`--tray-seconds` accepts positive whole seconds (default: 60). The bench stays at 80 seconds. The builder updates the chart scale, worksheet, headline, cards, alternative text and speaker notes together. A tray time of 80 seconds produces a tie; 120 seconds produces a 40-second, 50% increase.

Use the [material construction guide](glassy-raster.md#rendering-a-pane-without-flattening-its-text) when drawing panes outside a presentation.
