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

- **Main screens** are the handful each kind of user, such as a member, a moderator, and an admin, sees first.
- **Other states,** such as loading, empty, failed, and replaced, go in a collapsed
  "Other states (n)" group under the main screens.
- **Emails and other output with no story** can be rendered from their templates with the
  sample data the repo already uses, and shown beside the screens.

A change with no screens, such as server-only work, skips this step and section 1 of the
page.

## 4. Build the page

Sections, in this order, with a fixed sidebar table of contents that links each one:

1. **Main screens.** The screenshots from step 3, labeled by who sees them.
2. **Architecture.** One `flowchart LR` read left to right in layers: who calls, the
   procedures or routes they call, the server code that handles them, and where data is
   stored. Arrange it so few lines cross. Describe the system as it is after the change,
   so the diagram still makes sense to someone who never sees the PRs.
3. **How it works, step by step.** For the feature's main process, such as a background
   job's run, a numbered strip of steps. Each step has a sentence, a screenshot, and its
   call stack. When a step has no screen of its own, show the closest one, such as a logs
   page or an error message, and say so in the caption. Follow the steps with a table of
   what happens when each step fails. This replaces a state diagram plus a sequence
   diagram, which readers have to combine in their heads.
4. **Call stacks.** Two or three main paths, function by function. Say on the page that
   they follow these paths and do not cover every file, and point to the per-item file
   lists, which do.
5. **The change, item by item.** Every item from step 1, in the order step 1 lists them, grouped by
   milestone when the team uses milestones, with a button that flips the order. Each row
   shows the title and `oneLine`, with "Details ▾" on the right and a hover highlight so
   it reads as something to open. Opened, it shows the acceptance list, the files by area
   with frontend and backend marked, the call chain, and the testing block. Mark a row
   "summary out of date" when `summarizedAt` no longer matches the item.
6. **Testing strategy.** Test counts, failures, and line coverage per suite, measured on
   the finished change. Then a table with a row per kind of test (server, client,
   Storybook, end-to-end, by hand): where it lives, what it checks, and the CI job that
   runs it. Then a table of what no test reaches. Keep it short: tables, not paragraphs.
   When coverage looks low for a reason, such as test-only pages counted in it, say why.
7. **Where it touches the rest of the codebase.** The diff of every file outside the
   feature's own folders, collapsed per file and grouped by area, with tests and docs
   last. These are the changes a reviewer who owns the rest of the codebase cares about.
8. **All files.** Every file the change touches against its base, as a folder tree.
   Each folder shows its file count and lines added and removed. Top-level folders start
   open. A folder holding only one subfolder collapses into one row
   (`extensions/feature/` rather than three levels). Each file says added or changed, its
   line counts, and links to the items that touch it.
9. **Acceptance criteria,** when the team tracks them: each criterion's status per
   milestone (passes in CI, checked by hand, not checked). See below for finding them.

Run the tests with coverage on the finished change, one suite at a time, before writing
section 6: in the worktree from step 3, or, for uncommitted work, in the user's checkout
after asking, as in step 3. If a suite needs a service you cannot confirm is local, ask
first.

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

## 5. Keep it in the repo, when asked

When the user wants the page kept up to date, such as on a draft PR that is never merged,
put it in a folder of its own, such as `docs/overviews/<feature>/`, built from data
rather than hand-edited HTML:

| Path | What it holds | Who writes it |
| --- | --- | --- |
| `overview.json` | The kind of change, its items in order with milestone groups, the branch or commit the screens come from, the stories to screenshot, the intro, and items to leave out | By hand |
| `content/` | The architecture diagram, the step-by-step strip, the testing strategy, and the call stacks | By hand |
| `data/summaries/<item>.json` | One summary per item in step 2's shape, with `summarizedAt` | Claude |
| `data/` (the rest) | Titles, line counts, review state, head commits, each item's files, the diff outside the feature's folders | `scripts/fetch-data.mjs` |
| `data/tests.json` | Test counts, failures, and coverage on the finished change | `scripts/measure-tests.mjs` |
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
| A state diagram and a sequence diagram for one process | One numbered strip of steps, each with a screenshot and a call stack. |
| Call stacks presented as if they cover the whole change | Say which paths they follow, and point to the per-item file lists. |
| Rows that do not look like they open | "Details ▾" on each row and a hover highlight. |
| A verbose testing section | Counts and coverage, then two tables: kinds of test, and what no test reaches. |
| Function names from a subagent's summary, unchecked | Check the change-wide call stacks against the code; say which per-item chains you spot-checked. |
| Running Storybook or the tests in the user's checkout without asking | Use a worktree, or ask first when the work is uncommitted. |
| Diffing a branch against the tip of `origin/main` | Diff against the merge base, or the branch shows main's later commits as removals. |
| Leaving untracked files out of uncommitted work | Read them with `git ls-files --others --exclude-standard` and include them in the hash. |
| Regenerating every summary on each update | Store `summarizedAt` and rewrite only the items that changed. |
| A failing story or a wrong claim reported as a loose note | A draft inline review comment with the PR, file, line, and text. |
| Leaving out acceptance criteria because the sheet could not be read | Say so, and ask for access or an export. |
| A gist copy over 900 KiB, or Mermaid loaded as a module | Compress the embedded images to WebP, load Mermaid as a plain script, and open the link to check. |
