---
name: iterate-ux
description: Use when a change is to how a person gets a job done in an interface, not to how a screen looks, such as what a tap leads to, which steps a job has, whether a step should exist, where a step happens, or how the same job works on different screens; when two controls or screens that do the same job feel inconsistent; when the user asks for a flow, a breadboard, a wireflow, fat-marker sketches, or taps and clicks before and after; and when rounds of screen options keep being turned down over what a tap does. Settles one flow, then hands it to iterate-design to draw the screens.
---

# Iterate UX

## Overview

This skill settles how a job goes before anyone draws a high-fidelity screen. Screen
options that stand in for an unmade flow decision, such as what a tap does or whether a
step should exist, get turned down for reasons no visual change can fix.

It takes any change to how a person gets a job done: what a tap leads to, which steps a job
has, or how the same job works on different screens. Changes to how something looks go to
`iterate-design`. When a request has both, this skill settles the flow first and then hands
it to `iterate-design`.

The work happens on a canvas: a tldraw drawing of screens joined by arrows, each arrow
labelled with the tap or typing that leads to the next screen. Today's flow uses real
screenshots. Each option uses rough sketches, so the discussion stays on steps and not on
styling.

**Show it above the composer.** When the `impromptu-ui` skill is available, load it before
step 1. Every point where the user corrects or picks something goes there: the job and its
modes, today's canvas, each round of options, and the settled flow.

**Run each round by the shared rules.** Load
[rounds.md](../iterate-design/rounds.md) from `iterate-design`
(`~/.claude/skills/iterate-design/rounds.md`) before step 1.
It covers what both skills do in every round: the where-things-stand card, one decision per
round, the fresh reviewer, the Decided list, and what to do when a round is turned down.
This skill adds what's its own: the modes, today's flow from live data, the canvas, the
counts, the breadboards, and the reviewer's checks in step 6.

**Keep a flow log.** Keep the state in the design log `iterate-design` describes, in a
section for this flow: the job, the modes, each round, the Decided list rounds.md
describes, and the breadboards' paths. Read it at the start of every turn that touches the
flow.

**Rough until the breadboards are approved.** Rounds here use rough sketches and tldraw
breadboards. When the user approves the breadboards for every state, the flow is settled
and high-fidelity work starts in `iterate-design` (step 8), never before.

## 1. Name the job, the step, and the modes

Before drawing any option, write this down for the user to correct. Propose an answer for
each line instead of asking open questions:

```
Asked:      <what the user said, quoted, and where>
Job:        <what the person is trying to get done, in their words, such as "decide what to cook tonight">
Step:       <the step of that job the change touches>
Households: <the kinds of household that do this step differently, and how many of each, from the data>
Modes:
  <mode>:   knows <what they know>, not <what they don't> → the screen owes them <what>
  ...
Handoffs:
  <mode> → <mode>: <what starts it> → <what should carry over, and what shouldn't>
Same job elsewhere: <other screens where the same job happens>
Working:    <how the user would know the flow works, without naming a control>
```

**Modes are defined by what the person knows.** Browsing is when they don't know what they
want yet, and the screen owes them ways in. Searching is when they know what they want but
not where it is, and the screen owes them finding it wherever it's filed. A shopping list in
a store is a third: they know what (it's the list) and the store decides where, so the screen
owes them walking order. Donna Spencer's [four modes of seeking
information](https://boxesandarrows.com/four-modes-of-seeking-information-and-how-to-design-for-them/)
(known item, exploratory, don't know what you need to know, re-finding) are a checklist for
modes you missed.

A mode changes what a control means. A category is a way in while browsing, and at most a
label on a result while searching. A request to make two controls look alike is often a
handoff problem: what happens when the person moves from one mode to the other. Name the
handoffs and what each should carry. Carrying too much is a failure too: a search narrowed
to where the person was browsing misses what's filed elsewhere.

**Households** come from the data, not from personas. Split them where the step goes
differently, such as a library of 15 recipes against one of 750, or one store against
three. Leave the split out when the step goes the same for everyone.

**Where the job is written down.** Look for the project's own record of jobs first, such as
a jobs doc or each feature doc's opening paragraph, and use its words. When the job, the
step, or its modes aren't written anywhere, propose where to write them once the user
settles them (see Open questions).

**When the step isn't known yet,** such as a review with findings spread across a whole flow,
draw today's canvas of the whole flow first (step 2), with every finding on it, and ask which
step to settle first. Then write this framing for that step.

Ask what can't be inferred as one numbered round, with a recommended answer for each, as
`grill-me` does. Don't move on until every line is settled.

## 2. Show today's step from live data

Draw how the step goes today on a canvas, before any option. Until there are options, the
canvas is today's rows alone, shown as one image. It shows:

- **A screenshot of each state the step can be in.** Take them from the project's stories
  or its screenshot script, at a phone width, one per state. A state with no story gets a
  rough sketch labelled as one, not a screenshot from another state.
- **The arrows between them,** labelled with the tap or typing, in the order a person
  meets them, one row (lane) per mode or handoff.
- **What people actually do,** from the product's analytics: visits to each screen, the
  events the step sends, and how often each path is taken. Give the date range and the
  counts. A count that's tiny is a finding, such as "300 visits to Recipes, 4 typed
  searches", and changes which mode matters most. Don't name people. When the events can't
  tell the steps apart, such as several steps sharing one page address, say so on the
  canvas, count what they can tell apart, and add a finding that names the event or
  property that would split them. Don't estimate the split.
- **What an agent can do there,** from the project's list of agent or MCP tools, such as a
  feature doc's tools section, as its own lane: one tool box per stage of the job, in the
  column of the screen that does the same job. Note where the agent can do something the
  screen can't, or the other way around.
- **The same job on other screens,** as more lanes on the same canvas, so differences show
  side by side.
- **Findings as notes** under the screen each is about, with the source: a `file:line`, a
  count, a quote. A finding about the whole flow, such as a count across every screen, goes
  in the band across the top.

Then draw a **breadboard** of the places in the flow with tldraw: a box per place, the
elements it has to include listed inside it, and arrows labelled with the element that leads
to the next place. List every element a person can act on or needs to see, read from the
screenshot and the screen's code, not from memory. [breadboard.mjs](breadboard.mjs) draws it
from a JSON file through `draw-tldraw-diagram`, and writes a PNG and a `.tldr` beside it:

```bash
node ~/.claude/skills/iterate-ux/breadboard.mjs <dir>/breadboard-today.json --out <dir>/breadboard-today.png
```

```json
{
  "title": "Breadboard: Recipes today",
  "places": [
    { "id": "recipes", "name": "Recipes (browsing)", "col": 0, "row": 0, "elements": [
      { "text": "Add (+)", "to": "add" },
      { "text": "Browse all categories", "to": "browse" },
      { "text": "Tabs: Meals & dishes, Protein, Cuisine" },
      { "text": "Search field", "to": "results", "label": "type" } ] },
    { "id": "results", "name": "Search results", "col": 1, "row": 0, "elements": [
      { "text": "Clear ×", "to": "recipes" } ] }
  ],
  "bends": { "recipes>browse": -240 }
}
```

- `col` and `row` place each box on a grid. Put places that link to each other next to
  each other. With `"layout": "columns"`, each column stacks its places instead, which
  keeps destinations beside one tall screen rather than below it.
- A `to` that names no place in the file draws a dashed stub box named by `toName`, so a
  breadboard of one screen doesn't need every other screen written out.
- Each element that leads somewhere shows its destination inside the box and gets one
  arrow, shared with any other element on the same place that leads to the same place.
- In an option's breadboard, mark changes from today with `status`: `new`, `moved`, or
  `dropped`, which draws the element struck through in red and leaves its arrow out.
- When an arrow crosses a box or a label, give it a bend under `bends` (`"<from>><to>"`,
  in units; negative bends up and left) and add `topGap` for an arrow bent over the top
  row. Look at the PNG after every render.

Keep the breadboard files with the canvases and update them each round: an element the user adds or
drops, or a screen an option adds. Rounds lose elements quietly when nobody lists them, such
as a Browse all categories button, an add button, or a Go to meal plan button that a redrawn
screen left out.

Show today's canvas and let the user correct it before drawing options. A wrong picture of
today makes every option wrong.

## 3. Confirm where things stand

Publish the where-things-stand card from rounds.md and wait for the user to confirm it. Its
framing lines are the job, the step, the modes, and the handoffs from step 1. List the
flow's decisions there, such as what a search covers, how a person reaches a category, and
whether the list has a store mode, with the one the others depend on open and the rest
parked.

## 4. Find how others handle the job

Before drawing options, find how other products and the platform handle this job and these
modes. Follow "Where others solved it" in `iterate-design`'s step 2: the user's research,
other screens in this product, direct competitors, products from other categories that do
the same kind of job, galleries such as Mobbin, and the platform's guidelines, such as
Apple's Human Interface Guidelines. Search by the job and the mode, such as "search within a
category, results from everywhere", not by the product's category.

Look at how each reference moves between screens, not how it looks: what a tap leads to,
what carries across a handoff, how many steps the job takes. Count its taps. A reference
counts only once you have its screenshot.

## 5. Draw the options

Each round settles the one open decision from step 3, named at the top of the round, as rounds.md says. Draw
**3 to 5 options** for it that differ in their steps: what a tap leads to, which steps exist,
where a step happens, what carries across a handoff. Two options with the same steps and
different controls are one option; that difference is for `iterate-design`.

- Every option covers every mode and handoff from step 1, and every screen from "same job
  elsewhere".
- At least one option removes a step or merges two screens.
- At least one option comes from a reference outside the app's own components.
- The user's proposed fix, if **Asked** has one, is one option, not the frame for all of
  them.
- Every element on each screen's breadboard is in the option, in the same screen or a new
  place the option names. An option that leaves one out says so on its card, with why.

**Options go on today's canvas, below today.** In each lane, today's row stays on top and
each option gets a row directly below it, step by step in the same columns, so a step and
its replacement line up. The canvas's title names the round's decision. Each option's row
has:

- its steps: a step it leaves as today is drawn faded, a changed or added step is outlined
  and labelled, and a removed step is a dashed red box where it used to be
- an answer note under each step, saying how it answers the finding above it on today's
  row
- its counts, beside the row's name

Changed and added screens are rough sketches: a few labelled rows, no colors beyond picked
and not picked, no styling.

### Count taps, typing, and decisions

Count each lane for each kind of household, the way the [keystroke-level
model](https://en.wikipedia.org/wiki/Keystroke-level_model) does, and put the counts beside
today's:

- **Taps:** every tap or click, including the one that focuses a field. A scroll to find
  something counts as one tap per screenful.
- **Typing:** characters typed. Use the median from the analytics when the step records it,
  otherwise a realistic word.
- **Decisions:** each point where the person has to choose among things on screen or judge
  whether what they see is what they wanted, the model's mental step. Put one before each
  tap that picks among options, and none before a tap that only confirms or continues.

Counts are relative: they show which option asks less, not how long a real person takes, and
they miss first-use confusion. The walkthrough in step 6 covers that.

### The canvas file

[canvas.mjs](canvas.mjs) lays out a canvas from a JSON file and renders it with
`draw-tldraw-diagram`. It writes four files side by side: a PNG for the card, an SVG, a
`.tldr` the user can open and mark up in tldraw, and an HTML page that pans and zooms the
SVG in a browser, with links to the PNG and the `.tldr`. Run it with the sandbox disabled,
since tldraw loads its fonts from its CDN:

```bash
node ~/.claude/skills/iterate-ux/canvas.mjs <dir>/search.json --out <dir>/search.png
```

```json
{
  "title": "Decision 1: what a search covers",
  "subtitle": "The job and the modes, in a line or two.",
  "band": ["Analytics, last 30 days: 300 visits to Recipes, 4 typed searches."],
  "lanes": [
    {
      "title": "Browse, then search",
      "today": {
        "counts": "2–4 taps · 5 typed · 1–3 decisions",
        "steps": [
          { "id": "t1", "caption": "Browsing, Protein tab", "image": "../shots/protein-tab.png" },
          { "id": "t2", "tap": "type a\nsearch", "caption": "Chips are meal kinds", "image": "../shots/search.png" },
          { "id": "t3", "tap": "tap\nDinners", "caption": "Narrowed to Dinners", "image": "../shots/dinners.png" }
        ]
      },
      "options": [
        {
          "name": "A. Your place first",
          "counts": "2 taps · 5 typed · 1 decision",
          "steps": [
            { "same": "t1" },
            { "id": "a2", "change": "changed", "tap": "type\n\"curry\"", "caption": "Everywhere, Chicken first",
              "sketch": ["# Recipes", "~ In Chicken", "- Chicken curry", "~ Everywhere else", "- Thai green curry", "[curry  ×]"] },
            { "id": "a3", "change": "removed", "what": "narrowing to a chip" }
          ]
        }
      ]
    },
    {
      "title": "The same step through an agent",
      "today": { "steps": [{ "id": "g1", "col": 1, "tool": { "name": "recipes_search(query)", "text": "Title words only." } }] }
    }
  ],
  "notes": [{ "at": "t3", "text": "A chip narrows the search, so a curry filed under Soup drops out." }],
  "answers": [{ "at": "a3", "text": "Answers t3: nothing narrows a search, so nothing drops out." }],
  "counts": { "title": "Taps · typing · decisions", "columns": ["Today", "A"], "rows": [["Large library: find a curry filed under Dinners", "2–4 · 5 · 1–3", "2 · 5 · 1"]] }
}
```

- A step is an `image` (a screenshot, relative to the JSON file, with an optional `crop`
  of `{x, y, w, h}` in the image's pixels), a `sketch`, or a `tool` (an agent's tool call,
  `{name, text}`).
- `sketch` is a list of rows: `# heading`, `[a field]`, `(chip) (picked chip*)`,
  `tab | picked tab* | tab`, `= a button`, `■ a dark band`, `~ a section heading`,
  `- a list row`, `> grey small text`.
- `tap` labels the arrow into that step from the one before it. Use `\n` to keep the label
  narrow.
- `col` puts a step in a column other than its place in the list, to line it up under
  today's step that does the same job.
- In an option, `"same": "<today's step id>"` repeats today's step, faded. `change` is
  `changed`, `added`, or `removed`; a removed step takes `what` and no picture.
- `notes` and `answers` attach to a step by `at`. Several on one step stack under it.
  `band` holds findings about the whole flow.
- `screen` (`{w, h}`, default 200×400) and `gap` (default 170) change the layout.

Fix every line the renderer prints under "Layout problems", then look at the PNG, following
`draw-tldraw-diagram`'s steps. A canvas of a whole flow can run well past 2,000 units wide or
tall: the card shows the PNG, and the HTML page is for reading it closely. When the user
edits a `.tldr`, render from it, not from the JSON.

## 6. Evaluate before showing

Run the evaluation rounds.md describes. Besides what it lists, give the reviewer the settled
block from step 1 (job, modes, handoffs, households, Working), today's breadboard PNG and each
option's, each option's counts, and the counting rules from step 5. Ask it to check:

- **Each mode and handoff:** does every option give each mode what step 1 says it's owed,
  and draw every handoff, including the way back?
- **A cognitive walkthrough at every step,** as a first-time household: will they try to
  reach the right result, will they notice the action, will they connect the action to that
  result, and will they see that they're making progress? The last question catches flows
  that end without the person knowing they're done.
- **Dead ends:** a screen with no way forward or back, or a state nothing reaches.
- **Breadboards:** every element on today's breadboard is in the option and still leads
  where the breadboard says, or the option says it drops it.
- **Counts:** recount each lane from the arrows and compare with the table.
- **Claims:** each note and subtitle against what the canvas shows. A reference named
  without a screenshot doesn't count.
- **Sameness:** two options with the same steps.
- **Working:** whether each option meets the Working line, and which households it helps.

## 7. Show the round

Above the composer with Impromptu UI: one card for the round, since the options are already
side by side on the canvas, with an item per option for the user to pick and comment on.
Before any options exist, today's canvas is a single image, not a before and after pair.

Each option's item shows its breadboard and then the canvas as two variations, since a card
shows a picture only as a variation, not from a Markdown image in its summary. Its summary
says, in order:

```markdown
[option-a-breadboard.tldr](/absolute/path/option-a-breadboard.tldr) · [canvas, zoomable](/absolute/path/search.html)

<how it works, in one or two sentences, and the recommendation>

Checked against the breadboard: <every element kept, or which ones it adds, moves, or drops, and why>
```

Then the counts against today, what it gives up, and what the evaluation found. Recommend
one option, in terms of the modes and Working. Pin each canvas's HTML page, and each
canvas's and breadboard's `.tldr`, with `bb impromptu-ui pin`, so the user can open the
canvas in a browser and mark the files up in tldraw. tldraw.com has no link that opens a
local file: say to open tldraw.com and use File › Open. When the user marks a file up, read
their marks from the `.tldr` and answer them on the canvas or breadboard, re-rendering from
the `.tldr` rather than the JSON.

When the user picks one, record it in the Decided list and take the next open decision, as
rounds.md says.

**When a round is turned down,** follow rounds.md. In the framing from step 1, a missed
round usually means a mode or a handoff is missing or wrongly defined, or the households
split in a place the canvas didn't show.

**When every decision is closed,** show the breadboard for each state of each screen, one
item per state with its breadboard as the first variation, and ask the user to approve
them. Their
approval settles the flow.

## 8. Hand the settled flow to iterate-design

Once the user settles the flow, write it down and hand it over:

```
Flow:       <name>
Job / step: <from step 1>
Modes:      <each mode and what the screen owes it>
Handoffs:   <each, with what carries over>
Breadboard: <path to the settled option's breadboard PNG and .tldr>
States:     <every state each screen needs, such as empty, searching with no match, at a store>
Counts:     <the settled option's table against today>
Canvas:     <path to the canvas's PNG, .tldr, and HTML page>
Left to visual design: <what the flow doesn't decide, such as the control's form>
```

Then load `iterate-design` with this as its starting point. Its framing takes **Asked**,
**Working**, and **Keep** from the settled flow, so the user doesn't answer those again.
Its high-fidelity rounds stay one narrow question each, such as how a kind of category
looks or where a count goes, and every option in them is checked against the approved
breadboards: an element missing from a render is a defect, not a design choice. Each
option's card also says which design library components it uses as they are, which it
changes and how, and which it adds new. If
the job and its modes weren't written down before, write them where the user chose in
step 1.

## Common mistakes

| Mistake | Fix |
| --- | --- |
| Drawing options before today's flow is on a canvas | Show today first, from screenshots and analytics, and let the user correct it |
| Modes named after controls ("tab mode", "chip mode") | Name each mode by what the person knows and doesn't |
| Carrying everything across a handoff | Ask what the next mode owes the person; a search narrowed to where they browsed misses things |
| Options that differ only in the control | That's one option. Vary steps, handoffs, and where a step happens |
| Styled mockups on the canvas | Rough sketches for anything new; real screenshots only for what exists today |
| Findings in a list under the canvas | Each finding is a note beside the screen it's about |
| Each option on its own canvas | Put each option in a row below today's, aligned step by step, so a step and its replacement line up |
| High-fidelity options before the breadboards are approved | Stay on rough sketches and breadboards until the user approves them |
| A redrawn screen quietly loses a button | Keep a breadboard per screen; each option keeps every element or says it drops it |
| Counts with no household | Count per kind of household; an option can help a large library and do nothing for a small one |
| Analytics described, not counted | Give the date range and the numbers |
| Options only from the app's own components | Find references in step 3; at least one option comes from outside the app |
| Handing iterate-design a flow it has to re-ask about | Write the settled flow block, and start iterate-design's framing from it |

## Open questions

These are proposed and waiting on the user's decision. Until then, follow the proposal.

- **Where jobs are written down.** Proposed: one `docs/jobs.md` in the project, a section
  per job with its steps, modes, and handoffs, linked from each feature doc the job touches.
- **Kinds of household.** Proposed: split by what the data shows changes the step, such as
  library size or number of stores, and say when there's no split.
