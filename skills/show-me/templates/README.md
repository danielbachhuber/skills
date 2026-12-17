# <Feature> stack overview

[`index.html`](index.html) is one page that explains the stack of pull requests that adds <the feature>, from <the bottom PR, linked with its title and number> to the top of the stack. It shows:

- screenshots of the main screens, taken from Storybook at the top of the stack
- a diagram of how <the feature>'s parts connect
- how <its main process> happens, step by step, and what happens when a step fails
- the call stacks for <two or three main paths>
- each PR in the stack, bottom first, with what it makes possible, what's true once it lands, its files, its main call path, and its tests
- the testing strategy for the whole stack, and what no test reaches
- the diff of every file outside <the feature>'s own folders, and every file the stack changes
- <the status of every criterion in the acceptance criteria <sheet or doc>, when there is one>

To read it, <open the [rendered copy](https://gistpreview.github.io/?<gist id>), which anyone with the link can open, or> check out this branch and open `index.html` in a browser. GitHub shows HTML files as source.

## What's in this folder

| Path | What it holds | Who writes it |
| --- | --- | --- |
| `stack.json` | The stack's order and milestone groups, the top branch, the stories to screenshot, the intro, and PRs to leave out | By hand |
| `content/` | The architecture diagram, the step-by-step strip, the testing strategy, and the call stacks | By hand |
| `data/summaries/<pr>.json` | One summary per PR, with the head commit it describes in `summarizedAt` | Claude, from the PR description and code |
| `data/` (the rest) | PR titles, line counts, review state, head commits, each PR's files, and the diff outside <the feature>'s folders | `scripts/fetch-data.mjs` |
| `data/tests.json` | Test counts, failures, and coverage at the top of the stack | `scripts/measure-tests.mjs` |
| `screenshots/` | One image per story in `stack.json` | `scripts/take-screenshots.mjs` |
| `index.html` | The page | `scripts/build.mjs` |

## Updating the page

Run these from the repo root with `gh` signed in.

1. Fetch the latest PR data and see what changed:

   ```bash
   node <folder>/scripts/fetch-data.mjs
   ```

   It lists each PR with commits newer than its summary, each open PR that looks like part of the stack but isn't in `stack.json`, and each PR whose base no longer matches the PR below it.

2. If the stack gained, lost, or reordered PRs, edit `stack.json`. List each group's items bottom first. If the top of the stack moved, change `topBranch`.

3. Rewrite the summaries the script listed. Ask Claude:

   ```text
   Update the <feature> stack overview in <folder>/. Read its README, then rewrite
   data/summaries/<n>.json for each PR that fetch-data.mjs reported, from the PR's
   description and the diff against its base branch. First check whether a PR's new
   commits are real work or only a rebase; for a rebase, only update summarizedAt.
   Keep the JSON shape of the existing summaries, set summarizedAt to the PR's head
   commit, and use only names you found in the code. Then check content/ against the
   code at the top of the stack, rebuild the page, and look at it in a browser.
   ```

4. If a screen changed, start Storybook at the top of the stack in a separate worktree, so your own checkout stays as it is, and take the screenshots again:

   ```bash
   git fetch origin <top branch>
   git worktree add --detach /tmp/<feature>-top origin/<top branch>
   (cd /tmp/<feature>-top && <install command> && <start Storybook command>)
   node <folder>/scripts/take-screenshots.mjs http://localhost:6006 /tmp/<feature>-top
   ```

5. If the tests changed, measure them again in the same worktree:

   ```bash
   node <folder>/scripts/measure-tests.mjs /tmp/<feature>-top
   ```

6. Build the page:

   ```bash
   node <folder>/scripts/build.mjs
   ```

7. <When there is a rendered copy: update it with `node <folder>/scripts/publish-gist.mjs`, which stops if the file is over the 900 KiB the gist API returns in full.>

8. Open `index.html` and check the screenshots, the diagrams, and the PR list. Commit `data/`, `screenshots/`, `content/`, `stack.json`, and `index.html` together, then remove the worktree with `git worktree remove /tmp/<feature>-top`.
