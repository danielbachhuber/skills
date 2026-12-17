# Show me a stack of pull requests

Use this when the user asks to see a whole stack of pull requests, such as "help me
understand <Person>'s stack" or "give me the big picture of the PRs for this feature",
rather than one PR. A stack can run to twenty or more PRs and thousands of lines, and no
single PR description says how the pieces fit. The page answers that: what the finished
feature looks like, how its parts connect, what each PR adds, and how well it is tested.

The single-PR steps still apply where they fit: screenshots over words, diagrams of only
the slice being explained, claims tied to code, and findings in chat rather than on the
page. What changes is the page's shape, and that a stack page is often kept up to date in
the repo instead of read once.

## 1. Map the stack and report its shape first

List the stack from the bottom up: each PR's number, title, head branch, base branch,
lines changed, review state, and whether its description has testing steps. Follow the
base branches; do not trust a naming pattern alone.

Before building anything, tell the user what you found about the stack's shape, since it
is often why the stack is hard to follow:

- **A branch with no PR** sitting between two PRs, and how much it holds.
- **PRs whose base no longer matches** the PR below them.
- **PRs with no testing steps**, or "to come" in that section.
- **Which PRs are approved.**
- **Whether any PR has screenshots.** Often none do, and the screens must come from
  running Storybook or the app.

Then give the cost. A full overview of a large stack runs to millions of tokens, mostly
from summarizing every PR and running Storybook and the tests. Offer a cheaper version,
such as no per-PR testing details or no coverage run, beside the full one.

## 2. Summarize each PR with subagents

Split the PRs among three or so subagents. Brief each one with
[subagent-prompt.md](templates/subagent-prompt.md), with the example in
[summary.json](templates/summary.json) pasted where it says. Each reads its PRs'
descriptions and diffs against their own base branch, and returns one JSON object per PR
in a fixed shape:

| Field | What it holds |
| --- | --- |
| `oneLine` | What the PR makes possible, in 25 words at most |
| `who` | Who it is for, such as `member`, `moderator`, `admin`, or `none (internal)` |
| `acceptance` | Three to six end states that are true once the PR lands |
| `added`, `addedCount` | The most important files the PR adds, and how many it adds |
| `callChain` | The main new code path, as an indented tree |
| `screens` | The stories or routes the PR adds |
| `notes` | Anything surprising, or an empty string |
| `testing` | `strategy` (one sentence), `tests` (each with `kind`, `file`, `checks`), and `notCovered` |
| `summarizedAt` | The head commit the summary describes |

Tell the subagents to use only function and component names they found in the code, and
to mark any entry written from a test's name rather than its assertions. Check the
stack-wide call stacks against the code yourself. Spot-check the per-PR call chains, and
tell the user which ones you did not check.

## 3. Take screenshots at the top of the stack

The screens to show are the finished feature's, so take them at the top branch. In a
temporary worktree (`git worktree add --detach /tmp/show-me/wt-<stack> origin/<top
branch>`), install, start Storybook, and capture the stories for the main screens with
Playwright. Trim white margins (ImageMagick's `magick -trim`) so the screens fill their
frames.

- **Main screens** are the handful each kind of user, such as a member, a moderator, and an admin, sees first.
- **Other states,** such as loading, empty, failed, and replaced, go in a collapsed
  "Other states (n)" group under the main screens.
- **Emails and other output with no story** can be rendered from their templates with the
  sample data the repo already uses, and shown beside the screens.

## 4. Build the page

Sections, in this order, with a fixed sidebar table of contents that links each one:

1. **Main screens.** The screenshots from step 3, labeled by who sees them.
2. **Architecture.** One `flowchart LR` read left to right in layers: who calls, the
   procedures or routes they call, the server code that handles them, and where data is
   stored. Arrange it so few lines cross.
3. **How it works, step by step.** For the feature's main process, such as a background
   job's run, a numbered strip of steps. Each step has a sentence, a screenshot, and its
   call stack. When a step has no screen of its own, show the closest one, such as a logs
   page or an error message, and say so in the caption. Follow the steps with a table of
   what happens when each step fails. This replaces a state diagram plus a sequence
   diagram, which readers have to combine in their heads.
4. **Call stacks.** Two or three main paths, function by function. Say on the page that
   they follow these paths and do not cover every file, and point to the per-PR file
   lists, which do.
5. **The stack, item by item.** Every PR and branch with no PR, bottom of the stack first,
   grouped by milestone when the team uses milestones, with a button that flips the order.
   Each row shows the title and `oneLine`, with "Details ▾" on the right and a hover
   highlight so it reads as something to open. Opened, it shows the acceptance list, the
   files by area with frontend and backend marked, the call chain, and the testing block.
   Mark a row "summary out of date" when `summarizedAt` is not the PR's head.
6. **Testing strategy.** Test counts, failures, and line coverage per suite, measured at
   the top of the stack. Then a table with a row per kind of test (server, client,
   Storybook, end-to-end, by hand): where it lives, what it checks, and the CI job that
   runs it. Then a table of what no test reaches. Keep it short: tables, not paragraphs.
   When coverage looks low for a reason, such as test-only pages counted in it, say why.
7. **Where it touches the rest of the codebase.** The diff of every file outside the
   feature's own folders, collapsed per file and grouped by area, with tests and docs
   last. These are the changes a reviewer who owns the rest of the codebase cares about.
8. **All files.** Every file the stack changes against the base branch, as a folder tree.
   Each folder shows its file count and lines added and removed. Top-level folders start
   open. A folder holding only one subfolder collapses into one row
   (`extensions/feature/` rather than three levels). Each file says added or changed, its
   line counts, and links to the PRs that touch it.
9. **Acceptance criteria,** when the team tracks them: each criterion's status per
   milestone (passes in CI, checked by hand, not checked). See below for finding them.

Run the tests with coverage in the top-of-stack worktree, one suite at a time, before
writing section 6. If a suite needs a service you cannot confirm is local, ask first.

### Find the acceptance criteria

Look for a link to them in the spec PR at the bottom of the stack, the spec's docs, the
PR descriptions, and the milestones' descriptions. A Google Sheet or Doc is common, with a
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
comments, as in step 8 of [SKILL.md](SKILL.md): the PR, the file, the line at that PR's
head SHA, and the comment text. A failing test or story, such as one failing its
accessibility check, gets the cause and the values that show it. A claim in a PR's
description that its diff does not support, or a subagent's note that something does not
add up, goes here too, once you have confirmed it in the code. Post nothing.

Build, then check the page in desktop, narrow, and dark layouts as in step 7 of
[SKILL.md](SKILL.md). Show it inline from thread storage, as in step 8.

## 5. Keep it in the repo, when asked

When the user wants the page kept up to date, such as on a draft PR that is never merged,
put it in a folder of its own, such as `docs/stack-overviews/<feature>/`, built from data
rather than hand-edited HTML:

| Path | What it holds | Who writes it |
| --- | --- | --- |
| `stack.json` | The stack's order and milestone groups, the top branch, the stories to screenshot, the intro, and PRs to leave out | By hand |
| `content/` | The architecture diagram, the step-by-step strip, the testing strategy, and the call stacks | By hand |
| `data/summaries/<pr>.json` | One summary per PR in step 2's shape, with `summarizedAt` | Claude |
| `data/` (the rest) | PR titles, line counts, review state, head commits, each PR's files, the diff outside the feature's folders | `scripts/fetch-data.mjs` |
| `data/tests.json` | Test counts, failures, and coverage at the top of the stack | `scripts/measure-tests.mjs` |
| `screenshots/` | One image per story, plus rendered emails | `scripts/take-screenshots.mjs` |
| `index.html` | The page, with screenshots linked by relative path | `scripts/build.mjs` |

- **The fetch script reports what needs updating:** PRs with commits newer than their
  summary, open PRs whose branch looks like part of the stack but are not in
  `stack.json`, and bases that no longer match the PR below. When a PR has new commits,
  check whether they are real work or only a rebase before rewriting its summary.
- **Summaries are committed, not generated on each build.** A rewrite costs model calls
  and changes wording someone already checked. `summarizedAt` means only the PRs that
  changed get rewritten.
- **The screenshot script expects Storybook already running** in a worktree of the top
  branch, rather than checking out and installing it itself.
- **The README** lists the update steps in order, with the prompt to give Claude for
  rewriting the summaries the fetch script reported. Start from
  [README.md](templates/README.md) and fill in the repo's install and Storybook commands.
- **Check where the folder goes.** Avoid folders the repo checks against a manifest, such
  as a Storybook screenshot folder, and register the scripts with any unused-file checker
  the repo runs, or it will report them.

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
  it is over the limit, and replaces the file in the gist named in `stack.json`. The link
  in the PR keeps working.
- **Open the link after publishing** and check that every section, image, and diagram
  loads. GitHub caches gist content for a few minutes after an update.

## Common mistakes

| Mistake | Fix |
| --- | --- |
| Building before telling the user about a branch with no PR or missing testing steps | Report the stack's shape first. It is often the answer to why the stack is hard to follow. |
| Newest PR first | Bottom of the stack first, with a button to flip it. |
| A state diagram and a sequence diagram for one process | One numbered strip of steps, each with a screenshot and a call stack. |
| Call stacks presented as if they cover the whole stack | Say which paths they follow, and point to the per-PR file lists. |
| PR rows that do not look like they open | "Details ▾" on each row and a hover highlight. |
| A verbose testing section | Counts and coverage, then two tables: kinds of test, and what no test reaches. |
| Function names from a subagent's summary, unchecked | Check the stack-wide call stacks against the code; say which per-PR chains you spot-checked. |
| Regenerating every summary on each update | Store `summarizedAt` and rewrite only the PRs that changed. |
| A failing story or a wrong claim reported as a loose note | A draft inline review comment with the PR, file, line, and text. |
| Leaving out acceptance criteria because the sheet could not be read | Say so, and ask for access or an export. |
| A gist copy over 900 KiB, or Mermaid loaded as a module | Compress the embedded images to WebP, load Mermaid as a plain script, and open the link to check. |
