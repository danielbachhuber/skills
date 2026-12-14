---
name: triage-dependency-updates
description: Use when the user wants to know which dependency updates a project has available, such as "what's outdated here", "triage dependency updates", "which packages should we upgrade", or "check for new versions", and wants each update worth doing offered as its own subthread to carry out. For reviewing Dependabot pull requests that are already open, use review-dependabot-prs.
argument-hint: "[project path]"
---

# Triage dependency updates

## Overview

List the dependency updates a project has available, sort them into units of work that each make sense as one pull request, and show one card per unit above the composer. Each card says what the update is, how risky it looks, and why, and has a button that starts a subthread to do the update in its own worktree.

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

## 3. Check for updates already in progress

An update that a person already has a pull request or a thread for doesn't need a new card. An update that only a bot's pull request covers still gets one. Check:

```bash
gh pr list --state open --search "author:app/dependabot" --json number,title,url --limit 100
gh pr list --state open --search "author:app/renovate" --json number,title,url --limit 100
gh pr list --state open --search "<package> in:title" --json number,title,url,author
bb thread list --json 2>/dev/null | jq -r '.[] | select((.title // "") | test("dep|update|upgrade|bump|<pr numbers>"; "i")) | "\(.id) \(.title)"'
```

Read each bot pull request's body for the packages and versions it moves, since its title often names a group ("bump the eslint group with 4 updates"). Search bb threads once with general words and the pull request numbers, since a thread about a grouped PR won't name each package.

When a Dependabot or Renovate pull request covers an update, make the card anyway and record which bot pull requests it covers. Pressing the card's button replaces them: step 7 closes them once the update thread starts. Until then they stay open, so the user can still merge one through review-dependabot-prs instead. A grouped bot pull request can span two cards, such as a dev group with a major in it. Record it on each card that covers part of it.

When a person's pull request or a bb thread doing the update covers it, leave the card out and list it at the end of the summary with a link. A thread that only reviews a bot pull request, such as one titled `Dep #<number>`, doesn't count, since step 7 archives it along with the pull request. For a pull request that covers the update, two cases still need a mention:

- **The pull request is behind.** It moves a package to an older version than the newest stable release. Note the newer version in the summary.
- **The pull request's checks fail.** Say so in the summary, since the update isn't as safe as the PR looks.

A bot pull request whose update no card covers, such as one for a version the project already has or one held back on purpose, goes at the end of the summary with a link and the reason, so the user can close it.

Also drop versions the project holds back on purpose. Read the manifest for a pinned version with a comment, a `resolutions` or `overrides` entry, Renovate or Dependabot `ignore` rules, and a recent commit that reverted the same update (`git log origin/$DEFAULT --oneline -S '"<package>"' -- <manifest>`). List these at the end of the summary with the reason.

## 4. Group updates into units of work

Each card is one pull request's worth of work. Group so that the cards don't collide and none is too big to review:

- **Packages that release together move together.** Packages from one monorepo or scope at the same version, such as `@babel/*`, `@storybook/*`, `react` with `react-dom` and `@types/react`, or a framework with its official plugins, share one card. Splitting them leaves the project on mismatched versions.
- **A major version gets its own card.** Name the breaking changes that touch this project in the card.
- **Patch and minor updates within the manifest's ranges can share one card per ecosystem**, split into runtime and development dependencies when there are many. These usually only change the lockfile, and separate pull requests would each conflict on it.
- **A security fix gets its own card** even when it's a patch, so it can ship first.
- **A pre-1.0 package's minor update counts as a major** (0.16 to 0.17), since semver lets those break.

## 5. Assess each card

For every card, gather enough to judge the risk without doing the update:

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

Otherwise, read the `impromptu-ui` skill for the file format and publish with `bb impromptu-ui publish --file /tmp/deps-<repo>/view.json --key dependency-updates`. Use the cards layout, one item per card, ordered `Update now` first, then `Worth doing`, `Plan first`, and `Wait`.

- view `title`: `Dependency updates: <repo>`
- item `id`: a stable slug, such as `npm-react-19` or `npm-dev-minor`
- item `title`: `<package> <from> → <to>`, or for a group, `<ecosystem> <runtime|dev> patch and minor (<count> packages)`
- `badges`: the verdict first (`Update now` danger when it's a security fix and success otherwise, `Worth doing` success, `Plan first` warning, `Wait` neutral), then the semver jump, then the scope, then `Security` when an advisory applies
- `summary`: the first line says why the card has its verdict, without repeating the verdict, which the badge already shows. It's all a collapsed card shows. Then one line each for what changed, blast radius, and anything in the way.
- `details`: the packages in a group with each one's from and to versions, the breaking changes that apply, the advisory, and links to the release notes. When bot pull requests cover the card, end with `Replaces: <owner>/<repo>#<number> <title>` for each, as links, and say pressing the button closes them.
- `draft`: the task for the subthread, written as described in step 7, with `draftLabel` `Task for the update thread`, so the user can edit it before starting
- `actions`:
  - a primary `message` button, `Start update thread`, whose `text` is `Start the update thread for <item id> with this task:` followed by `{draft}` on the lines below. Make it primary on every card except `Wait`.
  - on a `Wait` card, a `message` button, `Start anyway`, with the same text

Impromptu UI adds a Revise field to each card, since every card suggests a course of action. That default is fine: a note sent through it asks you to change the card's task or verdict, so republish the card with the change.

After publishing, say in chat how many updates were found, how many cards there are, and what was left out (in-progress pull requests, held-back versions, tools that weren't installed), and point to the cards.

## 7. Start a subthread when a button is pressed

When a `Start update thread` message arrives, start the thread with the task as the message gave it, since the user may have edited the draft. Each update thread gets its own worktree on a new branch from the default branch:

```bash
~/.claude/scripts/start-branch-thread deps/<item id> --base "$DEFAULT" --prompt-file - -- \
  --parent-self --parent-notifications stuck --title "Dev: update <package or group> to <version>" <<'EOF'
<task from the message>
EOF
```

Without `start-branch-thread`, use `bb thread spawn --new-environment worktree --base-branch "origin/$DEFAULT" --parent-self --parent-notifications stuck --title "<title>" --prompt-file -`.

Then close the bot pull requests the card replaces, as recorded in step 3. Close a grouped one only once every card that covers part of it has started, and leave it open until then.

```bash
gh pr close <number> --comment "Closing in favor of updating <package or group> to <version> by hand, which covers this bump."
```

Closing a Dependabot pull request also tells Dependabot not to open one for that version again, which is what's wanted here. A review thread for a pull request it closes, such as one a review-dependabot-prs sweep started, has nothing left to do. Archive it with `bb thread archive <id>`.

Then republish the item with `status` `{ "label": "Started @thread:<id>", "tone": "success" }` so the card reads as handled, and name the closed pull requests in its summary. Keep every other card in the file.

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
