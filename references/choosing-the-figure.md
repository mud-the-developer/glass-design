# Choose the figure by the question

## Overview: compare across rows or read one project at a time?

For “What's next?”, put each project on a row of a plain table. Align its next action under the same heading as the others. Leave an unknown state empty or mark it as unknown; do not turn a missing entry into a priority. For “What should I remember about each project?”, give each project a card with its own headline and the unit or baseline that gives the headline meaning.

A small chart on an overview amounts to an editorial choice: one result gets more attention. Keep it when that result opens the discussion. Compare the same overview with the same values as plain text instead. If the chart only repeats the numbers, or implies a ranking across unlike units, leave it out.

Choose the surface separately from the layout. For a status scan, equal rows can stay plain; making the most colorful result refractive would give it an unsupported priority. If the chair has named a decision, try a distinct surface behind the decision, not behind its data cells. Remove just that finish at projection size: if the heading already does the job and the rim distracts, keep the heading plain.

## Result: what did the improvement cost?

**Fictional example.** A tile inspector runs two methods on the same batch with 40 known defects. One pass finds 31 in 9 minutes; two passes find 37 in 12 minutes. The second method finds **6 more defects for 3 extra minutes per batch**. The batch is matched; the time budget is not. These two observations do not establish what either method would find at an unmeasured time.

![Lab figure: two unconnected points and a source table show 31 of 40 defects in 9 minutes for one pass, and 37 of 40 in 12 minutes for two passes.](../examples/inspection-lab.png)

![Talk figure: six more defects for three extra minutes leads; two zero-based bar charts show the measured count and time for each method.](../examples/inspection-talk.png)

Use measured cost on one axis and outcome on the other when the reader needs the tradeoff. Label the observed methods; don't connect dots if the line would imply unmeasured operating points. If the reader needs an exact value for each setting, a table with adjacent outcome and cost columns may work better. For a bar chart, measure length from zero and keep comparable bars on the same scale; don't put seconds and counts on one scale. Keep the plotting field opaque and the units, denominator and comparison group visible at the intended size. Compute differences from the source values before rounding for display.

Use the **[lab edition](../examples/inspection-lab.png)** when readers need to check the method, the source values and the limits. The scatter plot locates each observed setting; the table gives the exact counts and times. Use the **[talk edition](../examples/inspection-talk.png)** when the audience needs the result first. Its headline gives the tradeoff, and two aligned bar charts let the audience compare the methods without mixing units. Both bar charts start at zero. Both editions show the same two observations; neither estimates performance at an intermediate time or across batches. The [original tradeoff plot](../examples/inspection-tradeoff.png) is preserved for comparison.

These editions demonstrate **information design, not a glass finish**. In the [packing slide](light-slides.md), the plot is plain and the 25% card demonstrates Optical Glass: its face refracts the backdrop, not the number. The large, bold type carries the headline. Use that finish when it is part of the design brief, not just because a number is important.

## Study design: are the observations matched?

![Paired batches: P01 changes from 24 to 29, P02 from 30 to 32, and P03 from 39 to 36. Independent batches: U01 through U03 yield 23, 28 and 33 on one pass; U04 through U06 yield 26, 35 and 39 on two passes.](../examples/inspection-batches.png)

The [batch-design example](../examples/inspection-batches.png) is a separate fictional study. It counts known defects found out of 40, using 9 minutes per batch for either method. In the paired panel, each line joins two measurements of the **same** batch ID. P01 and P02 gained 5 and 2 detections; P03 lost 3. In the independent panel, the methods used **different** batches: compare the two sets of dots, not rows, ranks or apparent neighbors. A dot shows an observation, not an estimate of uncertainty. The two panels illustrate different study designs; they are not pooled and no confidence intervals are shown.

## Regenerate the inspection examples

Viewing the PNGs needs no packages. To generate the three 1920 × 1080 figures from the skill folder, use Python with the optional `mudplot[render]` 2.1.0:

```sh
python3 tools/build_inspection.py --output-dir examples
```

The editable fictional data are in [the builder](../tools/build_inspection.py). `BATCH.known` is the number of known defects; `BATCH.minutes` and `BATCH.found` contain the measured elapsed minutes per batch and defects found, in **one pass, two passes** order. Both editions read these fields and calculate the changes as two passes minus one pass. The separate `PAIRED` and `INDEPENDENT` records give a `batch_id`, `method` (`ONE` or `TWO`) and `found` count; `DESIGN_KNOWN` and `DESIGN_MINUTES` set their denominator and time budget. A connector requires exactly one observation per method for the same paired ID; independent IDs are never linked.

Each PNG includes a data-derived `Description`. To package the two audience editions, run `python3 tools/build_inspection_deck.py --output inspection-editions.pptx` with the [slide builder dependencies](light-slides.md#reproduce). The slide titles are native text; the plots are images edited through the plotting recipe, not spreadsheet charts. The packer copies each description into the slide’s picture alternative and speaker notes.

## Explanation: what actually crosses the boundary?

In a fictional inspection system, a camera takes a tile image and its local processor locates flaws. Only the coordinates go to the repair station, which marks those locations on a tile map. Draw two groups, **Inspection camera** and **Repair station**. Inside the first, show the image becoming coordinates. Label the arrow crossing the groups **Flaw coordinates**; inside the second, show the marked map. A camera icon connected directly to a map would leave the reader guessing whether the whole image was sent.

If you use glass here, try it behind the group or operation the audience needs to locate. Leave the arrow and its payload label sharp; the reader should still know what is sent if all faces are flattened. Giving every successive step a more reflective finish would imply importance that the source does not establish.

In slides, make the group labels, payload and arrows editable in the slide editor. Plot measured data with a chart tool; use shapes for entities and operations, not hand-sized bars. A separate sketching or canvas tool isn't a required step.

## Progress: what changed our understanding?

**Fictional example.** Last month the tile line ran one inspection pass: 31 of 40 known defects in 9 minutes. This week a trial added a second pass on the same batch: 37 of 40 in 12 minutes. The open decision is whether 3 extra minutes per batch fit the line's time budget; no budget has been chosen yet.

Draw one timeline: **prior state → this week's action → current finding or limit**. End with the documented next action or open decision, or say no follow-up was chosen. A starting question alone is not a prior state. Use a phase when a date is unknown, and don't draw a trend across different batches or datasets. Keep the project's recognizable name as the page title.

Keep the chronology, dates and next-action line plain. If glass is used, frame only the evidence behind the latest judgment: one quiet pane for a finding and its limit, with any chart on its own opaque field inside it. Match finishes when panes on different project pages serve the same role, unless the brief distinguishes them; a headline number and a chart-backed finding may still differ.

## Check the saved export at its final size

- **Overview:** Can a reader find the next action down one column, or recall each project's headline from its card? Does a featured chart deserve the extra attention?
- **Result:** Can the reader state the gain, cost, units and matched condition without subtracting two distant values or assuming equal budgets? Keep the paired takeaway in the figure or its visible caption.
- **Study design:** Can the reader tell which points belong to the same batch? Does the figure distinguish observed variation from uncertainty in the comparison?
- **Explanation:** Can the reader trace the handoff, name the payload and distinguish it from the local input? Reopen an editable deliverable in its destination editor and check that its labels and connectors are still separate objects.
- **Progress:** Without the speaker, can a reader name what changed, against what, and what remains? Keep "not tested", "awaiting approval" and "no follow-up chosen" distinct.
