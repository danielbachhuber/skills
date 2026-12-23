Summarize these items of <the change, such as "<owner>/<repo>'s stack" or "the branch <branch>">: <the items, such as "#n, #n, #n", or areas with their folders>. <For a branch in a stack with no PR: "and the branch <branch>, which has no PR; diff it against <the branch below it>.">

Read each item's diff:

- **A PR:** read its description (`gh pr view <n> --repo <owner>/<repo> --json title,body,baseRefName,headRefName,headRefOid`) and its diff against its own base branch (`gh pr diff <n> --repo <owner>/<repo>`), not against the default branch.
- **An area of a PR or a branch:** read `git diff <base> <head> -- <folders>`, where `<base>` is the merge-base commit.
- **An area of uncommitted work:** read `git diff <base> -- <folders>` in <the checkout path>, which covers edits to tracked files, and read each new file from `git ls-files --others --exclude-standard -- <folders>`, since `git diff` leaves untracked files out. Do not run `git add`, `git stash`, or anything else that changes the checkout.
- **A commit:** read `git show <sha>`.

Read the files the diff depends on at the head commit, or in the checkout for uncommitted work, when you need them.

Return one JSON object per item, in the shape of this example, and nothing else:

<the contents of templates/summary.json>

- `oneLine` says what someone can do once the item lands, not what files it changes.
- `acceptance` lists three to six end states someone could check, taken from the description where it has them and from the code where it doesn't.
- `pieces` lists the components, functions, and files a reader would look for, most important first, usually two to five. Mark each `new` or `changed`, and say in `what` what it does now, not how the diff changed it.
- Use only function, component, and procedure names you found in the code. Do not guess a name from the description.
- `testing.tests[].checks` comes from each test's assertions. When you only read a test's name, add "(from the name only)".
- `notCovered` lists behaviors the change has that none of its tests check, such as a permission check, an error, or an email.
- Set `summarizedAt` to <the PR's `headRefOid`, the commit's SHA, or for an area, the hash the brief gives you>.

After the JSON, list in a sentence or two any call chain you did not trace step by step, and anything in a description that the diff does not support.
