---
name: track-feedback
description: Use when a thread works through several points of feedback from one source, such as a person's email, a screencast, a usability test, a customer interview, or a shared doc of feature requests, and each point will end up as an issue, a comment, a fix, or a decision; when the user asks for a list of the feedback with where each point stands; and when the user asks where that feedback stands now. Reuses the thread's feedback document when it has one, such as a list the user asked for or screencast-feedback's feedback.md, and otherwise keeps one Markdown file per source, with a row for every point and its current status, pinned to the thread. process-customer-interview and process-usability-testing use it after they publish their action cards.
argument-hint: [source of the feedback, or an existing feedback file]
---

# Track feedback

Keep one Markdown file for a source of feedback, with a row for every point and where it
stands. The user opens it to see what is left without scrolling the thread. Impromptu UI
cards are for acting on one point. The file is the record of all of them, including the
points with no card, the points handled in other threads, and the points the user decided
to leave alone.

## 1. Reuse the thread's feedback document

A thread keeps one feedback document. Before writing a new one, look for one the thread
already has:

- `bb impromptu-ui pins` lists the files pinned to this thread.
- Files this thread wrote or linked that list the feedback point by point, such as a
  status file the user asked for or `screencast-feedback`'s `feedback.md`.
- An existing `~/projects/drafts/feedback-*.md` for the same source, from an earlier
  thread.

When one exists, track status in it and skip to step 2. Add the Status and Where and
notes columns from the layout below when it has none, and keep its own numbering and
layout. Two documents are kept differently:

- **`screencast-feedback`'s `feedback.md`** is rendered from `feedback.json`, so don't
  edit it. Set each item's `outcome` in `feedback.json`, in the shape `report.py`'s
  docstring gives, and run `report.py` and `screens.py` again, so `annotated-screenshots.html`'s pins
  change color too. A fixed item's pull request goes in the outcome's `links`. Put what
  the outcome statuses can't say in its note.
- **A snapshot from `process-customer-interview` or `process-usability-testing`** is a
  write-up kept with the interviews, not a feedback document. Don't add status to it.
  Start a feedback file beside the thread's other drafts, as below.

## 2. Start a file when there is none

Write it to `~/projects/drafts/feedback-<slug>.md`, where the slug names the person,
the kind of source, and its date, such as `feedback-<person>-screencast-<YYYY-MM-DD>.md` or
`feedback-<person>-feature-requests-<YYYY-MM-DD>.md`. When the user names another folder,
write it there.

List every point, not only the ones with an action yet. Take the points in the order and
with the numbers the source uses, such as "A1" or "1." to "3.". When
the source has no numbers, number them in the order they come. A point's number never
changes, so the user can refer to "point 4" across turns and threads. When two points
turn out to be one, keep both rows and mark the later one "Merged into 4".

Use this layout:

```markdown
# <Person>'s <kind of feedback>, <YYYY-MM-DD>: status

Source: <link to the doc, email, or recording, or the source named in plain text>.
Worked through in @thread:<this thread's id>. Status as of <YYYY-MM-DD>.

**Fixed: 3. Issue filed: 4. Needs issue: 2. Not decided: 1.**

| # | Issue | Point | Status | Where and notes |
| --- | --- | --- | --- | --- |
| 4 | Show which exports are still running on the dashboard | "I can't tell if it's still going or if it died" (11:22, 15:48) | Needs issue | Issue card drafted, waiting on Create issue. |
| 1 | Merge duplicate rows in the import preview | Saw the same row twice in the preview and wasn't sure which to keep (email, second paragraph) | Fixed | [Show a row imported twice as one line with its count (#123)](https://github.com/<owner>/<repo>/issues/123), fixed by [fix(import): show a row imported twice as one line with its count (#124)](https://github.com/<owner>/<repo>/pull/124). |
```

- **Issue** describes the problem or request in a few plain words, written the way an
  issue title would be. When the point is filed, use the issue's title.
- **Point** is the feedback as the person gave it: a short quote, or a close paraphrase
  when the quote runs long, followed by its locator in parentheses. The locator is a
  timestamp in a recording, a section of a doc, or a paragraph of an email. Leave the
  locator out when the source has none.
- Add a column the source supplies, such as the person's own priority, after **Point**.
- **Status** is one of the values below. Sort the rows by status in that order, then by
  number, so what still needs the user sits at the top.
- **Where and notes** links every issue, pull request, and comment by its full title and
  number, as the user's rules for links require. Name the thread that is working on a
  point as `@thread:<id>`. Add one short note when the status alone would mislead, such
  as "Archived items now sort last rather than staying in place" or "Worth checking with
  the person who raised it".

The status values, open first:

| Status | Means |
| --- | --- |
| Needs issue | Should become an issue. Say whether its card is drafted. |
| Needs comment | Belongs on an issue that already exists. Say whether its card is drafted. |
| Not decided | The user hasn't said what to do with it. |
| In progress | A thread or pull request is working on it. Link it. |
| Issue filed | Filed and still open. |
| Commented | Added to an existing issue that is still open. |
| Fixed | The fix merged. Link the pull request. |
| Merged into N | Covered by another point's row. |
| Won't do | The user decided to leave it. Say why in a few words. |

The summary line counts each status that has a row, in the same order.

Pin the document to the thread, whether you started it or reused it, so the user can
open it from any turn:

```bash
bb impromptu-ui pin ~/projects/drafts/feedback-<slug>.md --title "<Person>'s feedback"
```

Link it in chat by its absolute path once, when you first write it.

## 3. Keep it current

Update the file in the same turn as any change to a point, before your reply:

- A card's button files an issue, posts a comment, or the user drops the card.
- A pull request for a point opens or merges.
- A subthread you started for a point reports back.
- The user decides what to do with a point in chat.

Change the row's status and links, move the row to its new place in the sort, and update
the summary line and the "Status as of" date. Never delete a row.

When a card in the thread's Impromptu UI view covers a point, say in its `summary` which
point it is, such as "Point 4 in the feedback file", so the card and the row match.

## 4. Refresh it on request

When the user asks where the feedback stands, or opens the thread after a few days,
check each linked issue and pull request rather than trusting the file:

```bash
grep -oE 'github\.com/[^/]+/[^/]+/(issues|pull)/[0-9]+' ~/projects/drafts/feedback-<slug>.md | sort -u |
  while read -r u; do gh issue view "https://$u" --json number,state,title,closedByPullRequestsReferences \
    --jq '"\(.number) \(.state) \(.title) closed by: \([.closedByPullRequestsReferences[].number] | join(","))"' 2>/dev/null ||
    gh pr view "https://$u" --json number,state,title --jq '"\(.number) \(.state) \(.title)"'; done
```

Mark a point Fixed when its issue closed with a merged pull request, and link that pull
request. When an issue closed without one, read its last comment to learn why, and note
it. Also look for open issues and merged pull requests that cover a point the file still
lists as open, and say so in its notes, such as "#125 looks like it covers this", rather
than changing its status yourself.

Then tell the user in one line what changed since the last refresh, and how many points
are still open.

## Common mistakes

| Mistake | Instead |
|---|---|
| A Point column that restates the Issue column | Point holds the person's own words and where they said them |
| Listing only the points that have a card | Every point gets a row, including ones the user may leave alone |
| Renumbering after a merge or a dropped point | Keep the numbers; mark the row Merged into N or Won't do |
| Deleting a row once its point is fixed | Keep it with status Fixed and the pull request linked |
| A bare `#123` in the Where column | Full title and number as one link |
| Updating the file only when the user asks | Update it in the turn that changed the point |
| Marking an issue Fixed because it closed | Check it closed with a merged pull request |
| Repeating the file's table in chat | Link the file and say what changed |
| A second file when the thread already has a feedback document | Track status in the existing document |
| Editing `screencast-feedback`'s `feedback.md` by hand | Set the item's `outcome` in `feedback.json` and rerun `report.py` and `screens.py` |
| Adding status columns to an interview or usability test snapshot | Keep status in a separate feedback file |
