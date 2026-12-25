# <Feature> overview

[`index.html`](index.html) is one page that explains <the change, such as "the stack of pull requests that adds <the feature>, from <the bottom PR, linked with its title and number> to the top of the stack" or "<the PR, linked with its title and number>, which adds <the feature>">. It shows:

- screenshots of the main screens, taken from Storybook at <the top of the stack, the PR's or branch's head, or the last merge commit>
- a diagram of how <the feature>'s parts connect
- how <its main process> happens, step by step, and what happens when a step fails
- the call stacks for <two or three main paths>
- each <PR in the stack, bottom first, merged PR, or area of the code> with what it makes possible, what's true once it lands, its files, its main call path, and its tests
- the testing strategy for the whole change: coverage of the changed lines, and what each test asserts
- the diff of every file outside <the feature>'s own folders, and every file the change touches
- <the status of every criterion in the acceptance criteria <sheet or doc>, when there is one>

To read it, <open the [rendered copy](https://gistpreview.github.io/?<gist id>), which anyone with the link can open, or> check out this branch and open `index.html` in a browser. GitHub shows HTML files as source.

## What's in this folder

| Path | What it holds | Who writes it |
| --- | --- | --- |
| `overview.json` | The kind of change, its items in order with milestone groups, the branch the screens come from, the stories to screenshot, the intro, and items to leave out | By hand |
| `content/` | The architecture diagram, the step-by-step strip, the testing strategy, and the call stacks | By hand |
| `data/summaries/<item>.json` | One summary per item, with what it describes in `summarizedAt` | Claude, from the descriptions and code |
| `data/` (the rest) | Titles, line counts, review state, head commits, each item's files, and the diff outside <the feature>'s folders | `scripts/fetch-data.mjs` |
| `data/tests.json` | Suite results, coverage of the changed lines, and each test file's tests with what they assert, on the finished change | `scripts/measure-tests.mjs`, with the assertions by hand |
| `screenshots/` | One image per story in `overview.json` | `scripts/take-screenshots.mjs` |
| `index.html` | The page | `scripts/build.mjs` |

## Updating the page

Run these from the repo root with `gh` signed in.

1. Fetch the latest data and see what changed:

   ```bash
   node <folder>/scripts/fetch-data.mjs
   ```

   It lists each item whose summary no longer matches its code. <For a stack: it also lists each open PR that looks like part of the stack but isn't in `overview.json`, and each PR whose base no longer matches the PR below it.>

2. If the items changed, such as a stack that gained, lost, or reordered PRs, edit `overview.json`. <For a stack: list each group's items bottom first, and if the top of the stack moved, change `topBranch`.>

3. Rewrite the summaries the script listed. Ask Claude:

   ```text
   Update the <feature> overview in <folder>/. Read its README, then rewrite
   data/summaries/<item>.json for each item that fetch-data.mjs reported, from its
   description and diff. First check whether a PR's new commits are real work or only
   a rebase; for a rebase, only update summarizedAt. Keep the JSON shape of the
   existing summaries, update summarizedAt, and use only names you found in the code.
   Then check content/ against the code of the finished change, rebuild the page, and
   look at it in a browser.
   ```

4. If a screen changed, start Storybook on the finished change in a separate worktree, so your own checkout stays as it is, and take the screenshots again:

   ```bash
   git fetch origin <branch>
   git worktree add --detach /tmp/<feature>-head origin/<branch>
   (cd /tmp/<feature>-head && <install command> && <start Storybook command>)
   node <folder>/scripts/take-screenshots.mjs http://localhost:6006 /tmp/<feature>-head
   ```

5. If the code or the tests changed, measure them again in the same worktree, so the changed-line coverage and each layer's line counts match the code:

   ```bash
   node <folder>/scripts/measure-tests.mjs /tmp/<feature>-head
   ```

6. Build the page:

   ```bash
   node <folder>/scripts/build.mjs
   ```

7. <When there is a rendered copy: update it with `node <folder>/scripts/publish-gist.mjs`, which stops if the file is over the 900 KiB the gist API returns in full.>

8. Open `index.html` and check the screenshots, the diagrams, and the item list. Commit `data/`, `screenshots/`, `content/`, `overview.json`, and `index.html` together, then remove the worktree with `git worktree remove /tmp/<feature>-head`.
