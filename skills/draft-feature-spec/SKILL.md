---
name: draft-feature-spec
description: Use when writing a spec for a feature before it's built, splitting a long design doc or spec into short pages, giving feedback on a spec that mixes product decisions with implementation detail, or documenting how an existing feature works, such as "write a spec for X", "break this doc into feature pages", or "this spec has too much low-level detail".
argument-hint: [source-doc-url-or-feature]
---

# Draft a feature spec

A feature spec is one page from [feature.md](templates/feature.md): what a person can do on one
screen or in one flow, with a fat marker sketch at the top, in at most 400 words. Most specs are
that one page.

When the work covers more than one feature, such as a long design doc, the spec becomes a small
folder of these pages rather than one long document, with two more files:

- **[README.md](templates/README.md)**: the index. It lists the pages, defines the terms every
  page uses, and says what stays off the pages.
- **[decisions.md](templates/decisions.md)**: the engineering decisions, one or two sentences
  each, with the reason and the ADR each follows or departs from. Add it only when there are
  decisions like these to record.

Start every page from its template. Fill in the template's sections in its order, and don't add
sections of your own.

## The rule the format rests on

A spec holds **decisions**, not **implementation choices**. For each sentence, ask: if the code
did this differently and still met the intent, would the spec be wrong? If not, the sentence
belongs in a ticket, a test, or the code.

| Decision: keep it | Implementation choice: leave it out |
| --- | --- |
| A deleted item leaves everyone's list at once, and comes back if it's restored. | Deletes set a `deleted_at` column. |
| Members see only changes an admin has approved. | Approvals go through a background job queue. |
| Totals show rounded, such as "~30", never as a percentage. | Totals are computed in batches of 50. |
| A shared link keeps working after the item is renamed. | The list is built from the design system's Link component. |

The people who review a spec, such as a product manager, a designer, or a partner, can read a
decision and agree or disagree with it. They can't do that when it's buried among table names.
An agent building from the spec can find the function names in the codebase on its own. What it
can't find is the intent. And detail that copies the code goes stale after the first pull request,
after which nobody knows whether the spec or the code is right.

A second test, for each sentence: someone who hasn't read the code should be able to check it
against the app.

## 1. Gather

Read every source in full: the design doc with all its tabs, the one-pager or PRD it builds on,
and the tickets. Fetch a Google Doc with `~/.claude/scripts/fetch-google-doc.ts <doc-id>`.

Then decide where the pages go:

- **The repo has `docs/features/`** (or a similar folder): write the pages there, and follow its
  README's outline where it differs from the templates here. The repo's own rules win.
- **Otherwise**: write a single page to `~/projects/drafts/<feature>.md`, or a folder of pages to
  `~/projects/drafts/<feature>-features/`. Put sketches in
  `~/projects/drafts/<feature>-features-media/`, and link images by absolute path.

## 2. Decide how many pages

Start from one page. Split only when one page can't hold the feature: it covers more than one
screen or flow, more than one kind of person, or runs past 400 words with nothing left to move
into tests. When you split, list the pages before writing any. Each page covers one thing a
person does or sees:

- **A screen, or a step in a flow**, such as a list, or one item's page.
- **Each kind of person gets their own pages.** Members, admins, and the people who host or
  operate the feature do different things, so give an admin's controls a page apart from what a
  member sees.
- **Background behavior gets a page if a person would notice it**, such as new items being sorted
  into categories within a few minutes. It uses "What happens" in place of "What you can do". Follow one
  item through its life on that page, since several of the biggest open questions usually sit on
  that timeline.
- **Engineering decisions go in decisions.md**, such as which databases it supports, where its
  code lives, or how its migrations run. Don't write a "Backend" page. It has no person in it, so
  it fills up with table columns and job-queue details again.

## 3. Write each page

Copy [feature.md](templates/feature.md) and fill it in. Write in plain words from the view of the
person using the feature, in the present tense, as if the feature already works. That holds even
when nothing is built yet: describe the finished feature, and put whatever isn't decided under
Open questions on the page where a person would run into it.

- **Terms**: define a term on the page that uses it. When there's a README, terms every page uses go there once.
- **What you can do**: one line for each thing, starting "You can…".
- **Rules**: only the ones a person would notice and rely on. Leave ordering, limits, and
  arithmetic to the tests.
- **Analytics**: describe each event and the question it answers. Don't make up event names that
  haven't been chosen.
- **API**: a summary table of the procedures or tools this feature uses, with the input and
  output shape. No types, and no field names the sources don't give. Name the field in words
  rather than invent it.
- **Open questions**: each with who decides it, when the sources say. Reviewers find this the most
  useful part.

Count the words above the Code section, leaving out headings, tables, images, and code:

```bash
awk '/^```/{c=!c;next} c{next} /^## Code/{exit} /^#|^\||^!\[/{next} {n+=NF} END{print n}' page.md
```

Over 400 words means a detail belongs in a test, or a second feature wants its own page.

## 4. Sketch each screen

Put a fat marker sketch under each page's title: the screen at low fidelity, with red handwritten
notes pointing at the parts the page's rules describe. Draw them with the `draw-tldraw-diagram`
skill and look at each PNG after rendering. A background page gets a flow sketch rather than a
screen. The README and decisions.md, when there are any, get none.

A sketch is a guess wherever the design isn't settled. Use made-up but plausible content, and
tell the user which parts you invented.

## 5. Fact-check against the sources

Before handing back, check every page against every source, with the `copy-edit` skill's fact
check. Look hardest at what you filled in, because splitting a long doc invites it:

- a rule the source scopes to one version, written as if it always holds
- a field name, event name, or reason the source never gives
- two sources that disagree, written as if one of them settled it. Put the disagreement under
  Open questions, and cut any sentence elsewhere that states one answer.

After any fix, check the sketches still match the page.

## 6. Hand back

Link the page with its word count. For a folder, show a table of the pages, what each covers,
and its word count, with links. Then list the choices
you made that the user may want to change, the parts of the sketches you guessed at, and what you
left out and where it goes instead. Apply the `unslop` skill to the pages before showing them.
