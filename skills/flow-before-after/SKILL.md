---
name: flow-before-after
description: Use when the user asks for an index.html, a page, or a gallery showing the before and after of every screen or state in a flow, such as "give me an index.html with before and after states", "show me the before and after of the impacted screens", or "put before and after side by side for all of these", and for the rest of that thread, whenever a change re-shoots a screen in the flow.
---

# Flow before and after

One local `index.html` that shows every screen a change touches, before and after, side by
side, in the order a user meets them. The user opens it once and keeps it open across the
thread. Each time the work changes a screen, the page changes with it.

The page is built from a manifest, `flow.json`, by [build-page.mjs](build-page.mjs). Edit
the manifest and re-run the script; never hand-edit `index.html`.

## 1. Pick the folder

- When the work will become a pull request, use the PR draft's media folder,
  `~/projects/drafts/pull-request-<slug>-media/`, so the `draft-pr-description` skill can use
  the same screenshots.
- Otherwise use `~/projects/drafts/<slug>-flow/`.

Screenshots, `flow.json`, and `index.html` all live in that folder, with no subfolders.

## 2. List the screens and order them

List every screen and state the change reaches: each page, sheet, dialog, and empty,
loading, error, and signed-out state. Include screens where the change is invisible but a
reader might expect one, captioned "No visible change" with the reason.

Group the screens into sections by **how far the user has set things up**, least
configured first: a brand-new account before any setup, then each step that adds data or
settings, ending with everything configured. Within a section, order screens as the user
reaches them. Screens that appear at every stage, such as settings or an agents page, go in
a last section of their own. When the user names a different order, use theirs.

Show the list as section headings with screen titles before capturing, so the user can
add a state you missed. With Impromptu UI available, use an inline card for it.

## 3. Capture

Name each file `<screen>-before@<width>.png` and `<screen>-after@<width>.png`.

- **Before** comes from the base branch: a `git worktree add /tmp/<slug>-before origin/<base>`
  with its own dev server or Storybook, never a stash in the working checkout. Note the
  commit in the page caption.
- **After** comes from the working tree.
- Use the project's existing capture path when there is one: a screenshot script, Storybook
  stories with fixtures per state, or a Playwright test. Otherwise script Playwright against
  the dev server with seeded data for each state.
- Take every side at the same viewport, the same data, and the same scroll position. The
  default widths are 390, 768, and 1280; use fewer when the user only asked for phone.
- Capture every variation at every width the before has. Name variations
  `<screen>-a@<width>.png`, `<screen>-b@<width>.png`, and so on.
- Look at every image before it goes on the page. A screenshot of a login redirect or an
  error overlay is worse than none.

A screen that is new has no before; one that is removed has no after. Say so in the
manifest rather than reusing a neighbouring screenshot.

## 4. Write flow.json and build

The page shows every permutation of a screen at once: one row per device width, and in
each row the before and every variation side by side. Images display at a capped review
size for their width (about 280px for a phone, 360 for a tablet, 520 for a desktop), never
stretched to fill the page. A screenshot taller than about twice its display width scrolls
inside its frame, and clicking any image opens it full size.

The sticky bar at the top filters the permutations:

- **Width**: All, or one device width.
- **Size**: S, M, or L, which scales every image from the capped size.
- **Show**: a checkbox per column label (Before, After A, After B...), when a screen has
  variations, so the user can compare Before against one option at a time.
- **Only round N**: the screens that changed in the latest round.

```json
{
  "title": "Before and after: no Fred Meyer by default",
  "caption": "Ordered from the least configured household to the most. Before is `main` at 3aefb65; after is this branch.",
  "widths": [390, 768, 1280],
  "sections": [
    {
      "title": "No stores saved",
      "caption": "Optional line under the section heading.",
      "screens": [
        {
          "id": "stores-first",
          "title": "Your stores, no receipts yet",
          "caption": "Before: “No stores yet”, Fred Meyer first. After: **Where do you shop?** with every common chain.",
          "before": "stores-first-before",
          "after": "stores-first-after",
          "round": 1
        },
        { "id": "setup-ready", "title": "Add to cart setup, ready", "before": null, "after": "setup-ready", "widths": [390] },
        {
          "id": "header",
          "title": "Header, out of sync",
          "before": "header-before",
          "after": ["header-a", { "base": "header-b", "label": "After B: icon" }, "header-c"]
        }
      ]
    }
  ]
}
```

- `before` and `after` are file names without the width suffix. `null` shows "Didn’t exist
  before" or "Removed". `{ "none": "text" }` shows other text; `{ "base": "...", "label": "..." }`
  renames a column.
- **Variations**: an `after` array shows design options side by side, labelled After A, B,
  C unless you give a `label`. Use a label that names the idea ("After B: icon"), so the
  Show checkboxes read clearly. Keep the same labels for the same options on every screen,
  so unchecking one hides it across the whole flow.
- **Device widths**: `widths` at the top lists the widths captured for every screen. A
  screen can override it with its own `widths`, such as a sheet that only exists on a
  phone. A width the manifest names but the folder lacks shows a red "Not captured" box.
- `pattern` sets the file name, default `"{base}@{w}.png"`. Use `"{base}@{w}x844.png"` when
  the capture script puts the height in the name.
- `display` overrides the capped display width per device width, such as
  `{ "1280": 640 }`, when a desktop layout is too small to read at the default.
- Captions say what changed in words a user would use, one or two sentences. They take
  `code` and `**bold**`.
- `round` is the round of feedback in which the screen last changed. Screens from the
  latest round get a badge, and the page gets an "Only round N" filter.

```bash
node ~/.claude/skills/flow-before-after/build-page.mjs ~/projects/drafts/<folder>/flow.json
```

It writes `index.html` beside the manifest, and lists any screenshot the manifest names
that is missing, exiting 2. Fix every missing file before showing the page.

Take a screenshot of the page at a laptop size, such as 1440 wide, and look at it before
linking it: check that before and each variation line up in one row at the phone width,
and that no image runs off the page unreadably small.

Link the page by its absolute path, such as
`[index.html](/Users/<you>/projects/drafts/<folder>/index.html)`, and say in one line what is
on it: how many screens, in which sections, which widths, and which variations.

## 5. Keep it current

From the moment the page exists, it is part of the work for the rest of the thread. After
each round of changes that alters what a user sees:

1. Re-shoot the after for every screen the change could reach, not only the one the user
   named. A shared component or a copy change usually reaches several.
2. Add screens and states the round introduced, in their place in the order.
3. Raise `round` on each screen whose after changed, and update its caption.
4. Re-run the build and fix anything it reports missing.
5. Tell the user which screens changed this round, and link the page again.

When the base branch moves, such as after a rebase onto `main`, re-shoot the befores too
and update the commit in the caption.

When the user gives feedback on one screen, through chat or Impromptu UI cards, the
answer is a re-shot screen on this page, not a description of the change.

## Related skills

- `iterate-design` owns choosing between design options for one screen. This page shows
  the whole flow once a direction is chosen, or puts options in context with `after` arrays.
- `draft-pr-description` takes the same files for the PR's before and after table. Use
  the PR's media folder so nothing is captured twice.
- `show-dont-tell` covers single before and after pairs in chat and filmstrips for changes
  over time.

## Mistakes to avoid

| Mistake | Instead |
| --- | --- |
| Ordering screens by file name or by where they sit in the code | Order by how far the user has set things up, least configured first |
| Capturing before by stashing changes in the working checkout | A separate worktree on `origin/<base>`, so the working tree is never disturbed |
| Re-shooting only the screen the user commented on | Re-shoot every screen the change reaches, and raise their `round` |
| Hand-editing `index.html` | Edit `flow.json` and re-run the build |
| Reusing a neighbouring screen's image for a missing side | `null` or `{ "none": "..." }` |
| Before and after taken at different widths, data, or scroll | Same viewport, fixtures, and position on both sides |
| Stretching screenshots to fill the page, or one toggled width at a time | Capped display sizes, with every width shown as its own row |
| Variations labelled differently from screen to screen | The same label for the same option everywhere, so one checkbox hides it across the flow |
