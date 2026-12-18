---
name: iterate-design
description: Use when deciding how something should look or work in a user interface, such as a new page, section, chart, dashboard, warning, or control; a question like "how might this show up" or "how should we visualize this"; a request for mockups, design options, or more directions; when proposing or listing suggested improvements to an existing screen, which each need a before and after screenshot; or when the user has rejected a round of options with "none of these" or "give me more options".
---

# Iterate design

## Overview

The goal is the interface that solves the user's problem and is pleasant to use, reached in as few rounds as possible. Most wasted rounds come from three gaps, and each one shows up later as a visual correction:

- **Framing.** The design shows information when the user needed an action at a specific moment.
- **Grounding.** The design ignores where it will live, the project's existing patterns, or what the real data looks like.
- **Options.** The options are described in words, or are near-copies of each other, so the user can only reject them.

Work through the steps in order. Each one ends with something the user can correct before the next one starts.

**Size the work to the change.** A change to an existing screen, such as a color, a label, or one more column, follows the existing design: do steps 2 and 5, show the change, and skip the rounds of options. "Show the change" means a screenshot of the screen as it is and one with the change, taken the same way, never a description alone. When you suggest several changes at once, such as a critique of a screen, give each one its own before and after. A new screen, section, chart, or warning gets every step.

**Show it above the composer.** When the `impromptu-ui` skill is available, load it before step 1 and use it at every point where the user reviews or decides: correcting the framing, picking an option from a round, choosing between versions, and approving a build. Put the renders there, one card per option with the current design first, so the user can pick and comment without typing a reply. Ask in chat only when the skill isn't available.

## 1. Frame the moment

Before drawing anything, write back a short framing for the user to correct. Propose your own answer to each line instead of asking open questions:

```
Asked:    <what the user said, quoted, and where they said it>
Who:      <the person, and what they are in the middle of>
Moment:   <when this matters to them: while working, at a weekly review, when something goes wrong>
Next:     <what they do about it once they see it>
Working:  <how they would know the design is doing its job, without naming a control or layout>
Keep:     <what the design must leave as it is, such as behavior or patterns the user relies on>
Words:    <the terms for each concept, taken from the user's own documents and code>
```

**Asked** often holds a fix next to the complaint. In "The filters jump around when I search. Put them in one place," the complaint is the jumping and "one place" is a fix. Keep the fix as one option for step 3, not as the problem, and leave it out of **Working**. If Working names a control, a layout, or a count of them, it describes a fix. Rewrite it as what the user can do. "The filter bar is the same in both states" names a fix. "Showing only unread messages takes the same steps whether or not a search is typed" doesn't.

For **Keep**, find out what has to stay before round 1, rather than learning it from rejected rounds. Ask about it with the other open questions, as described below.

The **Next** line decides the shape of the design:

- If the answer is an action, such as compacting, unblocking, or replying, the design leads with that action at the moment it matters. A number on a page the user has to remember to visit is the wrong answer.
- If the answer is "understand a pattern", the design is a view to explore, and the comparison it supports is the main thing.
- If the problem lives in a few outliers, the design flags the outliers. Totals and averages across everything hide them.

For **Words**, search the user's documents, README, and code for the names they already use, and pick one word per concept. A dashboard that uses the document's vocabulary supports the document. If the user has described the request as one part of a larger product or page, name the larger thing now and treat the request as its first section. Don't invent a larger umbrella the user hasn't described.

The user's own word wins over the code's. When the user calls something by a different name, such as "folders" where the code says "collections", use their word in the Words line and in every question and card from then on, and republish any open card that uses the old word. A question in the code's words can get an answer to a different question.

When something can't be inferred, ask all the open questions together as one numbered round, as the `grill-me` skill does. Give your recommended answer for each, and word it so "yes" accepts that answer. A question that depends on another question's answer waits for the next round.

A question about something on screen shows it. Under each question, include a screenshot of the current screen with the element the question names outlined and numbered, as the `explain-with-examples` skill describes. When the answers would look different, such as keeping a row of tabs or removing it, show a quick render of each answer next to the current screen, as an Impromptu UI item with variations. The user shouldn't have to know which element "the scope tabs" means to answer the question. The framing gets the same treatment: show the current screen beside it, with the elements from **Asked** and **Keep** marked.

With Impromptu UI, show the framing as an editable draft the user can accept or correct. Do not move to step 2 until every line of the framing is settled. An answer to a question settles the line it asks about, so the user doesn't need to accept the framing separately once the answers cover every line. Say which lines the answers settled, and move on. Then start the design's section in the design log (see below).

## 2. Ground it before drawing

Gather five things. Report them in a few lines, since they limit every option that follows.

**What's already there.** When the design changes an existing screen, list each element on it that touches the problem, and the job it does for the user. When two elements do the same job, such as three controls that each open the same folder, an option that removes or merges one is often better than any option that restyles them all.

**Where it could live.** List every place the user could meet this: the existing screens and the rows, headers, and toolbars on them; a new page or tab; inline next to the thing it describes; a banner, toast, or notification; a menu bar or status bar; an email or message; a command-line output. For each, note what the user is doing there and how much space it has. If the user mentions a surface you didn't list, add it and check what it can hold before mocking anything for it.

**The design language.** Look for a design library first: a component library, design tokens, a Storybook, or a style guide in the repository or its dependencies. Use its components and tokens. If there isn't one, read the most recently written screens and note the patterns they share:

- severity and status colors, and how they are applied (tint, border, text weight)
- how numbers, dates, and durations are formatted
- controls for time ranges, filters, and paging
- empty, loading, and error states

Prefer what exists over something new. When an option breaks an existing pattern, say so on the option.

**The real data.** Query the real data before any mockup. Record:

- minimum, typical, and maximum values, and how long the tail is (median, p75, p90, max)
- how many items a list will hold, at the smallest and largest realistic scope
- empty and missing values
- relationships that look like fractions but aren't, such as "given" exceeding "requested"
- the longest realistic names and labels

Invented mockup data must reproduce this shape: the outliers, the near-empty rows, the 150-item list. Data that only shows the pleasant case hides the problems the user will find on the first real page.

**Where others solved it.** Options drawn from memory tend to be versions of one idea. Before round 1, find a few products that already do the job from step 1, and look at how they do it. Look in this order:

1. The user's own research, such as notes on competitors, interview write-ups, and analytics, in the project or a repository it links to. Note which products the users already use, and where they got stuck.
2. Other screens in this product that do a similar job. An option that reuses one costs less to build and to learn.
3. Direct competitors, which do the same job for the same people.
4. Products in other categories that do the same kind of job. For a screen where people either browse by category or search, a music app's genre pages are a reference.
5. Galleries of real product screens and flows, such as [Mobbin](https://mobbin.com) for mobile apps and [Refero](https://refero.design) for the web, and the platform's guidelines, such as Apple's Human Interface Guidelines. Search a gallery by the flow or pattern, not by the product's category.

For each reference, capture the screen where it does the job, and count the taps or clicks it takes to finish. A reference counts only once you have its screenshot. A product named from memory is a guess about how it works, so it doesn't count. When a site needs a sign-in you don't have, say so and leave it out. Stop when new references stop showing new approaches. One screen usually needs 5 to 10 page loads. Search with general terms only, and don't send the user's product name, screens, or data to an outside service.

## 3. Widen: first round of options

Before building any options, load Claude's frontend design skill (`frontend-design:frontend-design`) if it is available, and follow it for typography, layout, and visual choices. Where the project has a design language from step 2, that language wins: use the skill to make choices the existing patterns leave open, not to restyle them.

Build candidates across three axes:

- **Where it lives,** from step 2.
- **What form it takes,** from [ui-forms.md](ui-forms.md). Read the catalog section for each job the design has to do, and consider every form there before choosing.
- **What happens to the elements already there,** from step 2. Each one can stay, go, merge with another, move, or show at a different time, such as only before the user types.

On an existing screen, at least one option removes or merges an element. Rearranging the same controls in every option keeps every option inside the fix the user first proposed.

Show **5 to 8 options** that differ in form, location, or what happens to the existing elements, not in styling. Three tints of the same card count as one option. Each option has:

- a one-line label naming its form and location, such as "Banner above the composer with a Compact button"
- the reference from step 2 it came from, or "new" when none did
- one sentence on when it would be the right choice
- what it gives up

Then recommend one, and say why in terms of the framing from step 1.

## 4. Show every option as a real render

Every option is an image, never only a description. Render it in the real screen, next to the real header and surrounding content, using the components from step 2 and data shaped like step 2's findings. A mockup on a blank page makes every option look fine.

For each option, show:

- the current design first, so the change is visible
- the typical case and the extreme cases from step 2: the outlier, the empty state, the longest list
- a wide and a narrow layout, when the surface can be narrow

Show the round above the composer with Impromptu UI, one card per option with its renders, so the user can pick and comment on each item. Without it, use the review surface the environment provides, such as a review panel or a page of side-by-side screenshots. For charts, follow the dataviz skill if it is available.

## 5. Narrow: second round

When the user picks a form, show **3 or 4 versions of it** that vary the details that change how it reads:

- density and how much is shown before a click
- labels and units, read aloud as a sentence ("148 requested · 241 given", not "241 of 148")
- how severity or state is shown, using the existing colors from step 2
- the threshold or rule that makes it appear

When the user combines parts of several options, such as "B's layout with D's numbers", build the combination as its own render before building it for real.

## When a round is rejected

"None of them yet", "I don't love these", and "more options" mean the round missed. Don't produce near-copies of the rejected options. Instead:

1. Ask which option came closest and what was wrong with it, unless the feedback already says.
2. Rewrite the framing from step 1 with what the feedback taught, and show the changed lines before building more options. A rejected round often means a **Keep** line was missing, or **Working** named a fix. Check the grounding from step 2 as well, such as a surface or an existing pattern you missed.
3. Ask about anything that has to stay and that the feedback exposed, as one round of questions with recommended answers and a marked screenshot under each, as in step 1.
4. Widen to forms, locations, changes to the existing elements, and references from step 2 that no earlier round tried. When every reference has been used, look for more in the places step 2 lists.

Record the rejection and its reason in the design log (see below). Never show a rejected option again without saying what changed.

## Keep a design log

Keep the state of every design in one markdown file, not only in the chat. Chat history gets compacted or scrolls away, and feedback that lives only there gets lost: a naming the user doubted comes back two rounds later, or a request inside a longer comment never gets built. Put the file outside the repository, in the thread's storage directory if the environment has one, otherwise in `/tmp/<topic>-design-log.md`, and tell the user where it is.

Read the log at the start of every turn that touches a design, and always after the conversation has been compacted. Update it before reporting.

The log has one section per design, and every design in it has a status:

```markdown
## Context warning (round 2, waiting on the user's pick)
Framing: <the lines from step 1>
Depends on: Page row tint (should use the same colors)

- Round 1: strip, card, meter. Picked: meter.
- Round 2: amber vs red thresholds. Open.

Asks:
- [x] One-click Compact (round 1 feedback)
- [ ] Hide on archived threads (round 2 feedback)

Rejected, with reasons:
- Badge on the header button: "doesn't work for the menu bar"

## Ambition view (parked: user switched to review velocity)
```

Rules for the log:

- **Each design has a short name**, used everywhere: review items, image captions, messages. Rounds are numbered, such as "Context warning, round 2". When the user renames something, rename it in the log and on the review surface in the same turn.
- **Every design has one status:** exploring, waiting on the user, building, built, parked, or dropped. When the user changes direction, mark the old design parked or dropped with the reason. Never leave it open by default.
- **Split each round of feedback into separate asks**, one checkbox each. A comment such as "A's labels, add issues, show trends, let me click into the list" is four asks, and each is either done, scheduled into a later round, or confirmed as dropped.
- **Your own open questions count as asks.** When you raise a problem, such as charts flattening on a shared scale, it goes in the log until the user decides it.
- **Check the log for related work** before starting a new design. If an earlier, parked design covered the same ground, say so and carry over its findings and rejections.
- **A pick in one design doesn't decide another.** When two designs depend on each other, record it under both and ask which one leads.

**Close or park, don't carry.** Don't repeat a list of open items at the end of every message. When an item has stayed open for two rounds of other work, ask once whether to do it now, park it, or drop it, and record the answer. To keep to one question per message, state a default instead of asking, such as "I'll park the flat-lines fix unless you want it now". Keep the review surface matching the log: when a design is picked, built, renamed, parked, or dropped, update or remove its open items there.

End each report with a short status line for each active design: its name, its round, and what it is waiting on. When the round ends on a choice, such as which option to build or whether to build the picked one, ask it above the composer with Impromptu UI, not in chat.

## 6. Check the build against the moment

After building, open it in the real app with real data, and read it as the user would at the moment from step 1:

- Does every number and label read correctly as a sentence, without explanation?
- Do the longest lists page or truncate, and does the emptiest case say something useful?
- Are the outliers visible, rather than hidden by a median or a shared scale?
- Can the user take the action from step 1 right where they see the problem, and does it work?

Fix what fails before reporting. In the report, show the result as images, following show-dont-tell if it is available, and say which checks were done on real data and which only on fixtures.

## Common mistakes

| Mistake | Fix |
| --- | --- |
| Adding numbers to every row when the problem is a few outliers | Flag the outliers where the user will see them, with the action next to the flag |
| Mocking only the target surface, then learning about another one | List every surface in step 2 and confirm which ones matter |
| Inventing a new color or badge style | Use the design library, or the pattern the newest screens use |
| Mockup data that is evenly spread and well behaved | Copy the real distribution: tails, empties, long lists, long names |
| Describing options in a list and asking the user to pick | Render each one, current design first |
| Asking in chat which option to build | Show the options and the question above the composer with Impromptu UI |
| Five options that are the same layout restyled | Vary form and location; use the catalog |
| Every option rearranges the same controls | Vary what happens to the existing elements: remove, merge, move, or show at a different time |
| Taking the user's proposed fix as the goal | Quote it under Asked, keep it as one option, and write Working without it |
| A question that names an element without showing it | Put a screenshot under the question with the element outlined, and a render of each answer when they look different |
| Options drawn from memory | Find references in step 2, and label each option with the one it came from |
| Listing references from memory | Count a reference only once it has a screenshot |
| Asking in the code's words after the user named it differently | Switch to the user's word in Words and on every open card |
| Holding round 1 for a separate Accept after the questions are answered | Treat each answer as settling its line of the framing |
| Learning what has to stay from rejected rounds | Ask about Keep in step 1, as one round of questions with recommended answers |
| Using a mean, or a median alone, for durations | Show median with p75 and p90, or a count past a threshold |
| Repeating "still open" items at the end of every message | Ask once whether to do, park, or drop each one, and record it in the design log |
| Losing earlier feedback after the chat is compacted | Read the design log before continuing any design |
| Naming the feature after its first part | Name the larger thing in step 1; the first part becomes a section |
