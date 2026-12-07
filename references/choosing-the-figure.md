# Choose the figure by the question

## Overview: compare across rows or read one project at a time?

For “What's next?”, put each project on a row of a plain table. Align its next action under the same heading as the others. Leave an unknown state empty or mark it as unknown; do not turn a missing entry into a priority. For “What should I remember about each project?”, give each project a card with its own headline and the unit or baseline that gives the headline meaning.

A small chart on an overview amounts to an editorial choice: one result gets more attention. Keep it when that result opens the discussion. Compare the same overview with the same values as plain text instead. If the chart only repeats the numbers, or implies a ranking across unlike units, leave it out.

## Result: what did the improvement cost?

**Fictional example.** A tile inspector runs two methods on the same batch with 40 known defects. One pass finds 31 in 9 minutes; two passes find 37 in 12 minutes. The second method finds **6 more defects for 3 extra minutes per batch**. The batch is matched; the time budget is not. These two observations do not establish what either method would find at an unmeasured time.

![One pass: 31 of 40 defects in 9 minutes. Two passes: 37 of 40 in 12 minutes.](../examples/inspection-tradeoff.png)

Use measured cost on one axis and outcome on the other when the reader needs the tradeoff. Label the observed methods; don't connect dots if the line would imply unmeasured operating points. If the reader needs an exact value for each setting, a table with adjacent outcome and cost columns may work better. For a bar chart, measure length from zero and keep comparable bars on the same scale; don't put seconds and counts on one scale. Keep the plotting field opaque and the units, denominator and comparison group visible at the intended size. Compute differences from the source values before rounding for display.

Use the project's plotting library or a data-backed chart in the destination editor. `mudplot` is one option, not a skill dependency. Keep the values and plotting recipe so the figure can be regenerated. This optional recipe uses `mudplot` 2.1 with its render support and writes the image in the current directory:

```python
import mudplot as mp

samples = {"method": ["One pass", "Two passes"], "minutes": [9, 12], "found": [31, 37]}
chart = (mp.plot(samples).theme("publication").scatter("minutes", "found")
         .labels(x="Minutes per batch", y="Known defects found (of 40)")
         .xlim(8, 13).ylim(28, 40).size(6, 3.4))
fig = mp.render(chart.spec)
ax = fig.axes[0]
for method, x, y in zip(samples["method"], samples["minutes"], samples["found"]):
    ax.annotate(f"{method}: {y} in {x} min", (x, y), xytext=(0, 9),
                textcoords="offset points", ha="center", fontsize=11)
gain = samples["found"][1] - samples["found"][0]
cost = samples["minutes"][1] - samples["minutes"][0]
ax.set_title(f"{gain} more defects for {cost} extra minutes per batch", loc="left", pad=12)
ax.set_xticks(range(8, 14))
ax.set_yticks([28, 32, 36, 40])
fig.savefig("inspection-tradeoff.png", dpi=180, bbox_inches="tight", pad_inches=0.12)
```

## Explanation: what actually crosses the boundary?

In a fictional inspection system, a camera takes a tile image and its local processor locates flaws. Only the coordinates go to the repair station, which marks those locations on a tile map. Draw two groups, **Inspection camera** and **Repair station**. Inside the first, show the image becoming coordinates. Label the arrow crossing the groups **Flaw coordinates**; inside the second, show the marked map. A camera icon connected directly to a map would leave the reader guessing whether the whole image was sent.

In slides, make the group labels, payload and arrows editable in the slide editor. Plot measured data with a chart tool; use shapes for entities and operations, not hand-sized bars. A separate sketching or canvas tool isn't a required step.

## Check the saved export at its final size

- **Overview:** Can a reader find the next action down one column, or recall each project's headline from its card? Does a featured chart deserve the extra attention?
- **Result:** Can the reader state the gain, cost, units and matched condition without subtracting two distant values or assuming equal budgets? Keep the paired takeaway in the figure or its visible caption.
- **Explanation:** Can the reader trace the handoff, name the payload and distinguish it from the local input? Reopen an editable deliverable in its destination editor and check that its labels and connectors are still separate objects.
