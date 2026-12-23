---
name: triage-dependency-updates
description: Use when the user wants to know which dependency updates a project has available, such as "what's outdated here", "triage dependency updates", "which packages should we upgrade", or "check for new versions", and wants each update worth doing offered as its own subthread to carry out. In a repo with Dependabot or Renovate set up, it shows what the bot's open pull requests cover and offers subthreads only for what they don't. For reviewing Dependabot pull requests that are already open, use review-dependabot-prs.
argument-hint: "[project path]"
---

# Triage dependency updates

## Overview

List the dependency updates a project has available, sort them into units of work that each make sense as one pull request, and show one card per unit above the composer. Each card says what the update is, how risky it looks, and why, and has a button that starts a subthread to do the update in its own worktree.

When the repo has Dependabot or Renovate set up, the team already handles the bot's pull requests, usually with review-dependabot-prs. Then the skill splits the updates in two. An update an open pull request already moves to is covered: it gets a card for that pull request, with a button to review it, and no research here. Only the updates nothing covers get update cards, release-note reading, and risk verdicts. Research is where a run spends its tokens, and a repo with dozens of bot pull requests open would otherwise research every one of them.

This skill only reads. It doesn't change a manifest or lockfile, and it doesn't start any subthread until the user presses a card's button.

## 1. Find the project's package managers

When running in bb (`$BB_THREAD_ID` is set), name the thread after the repo and today's date, so each run can be told apart in the sidebar from earlier ones: `bb thread update --self --title "Deps: <repo>, <YYYY-MM-DD>"`.

Work in the project the user named, or the current checkout. Fetch first so the comparison is against the default branch on the remote, not a stale local branch:

```bash
git fetch origin
DEFAULT=$(gh repo view --json defaultBranchRef --jq .defaultBranchRef.name)
git ls-tree -r --name-only "origin/$DEFAULT" | grep -E '(^|/)(package\.json|composer\.json|Gemfile|pyproject\.toml|requirements[^/]*\.txt|go\.mod|Cargo\.toml)$|^\.github/workflows/'
```

A monorepo can have several manifests for one ecosystem. Check each workspace, not only the root.

List from a fresh install of `origin/$DEFAULT`, not the local checkout. Outdated commands read what's installed, such as `node_modules`, so a stale install gives wrong current versions even when git matches the remote, and a workspace with nothing installed shows no current version at all. Make a scratch worktree and install there without running scripts:

```bash
git worktree add --detach /tmp/deps-<repo>/worktree "origin/$DEFAULT"
cd /tmp/deps-<repo>/worktree
pnpm install --frozen-lockfile --ignore-scripts   # or npm ci --ignore-scripts, composer install --no-scripts, bundle install
```

Remove the worktree when the cards are published (`git worktree remove /tmp/deps-<repo>/worktree`). Keep the rest of `/tmp/deps-<repo>/`, since it holds the view file that step 7 republishes.

Read the project's AGENTS.md or CLAUDE.md now too. It may say how dependencies are updated, such as "by hand, not by a bot", and which checks a change has to pass. Step 7 copies those checks into each task.

Then look for a dependency bot's config on the default branch:

```bash
git show "origin/$DEFAULT:.github/dependabot.yml" 2>/dev/null || git show "origin/$DEFAULT:.github/dependabot.yaml" 2>/dev/null
for f in renovate.json renovate.json5 .renovaterc .renovaterc.json .github/renovate.json .github/renovate.json5; do
  git show "origin/$DEFAULT:$f" 2>/dev/null && echo "== $f"
done
```

When one exists, save it to `/tmp/deps-<repo>/` and record, for each entry:

- the ecosystem (`package-ecosystem`, such as `npm`, `composer`, `github-actions`) and the `directory` or `directories` it watches
- its `groups`, with each group's `patterns`, `exclude-patterns`, `dependency-type`, and `update-types`
- its `ignore` rules, with the `dependency-name`, `versions`, and `update-types` each one skips
- `open-pull-requests-limit`, since a full queue is why the bot hasn't opened a pull request for some updates

Renovate's `packageRules`, `ignoreDeps`, `enabledManagers`, and `ignorePaths` answer the same questions. This is the **bot-managed case** for the rest of the skill: the repo has a config, and the project's instructions don't say dependencies are updated by hand instead.

## 2. List what's outdated

Run the listing command for each ecosystem found. Prefer JSON output, and save it to `/tmp/deps-<repo>/` for the later steps.

| Manifest | Lockfile tells you | Outdated list |
| --- | --- | --- |
| `package.json` | `package-lock.json` npm, `pnpm-lock.yaml` pnpm, `yarn.lock` yarn, `bun.lock` bun | `npm outdated --json`, `pnpm outdated --format json -r`, `yarn outdated --json` (v1) or `yarn upgrade-interactive` (berry, read-only until you confirm), `bun outdated` |
| `composer.json` | `composer.lock` | `composer outdated --direct --format=json` |
| `Gemfile` | `Gemfile.lock` | `bundle outdated --only-explicit --parseable` |
| `pyproject.toml`, `requirements*.txt` | `uv.lock`, `poetry.lock` | `uv pip list --outdated --format json`, `poetry show --outdated --top-level`, `pip list --outdated --format json` |
| `go.mod` | `go.sum` | `go list -m -u -json all`, keeping modules with an `Update` that are direct (`Indirect` false) |
| `Cargo.toml` | `Cargo.lock` | `cargo outdated --root-deps-only --format json` if installed. Otherwise `cargo update --dry-run --verbose` lists updates within range, and `cargo search <crate> --limit 1` the newest version of each direct crate. |
| `.github/workflows/*.yml` | | each `uses: owner/action@<ref>` against `gh release list --repo owner/action --exclude-pre-releases --limit 1`. A ref pinned to a commit SHA usually carries its version in a `# vX.Y.Z` comment; compare that. |

Keep direct dependencies only. A transitive dependency moves when its parent does, and the parent's card covers it. The exception is a transitive dependency with a security advisory, which gets its own card.

For each direct dependency, record the current version, the newest version the manifest's range already allows, and the newest stable release. They answer different questions: an update within range only changes the lockfile, and one past it means changing the range in the manifest.

Work these out yourself rather than trusting the tool's column names:

- **"Wanted" isn't the same everywhere.** In npm it's the newest version the range allows. In pnpm it's the version in the lockfile, so it usually equals current. Work out "within range" from the manifest's specifier, such as `^1.7.28` allowing 1.7.30.
- **"Latest" can be a prerelease.** Registries let a project tag a release candidate as latest, and `cargo search` returns alphas. Drop any version with a prerelease suffix (`-rc`, `-alpha`, `-beta`, `-canary`) and use the newest stable one. When only a prerelease is ahead, say so in the summary rather than making a card.

Then check for security advisories, since they change the order of the cards:

```bash
npm audit --json          # or pnpm audit --json, yarn npm audit --json
composer audit --format=json
bundle exec bundler-audit check   # if installed
pip-audit -f json                 # if installed
govulncheck ./...                 # if installed
cargo audit --json                # if installed
```

`pnpm audit` and the others name the vulnerable package, which is usually transitive. Follow each finding's dependency path (`findings[].paths` in pnpm and npm) up to the direct dependency that pulls it in, and make the card about updating that. One direct update often clears several advisories. When the direct dependency is already on its newest release and still pulls in the vulnerable version, the fix is an override (`pnpm.overrides`, npm `overrides`, yarn `resolutions`). Give that its own card with `Plan first` or `Wait`, and say which.

If a listing command isn't installed, say so in the summary and move on. Don't install global tools without asking.

## 3. Sort updates into covered and not covered

List the open pull requests and threads that already move dependencies:

```bash
gh pr list --state open --search "author:app/dependabot" --json number,title,url,headRefName,mergeable,statusCheckRollup --limit 100
gh pr list --state open --search "author:app/renovate" --json number,title,url,headRefName,mergeable,statusCheckRollup --limit 100
gh pr list --state open --search "<package> in:title" --json number,title,url,author
bb thread list --json 2>/dev/null | jq -r '.[] | select((.title // "") | test("dep|update|upgrade|bump|<pr numbers>"; "i")) | "\(.id) \(.title)"'
```

Read each bot pull request's body for the packages and versions it moves, since its title often names a group ("bump the eslint group with 4 updates"). Search bb threads once with general words and the pull request numbers, since a thread about a grouped PR won't name each package. A thread that reviews a bot pull request is titled `Dep #<number>`. Record which thread, if any, is working on each pull request and each update.

### Covered

An update is covered when an open pull request moves it to the newest stable version:

- **In the bot-managed case,** an open Dependabot or Renovate pull request at that version covers it. The team handles those through review-dependabot-prs, so the update gets no card of its own and no research in step 5.
- **In any repo,** a person's open pull request covers it the same way.

Each covering pull request gets its own card in step 6. For each one, note what that card needs: the packages and versions it moves, whether a newer stable release is out than the one it moves to, whether its checks fail (`statusCheckRollup`), whether it conflicts with the default branch (`mergeable` is `CONFLICTING`), and whether it includes a major worth a careful read.

A bot pull request a person's pull request also covers is superseded. So is one for a version the project already has. Its card says so and offers to close it.

### Not covered

Every other update gets an update card, as steps 4 to 7 describe. Record why nothing covers it, since the card names the reason:

- **No open pull request for it.** The bot watches it but hasn't opened one, such as when `open-pull-requests-limit` is reached or the next scheduled run hasn't happened.
- **Ignored by the bot's config.** An `ignore` rule skips this version or update type, such as `update-types: ["version-update:semver-major"]` for a team that does majors by hand.
- **An ecosystem or directory the config doesn't watch,** such as a workspace in `packages/api` when the config lists only `/`, or GitHub Actions with no `github-actions` entry.
- **Outside its groups.** Groups that take only minor and patch updates leave a major out, and the bot opens no pull request for it when individual pull requests are limited or off.
- **Newer than the open pull request moves to.** The bot pull request is behind the newest stable release, such as one that stopped rebasing. This card does the update by hand to the newer version, and it's the one case where step 7 closes a bot pull request in the bot-managed case. The covered card for that pull request still appears, saying it's behind.
- **Held back on purpose.** A pinned version with a comment, a `resolutions` or `overrides` entry, an `ignore` rule with a comment giving a reason, or a recent commit that reverted the same update (`git log origin/$DEFAULT --oneline -S '"<package>"' -- <manifest>`). This card gets `Wait` with the reason and no research in step 5.

A bb thread already doing an uncovered update, such as one an earlier run of this skill started, doesn't remove its card. Record the thread so the card shows it, and skip the research in step 5.

### A bot pull request without a config the team relies on

When there's no bot config, or the project's instructions say dependencies are updated by hand, a bot pull request comes from something the team doesn't use as its update process, such as Dependabot security updates turned on in the repo settings. Then the update gets an update card anyway, and the card records which bot pull requests it covers. Pressing the card's button replaces them: step 7 closes them once the update thread starts. Until then they stay open, so the user can still merge one through review-dependabot-prs instead. A grouped bot pull request can span two cards, such as a dev group with a major in it. Record it on each card that covers part of it.

## 4. Group updates into units of work

Each card is one pull request's worth of work. Group so that the cards don't collide and none is too big to review:

- **Packages that release together move together.** Packages from one monorepo or scope at the same version, such as `@babel/*`, `@storybook/*`, `react` with `react-dom` and `@types/react`, or a framework with its official plugins, share one card. Splitting them leaves the project on mismatched versions.
- **A major version gets its own card.** Name the breaking changes that touch this project in the card.
- **Patch and minor updates within the manifest's ranges can share one card per ecosystem**, split into runtime and development dependencies when there are many. These usually only change the lockfile, and separate pull requests would each conflict on it.
- **A security fix gets its own card** even when it's a patch, so it can ship first.
- **A pre-1.0 package's minor update counts as a major** (0.16 to 0.17), since semver lets those break.

## 5. Assess each card

Assess only the update cards for uncovered updates. Covered pull requests get no assessment here: their cards carry what step 3 noted, and review-dependabot-prs assesses each one when the user starts its review. Skip the held-back cards and the cards a thread is already working on too.

For every card you assess, gather enough to judge the risk without doing the update:

- **Semver jump** from the version numbers: patch, minor, or major.
- **Scope:** runtime, or development only (`devDependencies`, `require-dev`, a Gemfile `development` group, a Python dev group, a Go tool).
- **Blast radius:** how many files import it. `git grep -l "<import pattern>" "origin/$DEFAULT" | wc -l`. A build tool or test runner has a large blast radius even with few imports.
- **What changed:** for a major, read the release notes or migration guide and name the breaking changes that apply to this project, by checking the APIs it uses. `gh release list --repo <owner>/<repo>` and `gh release view <tag> --repo <owner>/<repo>` find them for packages on GitHub. For patch and minor groups, skim for anything that isn't a fix.
- **Peer requirements:** a major update that needs a newer runtime (Node, PHP, Ruby, Python, Go) or a newer peer than the project has. Check `engines`, `.nvmrc`, `.tool-versions`, `composer.json` `require.php`, and CI's version matrix.
- **What blocks it from the other side:** for each major, check the peer ranges of the packages that depend on it, such as a lint plugin that supports the compiler only below the new major (`npm view <dependent> peerDependencies`). A blocking range makes the card `Wait`.
- **Security:** the advisory ID, its severity, and whether the vulnerable code path is one the project uses.

Then give each card a verdict. Release age only matters for majors; patch and minor releases from the last few days are normal and don't make a card wait.

- `Update now`: a security fix, or a low-risk update with nothing in its way.
- `Worth doing`: a minor or major update with a contained, known set of changes.
- `Plan first`: a major that needs a runtime upgrade, touches many files, or changes an API the project leans on. The subthread should start by writing a plan, not code.
- `Wait`: a major version released in the last week, a major whose ecosystem hasn't caught up (its plugins don't support it yet), or one blocked by another card. Say what it waits on.

## 6. Show the cards

Check with `bb impromptu-ui help`. If it fails, list the cards in chat as a table (verdict, update, jump, scope, why) and offer to start the subthreads the user picks.

Otherwise, read the `impromptu-ui` skill for the file format and publish with `bb impromptu-ui publish --file /tmp/deps-<repo>/view.json --key dependency-updates`. Use the cards layout, with these sections:

1. **Not covered**, the update cards, ordered `Update now` first, then `Worth doing`, `Plan first`, and `Wait`. When the repo has a bot config, title it `Not covered by Dependabot` (or Renovate).
2. **Covered by Dependabot** (or Renovate), one card per open bot pull request. Leave the section out when there are none or outside the bot-managed case.
3. **Covered by a person's pull request**, one card per such pull request.

Don't merge covered pull requests into one card. Each is a separate piece of work the user starts or skips on its own.

On every card, covered or not, show whether a bb thread is already working on it, from what step 3 found: set the item's `status` to `{ "label": "Thread open @thread:<id>", "tone": "info" }` and leave out the button that would start a second one.

### Update cards

- view `title`: `Dependency updates: <repo>`
- item `id`: a stable slug, such as `npm-react-19` or `npm-dev-minor`
- item `title`: `<package> <from> → <to>`, or for a group, `<ecosystem> <runtime|dev> patch and minor (<count> packages)`
- `badges`: the verdict first (`Update now` danger when it's a security fix and success otherwise, `Worth doing` success, `Plan first` warning, `Wait` neutral), then the semver jump, then the scope, then `Security` when an advisory applies
- `summary`: the first line says why the card has its verdict, without repeating the verdict, which the badge already shows. It's all a collapsed card shows. Then one line each for what changed, blast radius, and anything in the way.
- `summary` also names why nothing covers the update, using the reasons from step 3, such as "Not covered: dependabot.yml ignores majors for this package".
- `details`: the packages in a group with each one's from and to versions, the breaking changes that apply, the advisory, and links to the release notes. When the card replaces bot pull requests (a bot pull request that's behind, or one outside the bot-managed case), end with `Replaces: <owner>/<repo>#<number> <title>` for each, as links, and say pressing the button closes them.
- `draft`: the task for the subthread, written as described in step 7, with `draftLabel` `Task for the update thread`, so the user can edit it before starting
- `actions`:
  - a primary `message` button, `Start update thread`, whose `text` is `Start the update thread for <item id> with this task:` followed by `{draft}` on the lines below. Make it primary on every card except `Wait`.
  - on a `Wait` card, a `message` button, `Start anyway`, with the same text

Impromptu UI adds a Revise field to each card, since every card suggests a course of action. That default is fine: a note sent through it asks you to change the card's task or verdict, so republish the card with the change.

### Covered cards

- item `id`: `pr-<number>`
- item `title`: the pull request's full title and number, such as `Bump the eslint group with 4 updates (#123)`, with `url` set to the pull request
- `badges`: `Major` when it includes one, `Behind` when a newer stable release is out, `Checks failing`, `Conflicts`, and `Superseded`, as they apply
- `summary`: the packages and versions it moves, then one line for each problem: the newer version it's behind, the checks that fail, the conflict with the default branch, a major worth a careful read, or the pull request that supersedes it
- `actions`, when no thread is open for it:
  - for a bot pull request, a primary `message` button, `Review it`, whose `text` is `Start a review-dependabot-prs thread for <owner>/<repo>#<number>.`
  - for a person's pull request, a primary `message` button, `Review it`, or `Refine it` when the user wrote it, whose `text` asks for that thread
- for a superseded bot pull request, a `message` button, `Close it`, whose `text` is `Close <owner>/<repo>#<number>, superseded by <owner>/<repo>#<other number>.`, in place of the review button

After publishing, say in chat how many updates were found, how many open pull requests cover them and how many don't, how many update cards there are, and what was left out (prerelease-only updates, tools that weren't installed), and point to the cards. Give counts rather than listing every pull request, since the cards list them.

## 7. Start a subthread when a button is pressed

When a `Start update thread` message arrives, start the thread with the task as the message gave it, since the user may have edited the draft. Each update thread gets its own worktree on a new branch from the default branch:

```bash
~/.claude/scripts/start-branch-thread deps/<item id> --base "$DEFAULT" --prompt-file - -- \
  --parent-self --parent-notifications stuck --title "Dev: update <package or group> to <version>" <<'EOF'
<task from the message>
EOF
```

Without `start-branch-thread`, use `bb thread spawn --new-environment worktree --base-branch "origin/$DEFAULT" --parent-self --parent-notifications stuck --title "<title>" --prompt-file -`.

Then close the bot pull requests the card replaces, as recorded in step 3. In the bot-managed case, that's only a pull request the user chose to do by hand on this card, such as one that's behind the newest version. Leave every other bot pull request open: the team merges those through review-dependabot-prs. Close a grouped one only once every card that covers part of it has started, and leave it open until then.

```bash
gh pr close <number> --comment "Closing in favor of updating <package or group> to <version> by hand, which covers this bump."
```

Closing a Dependabot pull request also tells Dependabot not to open one for that version again, which is what's wanted here. A review thread for a pull request it closes, such as one a review-dependabot-prs sweep started, has nothing left to do. Archive it with `bb thread archive <id>`.

Then republish the item with `status` `{ "label": "Started @thread:<id>", "tone": "success" }` so the card reads as handled, and name the closed pull requests in its summary. Keep every other card in the file.

When a covered card's `Review it` message arrives for a bot pull request, start a thread on that pull request's branch that runs review-dependabot-prs on it:

```bash
~/.claude/scripts/start-branch-thread <PR URL> --prompt-file - -- \
  --parent-self --parent-notifications stuck --title "Dep #<number>: <pull request title>" <<'EOF'
Use the review-dependabot-prs skill on <PR URL>.
EOF
```

For a person's pull request, start the review or refine thread the same way, titled `Review #<number>: <title>` or `Refine #<number>: <title>`, with a prompt that names the pull request and the skill for it (review-pull-request to review one). For `Close it`, close the pull request with a comment naming the one that supersedes it. Then republish the card with the thread's status, or `{ "label": "Closed", "tone": "neutral" }`.

The task the card's draft holds has to stand alone, since the subthread sees nothing of this one. Write it like this:

```markdown
Update <package or group> in <owner>/<repo> from <from> to <to>.

<For a group, the list of packages with each one's from and to versions.>

Why: <the verdict line from the card, such as "fixes <advisory ID> (high), which affects the upload handler">.

What to watch for:
- <each breaking change that applies, with the files that use the affected API>
- <a runtime or peer requirement, if any>

Release notes: <links>

Use the work-on skill. Update the manifest and lockfile with the project's package manager, then fix what the update breaks and run these checks: <the checks the project's AGENTS.md or CLAUDE.md lists, such as lint, tests, build, and any pre-commit checks; otherwise "the tests and the build">. Check the running app if the update touches what users see. <For a Plan first card: "Start by posting a plan for the migration and wait for the user to approve it before changing code.">

Do not commit or push until the user confirms. When the work is done, draft the pull request description.

On the Impromptu UI card that presents the draft, show the update's diff the way review-dependabot-prs does. Write it with `git diff "$(git merge-base origin/<default branch> HEAD)" > /tmp/<branch>/update.diff`, which includes uncommitted changes. Diff against the merge base, not `origin/<default branch>` itself: once the default branch moves on, a plain diff shows its new commits reversed as if this branch removed them. Then and add `"changes": [{ "patchFile": "/tmp/<branch>/update.diff" }]` with `"changesLabel": "Files changed"`. The lockfile shows as the packages whose versions moved, so keep the manifest's diff and any code changes in the same file. Write the file again and republish whenever the change does.

Goal: <package or group> updated to <to> with the project's checks passing.
Done is:
- <manifest> and lockfile on <to>
- Tests and build pass
- PR description drafted
```

## Gotchas

- **Lockfile conflicts between subthreads.** Two update threads in one ecosystem each rewrite the lockfile, so the second pull request to merge will conflict. Say so when the user starts more than one, and suggest merging them in card order. The resolve-merge-conflicts skill handles the conflict, and the fix is to rerun the install rather than hand-merge the lockfile.
- **"Latest" may be on a different release line.** A project can tag a backport to an older major as latest. Check the version is the newest on the line the project should move to.
- **An update past the range needs a manifest change.** Don't report a major as available within range. When the newest version is outside the manifest's range, the task should say to change the range, not only the lockfile.
- **Deprecated and renamed packages.** `npm outdated` doesn't show that a package moved to a new name. When a package's last release is old, check the registry for a deprecation notice (`npm view <package> deprecated`) and make the card about the replacement.
- **Don't cite release-note claims you haven't read.** Name a breaking change only after reading it in the release notes or migration guide, and link where it came from.
