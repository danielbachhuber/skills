Summarize these pull requests in <owner>/<repo>'s stack: <#n, #n, #n>. <For a branch with no PR: "and the branch <branch>, which has no PR; diff it against <the branch below it>.">

For each one, read its description (`gh pr view <n> --repo <owner>/<repo> --json title,body,baseRefName,headRefName,headRefOid`) and its diff against its own base branch (`gh pr diff <n> --repo <owner>/<repo>`), not against the default branch. Read the files the diff depends on at the head commit when you need them.

Return one JSON object per PR, in the shape of this example, and nothing else:

<the contents of templates/summary.json>

- `oneLine` says what someone can do once the PR lands, not what files it changes.
- `acceptance` lists three to six end states someone could check, taken from the description where it has them and from the code where it doesn't.
- Use only function, component, and procedure names you found in the code. Do not guess a name from the description.
- `testing.tests[].checks` comes from each test's assertions. When you only read a test's name, add "(from the name only)".
- `notCovered` lists behaviors the change has that none of its tests check, such as a permission check, an error, or an email.
- Set `summarizedAt` to the PR's `headRefOid`.

After the JSON, list in a sentence or two any call chain you did not trace step by step, and anything in a description that the diff does not support.
