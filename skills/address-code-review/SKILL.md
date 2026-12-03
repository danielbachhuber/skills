---
name: address-code-review
description: Use when working through review feedback on a pull request — a reviewer requested changes, left inline comments, or the user asks to address, respond to, or work on a PR review.
---

# Address Code Review

## Overview

Work a reviewer's comments one at a time. Create a worktree if you need to, so the work isn't done in the main checkout. You might already be on a worktree, though, so creating one might not be necessary. Each comment gets its own diff, the user's approval, and its own commit. Push once at the end, then reply to each addressed comment with the commit SHA and nothing else. Last, check whether the PR description still matches the branch, and suggest an update if it doesn't.

**The user approves every change before it becomes a commit.** Never batch the walkthrough, and never post to GitHub before the push.

## 1. Check out the PR in a worktree

Use the native `EnterWorktree` tool (not the `superpowers:using-git-worktrees` skill). A fresh worktree branches from `origin/main`, so check out the PR branch inside it:

```bash
gh pr view <n> --json number,title,headRefName,body,url
git fetch origin <headRef>
git checkout -B <headRef> origin/<headRef>
```

The session is now worktree-isolated: run every git command from the worktree root, with no `-C` redirect and no `cd` into a subdirectory first. A worktree-isolated session refuses both.

## 2. Read the review

```bash
gh api repos/<owner>/<repo>/pulls/<n>/reviews \
  --jq '.[] | "=== \(.id) \(.user.login) [\(.state)]\n\(.body)"'

gh api repos/<owner>/<repo>/pulls/<n>/comments --paginate \
  --jq '.[] | "=== \(.id) | \(.user.login) | \(.path):\(.line // .original_line) | reply_to \(.in_reply_to_id // "none")\n\(.diff_hunk)\n---\n\(.body)\n"'
```

Keep the comment ids. Replies go to `/comments/<id>/replies`, never to a top-level PR comment.

## 3. Consider the feedback

**REQUIRED SUB-SKILL:** Use `superpowers:receiving-code-review` before writing any code. Verify each claim against the codebase first, and push back with technical reasoning where the reviewer lacks context. Where a claim is checkable, check it: this beats reasoning about it in prose.

Sort the comments into three buckets:

- **Code change** — gets a diff, a commit, and a bare-SHA reply.
- **Question or discussion** — gets a prose reply, no commit.
- **Out of scope** — offer to file an issue rather than growing the PR.

When a comment can be fixed more than one way, ask which as an inline Impromptu UI question, one answer per fix with your pick as `primary`, not with a question tool or in chat.

## 4. Walk the changes, one comment at a time

Do the work first, then write one message. For each code-change comment:

1. Read what you need, make the edit, and run `git diff -- <path>` — all tool calls.
2. **Then**, with no further tool calls, write a single message containing:
   - the reviewer's comment quoted verbatim, with its id
   - what you concluded about it
   - the full diff, inline, in a fenced `diff` block
   - the commit subject you would use
3. Ask for the yes. When `bb impromptu-ui help` succeeds, load the `impromptu-ui` skill and publish the question with `"layout": "inline"` under the key `review-fix-<comment-id>`, as the last tool call before the message. Its title is the commit subject, and its answers are "Commit" (`primary`, or "Commit and push" on the last comment) and "Change it". End the message on the diff and the commit subject, without asking in chat. Without the plugin, end the message on the question.
4. Stop and wait.

**Everything the user needs to judge the change goes in that one final message.** Two different things bury it otherwise, and both have happened:

- **Content left in tool output.** Tool results collapse to "Ran 1 shell command", so a diff shown only that way is invisible. Copy it into the message text.
- **Content written before a tool call.** Anything you say and then follow with a tool call is folded into the collapsed "Worked for 2m 8s" section. A quote written at the top of the turn and followed by one more command ends up hidden, while the diff below the last command stays visible — so the user sees a change with no sign of what it was for.

The order to hold: finish every tool call, then write. If you realise mid-message that you need to check something, check it and then rewrite the whole message, quote included. Never continue below a tool call and assume what you already wrote is still on screen.

Show one comment's diff per message. The user asked for incremental, which means they see one change, respond, and then see the next.

## 5. Commit on approval

Verify before committing, in the packages you touched. For example:

```bash
pnpm typecheck && pnpm lint && pnpm test <affected-spec>
pnpm check-format   # from the repo root
```

One commit per comment. Narrowest accurate scope, no issue references. Body says what the reviewer found and what changed.

Never amend and never force-push: the branch is already on the remote, so every fix is a new commit on top.

If the user redirects the change ("can't we drop this entirely?"), redo the edit, show the new diff, and wait again. Their redirection replaces your version, so do not commit the version they rejected.

## 6. Push, then reply

Push once, after the last commit:

```bash
git push origin <headRef>
```

Then reply per comment. **A comment addressed by a commit gets the full 40-character SHA and nothing else:**

```bash
git rev-parse HEAD   # read the SHA back; never retype it from earlier output
gh api repos/<owner>/<repo>/pulls/<n>/comments/<comment-id>/replies \
  -f body='b2de47ae27f19c3a8d4e5b6079f1a2c3d4e5f607' --jq '.html_url'
```

No "Fixed in", no summary. The SHA links to the commit, and the commit message carries the explanation.

Copy the SHA from `git rev-parse`, not from a `git commit` or `git push` line you read a moment ago. A retyped or abbreviated SHA with one character wrong is one GitHub cannot resolve, and it renders as plain text — which looks exactly like a reply posted before the push, but isn't. Confirm the link resolved:

```bash
gh api repos/<owner>/<repo>/pulls/comments/<reply-id> \
  -H 'Accept: application/vnd.github.html+json' --jq '.body_html'
```

`<a class="commit-link" ...>` means it linked. A bare `<p>` with the SHA as text means it did not; `PATCH` the same endpoint with the correct SHA.

Prose replies (questions, pushback, out-of-scope) are different: write them to `~/projects/drafts/pr-<n>-review-replies.md` first, show them in chat, and post only after the user confirms. Delete the draft once posted.

### Prose replies with the impromptu-ui plugin

If `bb impromptu-ui help` succeeds, also publish the prose replies above the composer, so the user can read each one next to the comment it answers, edit it, and post it with one click. The `impromptu-ui` skill has the file format. Publish once every reply is drafted, with `bb impromptu-ui publish --file /tmp/pr-<n>-replies/view.json --key review-replies`, one item per comment:

- view `title`: `Review replies: #<n>`
- item `id`: `comment-<comment-id>`; `title`: `<reviewer> on <path>:<line>`, or `<reviewer>'s review` for a note in a review body; `url`: the comment's `html_url` (the review's, for a review body), which makes the title a direct link to it
- `badges`: what the reply does (`Pushback`, `Answer`, `Thanks`, `Out of scope`)
- `summary`: first line is your conclusion in a few words, since it is all the row above the composer shows. Then the reviewer's comment quoted verbatim.
- `details`: the evidence behind the reply, with file and line references
- `draft`: the reply exactly as in the draft file, with `draftLabel` set to `Reply to post`
- `actions`: a primary `message` button, `Post reply`, with `text` `Post this reply to review comment <comment-id> on #<n>:` followed by `{draft}` on the lines below. The title already links to the comment, so no separate link button. A note in a review body has no thread to reply in, so its button says `Post as a PR comment` and its text says so.

In chat, say how many replies are above the composer and link the draft file. Do not repeat the replies in chat.

Pressing a button is the user's yes for that reply. When its message arrives, post the reply exactly as it appears in the message, since the user may have edited it, to `/comments/<comment-id>/replies`, remove it from the draft file (delete the file once it is empty), and republish with the same key, keeping the posted item in the view so it shows as done. Post only the reply the message names.

## 7. Check the PR description

Once every comment is handled, check whether the PR description still matches the branch. Review fixes often change what the description claims: a renamed function, a dropped approach, a behavior the reviewer asked to change, a new test, or a screenshot that no longer shows the current UI.

Fetch the current body first, since the user may have edited it since it was written:

```bash
gh pr view <n> --json body --jq .body
```

Compare it against the commits this round added (`git log --oneline <first-new-commit>^..HEAD`). If nothing it says is now wrong or missing, say so in one line and stop.

If it needs changes, suggest them rather than making them. Load the `draft-pr-description` skill, write the revised description to `~/projects/drafts/pull-request-<n>-<headRef>.md`, starting from the fetched body and changing only what the review made stale, and show what changed and why. Update the PR with `gh pr edit <n> --body-file <draft>` only after the user confirms, then delete the draft.

## Order matters

Push before replying, always. A reply posted before the push names a SHA the remote does not have, so the link is dead.

## Common mistakes

| Mistake | Fix |
|---------|-----|
| Diff shown only in tool output | Paste it inline as a fenced `diff` block |
| Quote written, then another tool call | Finish every tool call first, then write the whole message |
| Final message shows a diff but not the comment | Both belong in the same message, quote first |
| All diffs in one message | One comment per message, wait between each |
| Reply before push | Push first, so the SHA resolves |
| SHA retyped from memory or abbreviated | Read it back with `git rev-parse HEAD`, post all 40 characters |
| Prose around the SHA | Bare SHA only for a commit-addressed comment |
| Top-level PR comment | Reply in the thread via `/comments/<id>/replies` |
| Commit before approval | Show the diff, wait for a yes |
| Commit question asked in chat | Publish it inline above the composer |
| `git -C` or `cd` in a worktree session | Run git from the worktree root |
| Fixing an out-of-scope suggestion | Offer to file an issue instead |
| PR description left describing the pre-review code | Check it after the replies, and suggest an update as a draft |
| PR description edited without fetching it first | Fetch the current body, so the user's edits survive |
