---
name: create-change-overview
description: Use when the user wants to understand a whole body of work at once, such as one large pull request, a stack of pull requests, a branch with no PR, uncommitted work on a branch, or a feature already merged to main, with requests like "help me understand <Person>'s stack", "give me the big picture of this PR", "create an overview of this branch", or "/create-change-overview". Builds one page with the main screens, the architecture, the main process step by step, call stacks, each item in the change, the testing strategy, and every file, and can keep that page in the repo and up to date. For a page that helps review one PR's diff claim by claim, use show-me.
argument-hint: <PR number or URL, stack, branch, commit range, or nothing for the current branch>
---

# Create a change overview

Build one page that explains a body of work as a whole: what the finished feature looks
like, how its parts connect, what each piece adds, and how well it is tested. The change
can be any of these:

| Change | Its diff | Its items |
| --- | --- | --- |
| A stack of PRs | Each PR against its own base, and the whole stack against the bottom PR's base | One per PR, plus one per branch in the stack with no PR |
| One PR | The PR against its base | Its areas of the code |
| A branch with no PR | The branch against where it left `origin/<default branch>` (`git merge-base origin/<default branch> HEAD`), or the branch it started from | Its areas of the code |
| Uncommitted work | The branch's commits plus the working tree, including untracked files, against where the branch left its base | Its areas of the code |
| Merged work | The merged PRs' own diffs (`gh pr diff <n>`) combined, not the whole commit range, since other work merges in between | One per merged PR |

No single PR description says how the pieces of a large change fit together, and the
page answers that. It is not a review. Anything that looks wrong goes to the user in chat
as a draft inline review comment (step 4).

The rules from [show-me](../show-me/SKILL.md) still apply where they fit: screenshots
over words, diagrams of only the part being explained, and claims tied to the code that
shows them. What differs is the page's shape, and that this page is often kept up to date
in the repo instead of read once.

## 1. Map the change and report its shape first

Work out which kind of change it is from what the user gave. A PR whose base is another
open PR's head, or whose head is another PR's base, is part of a stack, so map the whole
stack and ask whether the user wants all of it or the one PR. With no argument, use the
current branch, including uncommitted changes when `git status` shows any.

List the items in order:

- **For a stack,** each PR's number, title, head branch, base branch, lines changed,
  review state, and whether its description has testing steps. Follow the base branches;
  do not trust a naming pattern alone.
- **For one PR, a branch, or uncommitted work,** areas of the code, such as the schema,
  the server procedures, and the screens. Each area is a set of folders. List them in the
  order data flows through them, from storage up to the screens. Every changed file falls
  in exactly one area; put the rest, such as `package.json` or config at the repo root, in
  a last "Everything else" area. Use the commits as the items only when the user asks for
  them.
- **For merged work,** each merged PR, with its number, title, and merge commit. Find
  them with `gh pr list --state merged --search "milestone:<name>"`, or take the user's
  list.

Before building anything, tell the user what you found about the change's shape, since it
is often why the change is hard to follow:

- **A branch with no PR** between two PRs in a stack, and how much it holds.
- **PRs whose base no longer matches** the PR below them.
- **PRs with no testing steps**, or "to come" in that section.
- **Which PRs are approved.**
- **Whether any PR has screenshots.** Often none do, and the screens must come from
  running Storybook or the app.
- **For a branch or uncommitted work,** how many commits and files it has, how many files
  are untracked, and the areas you split it into.

Then size the page and give the cost. A full overview of a twenty-PR stack runs to
millions of tokens, mostly from summarizing every item and running Storybook and the
tests. For a change under a few hundred lines, write the item summaries yourself rather
than with subagents, and leave out sections that would repeat each other, such as call
stacks when there is only one path. Offer a cheaper version beside the full one, such as
no per-item testing details or no coverage run.

## 2. Summarize each item

Unless step 1 sized the change small enough to summarize yourself, split the items among
three or so subagents. Brief each one with
[subagent-prompt.md](templates/subagent-prompt.md), with the example in
[summary.json](templates/summary.json) pasted where it says. Each reads its items'
descriptions and diffs and returns one JSON object per item in a fixed shape:

| Field | What it holds |
| --- | --- |
| `oneLine` | What the item makes possible, in 25 words at most |
| `who` | Who it is for, such as `member`, `moderator`, `admin`, or `none (internal)` |
| `acceptance` | Three to six end states that are true once the item lands |
| `added`, `addedCount` | The most important files the item adds, and how many it adds |
| `pieces` | The components, functions, and files the item adds or changes, each with `status` (`new` or `changed`), `name`, and `what` (one line on what it does) |
| `callChain` | The main new code path, as an indented tree |
| `screens` | The stories or routes the item adds |
| `notes` | Anything surprising, or an empty string |
| `testing` | `strategy` (one sentence), `tests` (each with `kind`, `file`, `checks`), and `notCovered` |
| `summarizedAt` | What the summary describes: the PR's head commit, a commit's SHA, or for an area, the hash of the area's diff as given below |

Each kind of item has its own diff. A PR is diffed against its own base branch, not the
default branch. A commit is diffed against its parent. An area is the change's whole diff
limited to the area's folders. `<base>` is always the merge-base commit, never a branch
tip, so commits that land on the base later do not show up as removals.

- **For a PR or a branch,** compare two commits, so the diff does not depend on any
  checkout: `git diff <base> <head> -- <folders>`. Hash that output for `summarizedAt`.
- **For uncommitted work,** run `git diff <base> -- <folders>` in the user's checkout, and
  also read each new file from `git ls-files --others --exclude-standard -- <folders>`,
  since `git diff` leaves untracked files out. Do not use `git add -N`, which changes the
  user's index. Hash both:
  `{ git diff <base> -- <folders>; git ls-files -z --others --exclude-standard -- <folders> | xargs -0 cat; } | git hash-object --stdin`

When a subagent needs to read files at the head, create the worktree from step 3 before
step 2 rather than reading from the user's checkout.

Tell the subagents to use only function and component names they found in the code, and
to mark any entry written from a test's name rather than its assertions. Check the
change-wide call stacks against the code yourself. Spot-check the per-item call chains,
and tell the user which ones you did not check.

## 3. Take screenshots of the finished change

The screens to show are the finished feature's. For a stack, take them at the top
branch, in a temporary worktree (`git worktree add --detach /tmp/change-overview/wt-<name>
origin/<top branch>`). For one PR or a branch, use a worktree at its head. For merged
work, use one at the last merge commit. For uncommitted work, there is nothing to check
out, so ask the user before running Storybook in their own checkout, and stop it when you
are done.

Install, start Storybook, and capture the stories for the main screens with Playwright.
Trim white margins (ImageMagick's `magick -trim`) so the screens fill their frames.

- **Before and After** are the one screen the change alters most, at phone width
  (390px), taken at the base and at the finished change. Take the Before in a worktree
  at the merge base (`git worktree add --detach /tmp/change-overview/wt-<name>-before
  <base>`), from the same story or route as the After. When the story is new in the
  change, use the closest story or route that exists at the base. A change that only
  adds screens has no Before; show its After alone.
- **Main screens** are the handful each kind of user, such as a member, a moderator, and an admin, sees first.
  Take each at 390px and 1280px.
- **Other states,** such as loading, empty, failed, and replaced, go in a collapsed
  "Other states (n)" group under the main screens.
- **Emails and other output with no story** can be rendered from their templates with the
  sample data the repo already uses, and shown beside the screens.

A change with no screens, such as server-only work, skips this step and section 1 of the
page.

## 4. Build the page

The page opens with its source, then the sections in order, with a fixed sidebar table
of contents that links each section. Every section has a number, in the sidebar and in
its heading, and the numbers follow the order on the page. Leaving out a section, such as
Analytics for a change that sends no events, or adding one renumbers the sections after
it, so the page never skips a number or shows a section without one.

**The source, quoted at the top.** Under the title, quote what started the work, as it
was written: the issue's text, the error report's message, the request from a person, or
the user's question that started the thread. Name where each quote comes from, such as
the issue's number or the error tracker and fault, with a link, and who wrote it. Then
one line on what the investigation or the work found, such as the cause behind an error.
Then the change's kind, base, and size, and a short paragraph on what it does. A reader
who never saw the issue should know from the top why the change exists.

1. **Main screens.** Open with the Before and After from step 3, side by side at 390px,
   with a line under each on what it shows. A side-by-side pair at 1280px is too small to
   read. Then the main screen at 1280px on its own, full width, then the other main
   screens, labeled by who sees them.
2. **Architecture.** One `sequenceDiagram` with `autonumber` that follows one run of the
   main process, such as one payment from the tap on Pay to what the screen shows. Say on
   the page which run it follows.
   - Group the participants in `box`es by where they run, such as App, Server, and the
     outside service.
   - Give each participant a plain name with its code name under it:
     `participant Pay as Pay button<br/>(PayButton)`.
   - Put a `Note over` at the step that carries the change's key decision, such as "May
     have been charged, so it stays pending".
   - Follow one outcome only. The other outcomes go in section 3's table of what happens
     when a step goes another way; say so above the diagram.

   A `flowchart` of layers is hard to follow: its lines cross, and it shows two flows in
   one picture. Describe the system as it is after the change, so the diagram still makes
   sense to someone who never sees the PRs.
3. **How it works, step by step.** For the feature's main process, such as a background
   job's run, a numbered strip of steps. Each step has a sentence, a screenshot, and its
   call stack. When a step has no screen of its own, show the closest one, such as a logs
   page or an error message, and say so in the caption. Follow the steps with a table of
   what happens when each step goes another way, such as a failure or a different answer
   from a service: what happens, where in the code, and what the user sees.
4. **Call stacks.** Two or three main paths, function by function. Say on the page that
   they follow these paths and do not cover every file, and point to the per-item file
   lists, which do.
5. **The change, item by item.** Every item from step 1. For areas of the code, show them
   as a layer stack: one block per area, screens on top and storage at the bottom, with a
   button that flips the order. For a stack of PRs or merged work, list the items in the
   order step 1 lists them, grouped by milestone when the team uses milestones, in the
   same blocks.
   - **Color each block's left edge** by where the code runs: app, server, or docs and
     stories. Give each block an icon, its title, and its folders.
   - **Show its size as a bar** of lines added outside tests, lines added in tests, and
     lines removed, in three colors, with the counts beside it, such as "6 files · +150
     −4 (145 in tests)". Count a line as in tests when its file is a test, a test fixture,
     or test setup. Explain the colors and tags once above the stack.
   - **Under the heading, list the item's `pieces`,** each tagged NEW or CHANGED, with its
     name and what it does, such as "NEW `ErrorBadge` icon and label in the error badge
     style; sends app:error_show".
   - **The block opens** to the acceptance list, the files with added or changed and their
     line counts, the call chain, and the testing block. Put "Details ▾" on the right and
     a hover highlight so it reads as something to open.
   - Mark a block "summary out of date" when `summarizedAt` no longer matches the item.
6. **Testing strategy.** What the tests check and how much of the change they reach,
   measured on the finished change.
   - **One line of suite results,** not a table, such as "The app passes 412 tests. The
     server passes." When a suite's failures have nothing to do with the change, say so
     plainly, such as tests that time out on a shared database and pass when run alone.
     Say what the check mark below means in the same line.
   - **Coverage of the changed lines.** A table with a row per changed code file, leaving
     out tests and stories: the statements and branches covered among only the lines the
     change adds or edits, as "14/15 · 93%", with a total row. A "Not reached" column
     names each line no test reaches and what it is, such as "Line 22: a refund with no
     order yet". Compute it with
     [changed-coverage.py](templates/changed-coverage.py), which intersects each suite's
     `coverage-final.json` with `git diff -U0` against the merge base, plus every line of
     untracked files. Leave out whole-file coverage, which counts code the change never
     touched.
   - **The tests, and what they assert.** One block per test file, grouped by kind: Unit,
     Component, Integration, Scenario, Visual. Each block is a table of the test's name
     and what it asserts, written as input → result, such as "payment service 500 →
     **502**, log `pending`; the next charge → **409**". Include unchanged tests that
     reach the change, and mark them "(unchanged)". A check mark (✔) marks a test you
     confirmed by undoing the code it covers and watching it fail. Above a scenarios
     file's table, say how many of its scenarios fail for each undo, such as "Undoing the
     server keeping the payment pending fails 3 of the 4".
7. **Analytics,** when the change sends analytics events. A table with a row per event,
   or per kind of one event: its name and the properties that tell its sends apart, what
   sends it, when it is sent, and what a count of it means, such as "visits where at least
   one payment was not confirmed". Under it, the other properties every send carries, and say
   whether the change defines new events or only sends existing ones. Leave the section
   out when the change sends none.
8. **Where it touches the rest of the codebase.** The diff of every file outside the
   feature's own folders, collapsed per file and grouped by area, with tests and docs
   last. These are the changes a reviewer who owns the rest of the codebase cares about.
9. **All files.** Every file the change touches against its base, as a folder tree.
   Each folder shows its file count and lines added and removed. Top-level folders start
   open. A folder holding only one subfolder collapses into one row
   (`extensions/feature/` rather than three levels). Each file says added or changed, its
   line counts, and links to the items that touch it.
10. **Acceptance criteria,** when the team tracks them: each criterion's status per
    milestone (passes in CI, checked by hand, not checked). See below for finding them.

Run the tests with coverage on the finished change, one suite at a time, before writing
section 6: in the worktree from step 3, or, for uncommitted work, in the user's checkout
after asking, as in step 3. Have each suite write istanbul's `coverage-final.json` (the
`json` reporter) to a folder of its own, such as `coverage/<suite>/`, for
`changed-coverage.py` to read. If a suite needs a service you cannot confirm is local, ask
first.

When the code changes after the page is built, such as a fix made while the user reads
it, bring the page's numbers up to date before rebuilding: rerun coverage and the
changed-line table, recount each layer's lines in section 5, and add any new pieces to
section 5's layers.

### Find the acceptance criteria

Look for a link to them in a spec PR at the bottom of a stack, the spec's docs, the PR
descriptions, and the milestones' descriptions. A Google Sheet or Doc is common, with a
tab or heading per milestone. Read it with the `gws-cli` skill. If `gws` cannot reach it,
say so and ask the user for access or an export rather than leaving the section out
without a word. Keep a copy of each tab with the page's data, so the page still builds
without access.

For each criterion, find its status: a test that passes in CI and checks it (cite the
test), a check done by hand (cite where, such as a PR's testing steps), or not checked.
Mark a status you matched from a test's name rather than its assertions as inferred.
Criteria the sheet marks replaced or dropped are counted on their own, not as not checked.

### Findings go to chat

Anything that looks wrong goes to the user in chat after the page, as draft inline review
comments, as in step 8 of [show-me](../show-me/SKILL.md): the PR, the file, the line at
that PR's head SHA, and the comment text. For work with no PR, give the file and line
instead. A failing test or story, such as one failing its accessibility check, gets the
cause and the values that show it. A claim in a PR's description that its diff does not
support, or a subagent's note that something does not add up, goes here too, once you
have confirmed it in the code. Post nothing.

Build, then check the page in desktop, narrow, and dark layouts as in step 7 of
[show-me](../show-me/SKILL.md). Copy it to `$BB_THREAD_STORAGE/change-overview/<name>.html`
and show it inline from thread storage, as in step 8.

When `bb impromptu-ui` is available, pin the full-size page right after you first show it,
so the user can open it from any turn while you keep changing it:

```bash
bb impromptu-ui pin <absolute path to the built overview.html> --title "Overview: <name>"
```

Pin it once per thread: `bb impromptu-ui pins` shows what is already pinned. After a
rebuild, copy the page to thread storage again, but do not pin it again.

### Review visual changes to the page with alternatives

When the user's feedback on the page asks for a change to how a section looks or reads,
such as "this diagram is hard to follow" or "this list is hard to parse", run a visual
review round for it before you rebuild the page. Do this for every round of visual
changes, not only the first.

1. **Render the current version and 3 to 4 alternatives** of the section, as screenshots.
   Build each alternative as a small page with the page's own styles and real data from
   the change, such as a Mermaid diagram drawn three ways or the item list as a layer
   stack, and screenshot it with Playwright in
   `/tmp/change-overview/<name>/alts/`. The alternatives differ in form, such as a
   sequence diagram against a flowchart, not in color or spacing.
2. **Show them as a review card** with the current version first, one item per version,
   each with its screenshot and a line on what it changes. Use the `impromptu-ui` skill
   for the card, and the [iterate-design](../iterate-design/SKILL.md) skill for how to
   render and compare the options. Without Impromptu UI, show the screenshots side by
   side in chat.
3. **Build the one the user picks** into the page, rebuild, check it in the three layouts,
   and republish the card under the same key with the pick marked.

A change to wording or data, such as a wrong count or a missing file, needs no round. Fix
it and rebuild.

## 5. Keep it in the repo, when asked

When the user wants the page kept up to date, such as on a draft PR that is never merged,
put it in a folder of its own, such as `docs/overviews/<feature>/`, built from data
rather than hand-edited HTML:

| Path | What it holds | Who writes it |
| --- | --- | --- |
| `overview.json` | The kind of change, its items in order with milestone groups, the branch or commit the screens come from and the base for the Before, the stories to screenshot, the quoted source and intro, and items to leave out | By hand |
| `content/` | The architecture diagram, the step-by-step strip, the testing strategy, the analytics table, and the call stacks | By hand |
| `data/summaries/<item>.json` | One summary per item in step 2's shape, with `summarizedAt` | Claude |
| `data/` (the rest) | Titles, line counts split into tests and the rest, review state, head commits, each item's files, the diff outside the feature's folders | `scripts/fetch-data.mjs` |
| `data/tests.json` | Suite results, coverage of the changed lines, and each test file's tests with what they assert, on the finished change | `scripts/measure-tests.mjs`, with the assertions by hand |
| `screenshots/` | One image per story, plus rendered emails | `scripts/take-screenshots.mjs` |
| `index.html` | The page, with screenshots linked by relative path | `scripts/build.mjs` |

- **The fetch script reports what needs updating:** items whose `summarizedAt` no longer
  matches, and for a stack, open PRs whose branch looks like part of the stack but are not
  in `overview.json`, and bases that no longer match the PR below. When a PR has new
  commits, check whether they are real work or only a rebase before rewriting its summary.
- **Summaries are committed, not generated on each build.** A rewrite costs model calls
  and changes wording someone already checked. `summarizedAt` means only the items that
  changed get rewritten.
- **The screenshot script expects Storybook already running** in a worktree of the
  finished change, rather than checking out and installing it itself.
- **The README** lists the update steps in order, with the prompt to give Claude for
  rewriting the summaries the fetch script reported. Start from
  [README.md](templates/README.md) and fill in the repo's install and Storybook commands.
- **Check where the folder goes.** Avoid folders the repo checks against a manifest, such
  as a Storybook screenshot folder, and register the scripts with any unused-file checker
  the repo runs, or it will report them.

When the page lives in the repo, pin the repo's built `index.html` instead of the copy in
`/tmp`, as step 4 describes.

Stage the files and draft the PR description, then stop for the user's go-ahead before
committing.

## 6. Share a rendered copy, when asked

GitHub shows an HTML file as source, and in a private repo services such as
htmlpreview.github.io cannot read it. A secret gist viewed through
`gistpreview.github.io/?<gist id>` works. Ask first, and say that anyone with a secret
gist's link can open it, which matters when the page holds a private repo's diffs.

- **Keep the file under 900 KiB.** gistpreview reads the gist through the API, which
  returns only the first 900 KiB of a file. Embed each screenshot once, as compressed WebP.
- **Load Mermaid as a plain script,** not `<script type="module">`. gistpreview writes the
  page in a way that breaks module scripts, so the diagrams do not draw.
- **Update the same gist** with a `publish-gist.mjs` that builds the single file, stops if
  it is over the limit, and replaces the file in the gist named in `overview.json`. The
  link in the PR keeps working.
- **Open the link after publishing** and check that every section, image, and diagram
  loads. GitHub caches gist content for a few minutes after an update.

## Common mistakes

| Mistake | Fix |
| --- | --- |
| Building before telling the user about a branch with no PR or missing testing steps | Report the change's shape first. It is often the answer to why the change is hard to follow. |
| Subagents and every section for a small change | Size the page in step 1. Write small summaries yourself and leave out sections that repeat each other. |
| Newest PR first in a stack | Bottom of the stack first, with a button to flip it. |
| A state diagram and a sequence diagram for one process in section 3 | One numbered strip of steps, each with a screenshot and a call stack. Section 2's one sequence diagram follows a single run; other outcomes go in section 3's table. |
| A `flowchart` of layers for the architecture | One `autonumber` sequence diagram of one run, participants boxed by where they run, with a Note at the key decision. |
| Opening the page with a summary of the change | Quote the issue, error, or question that started the work, then one line on what was found. |
| A Before and After side by side at 1280px | Put the pair at 390px, then the wide screenshot on its own. |
| Section 5 as rows of text | A layer stack: one colored block per area with its folders, a size bar split by test lines, and its NEW and CHANGED pieces. |
| Leaving out the analytics a change sends | An Analytics section with each event, when it is sent, and what a count of it means. |
| Changing how a section looks without showing options | A review card with the current version first and 3 to 4 alternatives as screenshots. |
| Call stacks presented as if they cover the whole change | Say which paths they follow, and point to the per-item file lists. |
| Blocks that do not look like they open | "Details ▾" on each block and a hover highlight. |
| A testing section of suite counts or whole-file coverage | One line of suite results, coverage of only the changed lines with what each missed line is, and each test file's tests with what they assert. |
| A section with no number, or a skipped number | Number every section in the sidebar and its heading, and renumber when one is left out or added. |
| Page numbers left from before the code changed | Rerun coverage, recount section 5's lines, and add new pieces to its layers. |
| Function names from a subagent's summary, unchecked | Check the change-wide call stacks against the code; say which per-item chains you spot-checked. |
| Running Storybook or the tests in the user's checkout without asking | Use a worktree, or ask first when the work is uncommitted. |
| Diffing a branch against the tip of `origin/main` | Diff against the merge base, or the branch shows main's later commits as removals. |
| Leaving untracked files out of uncommitted work | Read them with `git ls-files --others --exclude-standard` and include them in the hash. |
| Regenerating every summary on each update | Store `summarizedAt` and rewrite only the items that changed. |
| A failing story or a wrong claim reported as a loose note | A draft inline review comment with the PR, file, line, and text. |
| Leaving out acceptance criteria because the sheet could not be read | Say so, and ask for access or an export. |
| A gist copy over 900 KiB, or Mermaid loaded as a module | Compress the embedded images to WebP, load Mermaid as a plain script, and open the link to check. |
