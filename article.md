# Right now, Opus 5.6 draws better diagrams than Fable 5.2

I had both models draw the same 33 diagrams, then went through the pairs with the names hidden. **I picked Opus 26 times and Fable 3 times, with 4 ties.** Opus was also cheaper: $0.54 a diagram on average, against $0.93 for Fable. The smaller Haiku 5.5 and Sonnet 5.6 drew the same set.

{{four heart}}

All four models have the loop right. Opus is the only one that drew a heart.

{{four flat}}

Haiku and Sonnet drew boxes and lines. Opus and Fable drew a floor plan with doors, and Opus also traced the way to the kitchen.

[See all 33 claims, drawn by four models](all.html)

## Opus draws the thing itself

When both parents carry a gene, each child has one chance in four of being ill, two in four of being a healthy carrier and one in four of not having the gene. Fable's pie has the right quarters. **Opus drew the parents and the two copies each person has**, so you can see where the quarters come from.

{{pair genes}}

For an alert that fires only after ten minutes above 5%, both drew the error rate. Opus put both cases on one curve, with a bar under each showing how much of the ten minutes had passed.

{{pair alert}}

## Where Fable won or tied

I picked Fable for a pair of hands counting beats, for distances in space, and for this one, about 40 hours of work. Incidents took 12 of them, against 5 planned. **Fable marked the 5 planned hours on the pie itself**; Opus added a second chart.

{{pair hours}}

The four ties include claims with one obvious form. For a team that rose from fifth to first while the other four fell one place, the drawings are nearly the same, and Fable's cost about twice as much.

{{pair ranks}}

## Paying more for Fable didn't help

Everything above was drawn at low effort, the level I voted on. Here is one claim at three levels: of 100 units of fuel, 62 are lost at the plant, 3 on the grid and 7 on standby, which leaves 28 for useful work at home.

{{levels energy low high max}}

Opus kept its flow, with widths to scale, and drew it more tidily each time. Fable began with falling bars that also show what is left after each loss. With more effort it switched to a pie that has all three losses in one colour. **The last one took 26 minutes and cost $11.78.**

| Average per diagram | low | medium | high | xhigh | max |
|---|---|---|---|---|---|
| Opus 5.6, nine simpler claims | $0.53 | $0.58 | $0.61 | $0.77 | – |
| Fable 5.2, nine simpler claims | $0.87 | $0.90 | $1.35 | $2.95 | – |
| Opus 5.6, six harder claims | $0.60 | – | – | – | $3.00 |
| Fable 5.2, six harder claims | $1.06 | – | – | – | $8.44 |

A dash means that not all of those claims were run at that level. On the harder claims, a diagram at max took Opus 9.0 minutes on average and Fable 18.7. At low, both took under a minute and a half.

More effort did help Fable in one way. Some of its low-effort diagrams were so wide that their labels came out tiny, and max effort fixed that.

## A checklist calls it a draw

For 24 of the claims there was a list of details the diagram should show, 119 in all. Fable 5.2 read every picture and ticked them off, without being told which model drew it.

| All 33 claims, low effort | Cost per diagram | Time | Details shown |
|---|---|---|---|
| Haiku 5.5 | $0.02 | 1.0 min | 110 of 119 |
| Sonnet 5.6 | $0.22 | 0.7 min | 115 of 119 |
| Opus 5.6 | $0.54 | 1.1 min | 119 of 119 |
| Fable 5.2 | $0.93 | 1.1 min | 118 of 119 |

**A gap of one detail between Opus and Fable is noise.** If the facts are all you need, Sonnet showed 115 of the 119 for $0.22.

The list also misses mistakes a person would catch. This Haiku diagram got full marks, although its "unopened" arrow starts from a box that says "opened":

{{one refund low-haiku55}}

So the checklist can't separate the two models, but the blind picks and the price do. Fable cost more on every one of the 33 claims.

## How it was run

Each diagram was one Claude Code session (`claude -p`). It got a short text and my [draw-figures](https://github.com/ydmitry/explain-skills/tree/main/skills/draw-figures) skill, and wrote an SVG. The skill sets the colours and suggests a shape for each kind of claim, so results without it could differ.

The skill normally tells Haiku to hand the job to a stronger model. These sessions had no way to do that, so the Haiku diagrams are Haiku's own.

Claude wrote the claims and the checklists. The claims are made-up situations and textbook facts, from software and money to medicine and music, with one in Ukrainian and one in Arabic.

**Nothing was redrawn.** All 33 claims were run at low effort, fewer at the other levels. Costs are what Claude Code reported for each session. Many sessions ran at once, so the minutes are rough.

The checklists changed once, after the low-effort diagrams had been scored. Eight of them asked for side details that a diagram could fairly leave out, and those details were cut. Before the cut, Opus showed 57 of 70 details on those eight claims and Fable 55. One ambiguous detail on another claim was dropped for all four models.

For the blind picks I saw each claim with its two low-effort diagrams, in random order and on random sides, and could choose either one or call it a tie.

Claude Code ran the sessions and drafted this page.

## Reasons to doubt it

The picks are one person's taste. I had seen the diagrams with their names before I voted, so I may have recognised some. Six pairs had already been singled out as examples, with names. Without those six the count is 21 to 3, with 3 ties.

Claude Opus helped choose the examples. With one try per claim, another run could change any single pair.

**An earlier look went the other way.** In November I compared Fable 5.2 with the previous Opus, 5.5, and Sonnet 5.5 on six claims, with the names hidden. I picked Fable three times, Sonnet twice and Opus once.

This is also one small job: a sentence or two turned into a small SVG. It says nothing about code, writing or larger drawings.

## See for yourself

You can [vote on the same 33 pairs](blind.html) with the names hidden. The [full comparison](all.html) has **every diagram by all four models**, at every effort level I ran, with my pick for each claim.

The data is here too: [prices and scores](data/figures.csv), [my picks](data/blind-picks.csv), and the [claims with their checklists](data/claims.json).
