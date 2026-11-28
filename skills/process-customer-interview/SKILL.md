---
name: process-customer-interview
description: Use when the user shares a customer interview, user interview, or discovery call transcript, such as a Google Doc from Google Meet's transcript or Gemini notes, a pasted transcript, or a local file, and wants it written up, summarized, processed, or turned into an interview snapshot, notes, opportunities, or insights.
argument-hint: <Google Doc URL, file path, or pasted transcript> [target folder or file]
---

# Process a customer interview

Turn one interview transcript into an interview snapshot: a one-page summary of who
the person is, the stories they told about what they actually did, and the opportunities
those stories point to. The format comes from Teresa Torres's
[Continuous Discovery Habits](https://www.producttalk.org/interview-snapshot/). A snapshot
is made once per interview, soon after it, so that weeks later anyone can recall the
conversation and compare it with others.

The snapshot links to the transcript. It never copies the transcript in. Every quote in it
is verbatim, and every opportunity and insight points to the quote it came from. Before
the snapshot is done, the user goes through the whole transcript, one stretch at a time,
to confirm each part is either in the snapshot or left out on purpose.

## 1. Get the transcript

**Google Doc.** Take the document ID from the URL (`/document/d/<id>/`) and the tab ID
from `?tab=t.xxx` if there is one, then save the text outside the repository:

```bash
mkdir -p /tmp/process-customer-interview/<slug>
~/.claude/scripts/fetch-google-doc.ts <doc id> [t.xxx] > /tmp/process-customer-interview/<slug>/transcript.md
```

- With a tab ID, the script prints only that tab. Without one, it prints every tab, each
  under a `<!-- tab: <title> (<tab id>) -->` line. Use those lines to find the tab IDs,
  then fetch again with the transcript tab's ID, so `transcript.md` holds that tab alone.
  The coverage check in step 7 counts its lines.
- Gemini's "Take notes" docs usually have a notes tab, which is Gemini's own summary, and a
  transcript tab. Quote only from the transcript tab. The notes tab may help you find
  moments, but its sentences are Gemini's words, not the person's. If the doc has notes
  and no transcript, say so in the snapshot's header and quote nothing as said aloud.
- If the fetch fails with an authentication error, stop and tell the user. Do not try the
  Drive connector, a browser, or another route.

**File or pasted text.** Read the file, or save the pasted text to
`/tmp/process-customer-interview/<slug>/transcript.md` so you can search it later.

Record the source link for the header: the Doc URL with its tab
(`https://docs.google.com/document/d/<id>/edit?tab=t.xxx`), pointing at the transcript
tab, or the absolute path of the local file. For a pasted transcript with no link, write
"Pasted into the chat, not saved" so a reader knows there is nothing to open.

## 2. Decide where the snapshot goes

1. If the user or the calling context names a file path, write there.
2. If it names a folder, look for a `README.md` in it. Follow its naming and format rules:
   they win over this skill's template where they differ. For example, a README that asks
   for `YYYY-MM-DD <name or household>.md` with "who it was with, when, and what they
   said" sets the filename and the header, and the sections below fill in the rest.
3. Otherwise write to `~/projects/drafts/interview-YYYY-MM-DD-<name>.md`.

Use the interview's date, not today's. If the file already exists, read it first and ask
before replacing it.

When running in bb (`$BB_THREAD_ID` is set), name the thread after the interview once you
know who it was with and when, so it can be told apart in the sidebar from other interview
threads: `bb thread update --self --title "Interview: <name>, <YYYY-MM-DD>"`.

## 3. Read the whole transcript

Read it end to end before writing anything. Work out:

- Who the interviewer is and who the interviewee is. Speaker labels may be names, "You",
  or "Speaker 1". Check against how they talk to each other.
- How timestamps appear. Meet and Gemini transcripts put a time marker every few minutes
  rather than on every line. Cite the nearest marker before the quote as it is written, such as `~00:14:10`.
  If there are no timestamps, cite the speaker only. This applies to every quote in the
  snapshot, including short ones inside a sentence, such as in a story step or a quick fact:
  write `"the line goes out the door" (~00:15:00)`. Add the speaker too when it isn't obviously
  the interviewee. Two things are not quotes and get no timestamp: opportunity headings,
  which are your paraphrase and carry no quote marks, and names of
  things, such as a button label, a menu item, or the name of a list or store.
- The **stories**: specific past times the person did something ("last Tuesday I...",
  "the last time we..."). These are the core of the snapshot.
- What is **not** a story: generalizations ("I usually..."), opinions, guesses about the
  future ("I would definitely use..."), and solutions the person asks for. These still go
  in the snapshot, but as insights, labelled as what they are. They are weaker evidence
  than what someone did.

## 4. Write the snapshot

Use these sections in this order: Quick facts, Insights, Opportunities, Stories, then any
other section the interview calls for. Leave a section out rather than fill it with guesses,
and leave out any quick fact the transcript doesn't state.

```markdown
# <Name>, <YYYY-MM-DD>

- **Who.** <Name>, <one line on who they are, as they described themselves>
- **When.** <Date>, <length if known>
- **Interviewer.** <Name(s)>
- **Source.** [<Doc title>, <tab title> tab](<Doc URL with ?tab=>)

> "<Memorable quote>"
> <Speaker>, ~<timestamp>

## Quick facts

- <Facts that put the conversation in context and let you group interviews later:
  role, household, tools they use, how often they do the thing you asked about.>

## Insights

- <Something notable that is not an opportunity yet: a surprise, a workaround, a
  generalization, a feature they asked for. Say which it is.>
  - "<verbatim quote>" (<Speaker>, ~<timestamp>)
  - "<another quote, if it adds something>" (<Speaker>, ~<timestamp>)

## Opportunities

- <Need, pain point, or desire, in one short third-person sentence, without quote marks or
  bold: They don't know what's in the fridge until they open it.>
  - Why it ranks here: <one line: how often, what it costs, any workaround, how much of the
    call it took>.
  - From <story title>: "<verbatim quote>" (<Speaker>, ~<timestamp>)

## Stories

### <Short title for the story>

*<One sentence: what this story is, and what makes it worth reading when that isn't plain
from the story itself.>*

<What happened, in the order it happened, as a numbered list. Each step says in plain
words what happened, then gives the quote it rests on as an indented sub-bullet, with its
timestamp. Keep the step short and the quote to the words that show it. A step with no
quote is one the person didn't say, so cut it or find the words.>

1. <What happened>
   - "<verbatim quote>" (~<timestamp>)
2. <What happened>
   - "<verbatim quote>" (~<timestamp>)

## <Any other section the interview calls for>

<Such as findings from the person trying the product during the call. Same quote rules.>
```

How to fill each part:

- **Memorable quote.** One to three sentences that will bring the conversation back to
  mind months later. Strong feeling or an unusual behavior makes a good one.
- **Insights.** Things worth coming back to that aren't opportunities yet. Generalizations
  and speculation go here, marked as such ("Said they usually...", "Guessed they would...").
  So do requested features, each with the opportunity it may point to. Order them by how
  much each one should change what gets built or asked next, most first. A surprise that
  contradicts what the product assumes, or a workaround the product could replace, comes
  before background that only confirms what you already knew.
- **Opportunities.** Write each one as an unmet need, pain point, or desire, written in the
  third person with "they" for the person or household, in one short sentence of about 15 words or fewer. Leave the
  detail to the sub-bullets. Test each one: if there is only one way to address it, it is a
  solution, so ask why the person wants it and write that down instead. "They want an app that
  reminds them to buy milk" is a solution. "They run out of milk without noticing" is the
  opportunity. When several opportunities are parts of a larger one, nest them under it.
  Order them strongest first, by what this interview shows: how often it happens ("every
  week" beats "once last year"), what it costs them in time, money, or stress, whether
  they already work around it (a workaround means they care enough to act), and how much
  of the call they spent on it, unprompted. Rank the top-level ones and, within each, the
  nested ones. Say why in the "Why it ranks here" sub-bullet, so the user can disagree. One
  interview can't say how many people share an opportunity; that ranking happens across
  interviews, not here. An opportunity mentioned once in passing goes last, however big it
  sounds.
- **Stories.** One subsection per specific story. Under its heading, an italic line says
  what the story is. Add why it matters only when the story doesn't show that by itself,
  such as how often it happens. Don't add a sentence about how the product fits in ("It's
  the routine the app would replace"): the Opportunities and Insights sections make that
  case, with their evidence. This is the "experience map" from Continuous
  Discovery Habits, written as steps instead of a drawing. Keep it to what the person said
  happened, with no commentary from you.

Every quote that backs a bullet or a numbered step goes under it as an indented sub-bullet,
one quote per sub-bullet, in every section: Quick facts, Insights, Opportunities, Stories,
and any other. A short quote inside a sentence stays inline, with its timestamp. Nested
opportunities come after the parent's sub-bullets.

Keep what the person said apart from what you think it means. Quotes and story steps
are theirs. Opportunity statements and insights are your reading, and each
one carries the quote it rests on so a reader can check it.

### Example

Made up, for shape only:

```markdown
## Insights

- Requested feature: a text message when a repair is done. May point to the
  "is it ready yet" calls below.
  - "If it just texted them, I'd never pick up that phone" (Dana, ~00:15:00)

## Opportunities

- They can't tell which bikes are ready without walking to the workshop.
  - Why it ranks here: every Saturday, a line at the counter, raised three times.
  - From "Saturday pickup rush": "I had four people at the counter and I'm running back
    there to look at tags" (Dana, ~00:12:00)
  - Customers call to ask if their bike is done, and they don't know offhand.
    - From "Saturday pickup rush": "Half my calls are 'is it ready yet'" (Dana, ~00:14:00)

## Stories

### Saturday pickup rush

*A busy Saturday at the counter, where finding out whether a bike was ready took a walk
to the workshop each time.*

1. Four customers were waiting at the counter at once.
   - "I had four people at the counter" (Dana, ~00:12:00)
2. For each one, Dana walked back to the workshop to read the repair tag.
   - "I'm running back there to look at tags" (Dana, ~00:12:00)
```

## 5. Check every quote

Before you show anything, check every quote in the snapshot against the saved transcript:

```bash
python3 ~/.claude/skills/process-customer-interview/check_quotes.py \
  /tmp/process-customer-interview/<slug>/transcript.md <snapshot file>
```

It finds each quote followed by a timestamp citation, such as `"the words" (~00:14:10)` or
`"the words" (Dana, ~00:14:10)`, and confirms the words are in the transcript under that
time marker. It names each quote that isn't in the transcript, which is a paraphrase: find
the real words and fix it, or drop the quote marks. It names each quote found under a
different marker: fix the timestamp. A quote of four or more words with no timestamp fails, since it is
almost always speech. Shorter untimed quotes are listed: names of buttons, lists, or stores
are fine there; give any quote of speech its timestamp. Run it
until it prints `OK`, and again after any later edit that adds a quote. Check the speaker
of each quote by eye.

Transcription errors stay as they are, with a correction in brackets only when the meaning
depends on it: "the [Shimano] shifter". The script skips bracketed text when it compares.

## 6. Tidy the prose

Load the `unslop` skill and apply it to everything you wrote: plain English, no em dashes,
no metaphors where a literal word works. Leave quotes exactly as spoken.

## 7. Review what the snapshot covers

Every part of the transcript ends up either in the snapshot or left out on purpose, and the
user confirms which. The transcript text goes only in these cards, never in the snapshot,
and there is no separate ledger file.

Check `bb impromptu-ui help >/dev/null 2>&1` first. If it fails, list the stretches you
labelled Needs a decision in chat, with their time range and a one-line gist, ask which to add,
and skip to step 9 once the user answers.

**Split the transcript into stretches.** Use the time markers when it has them: one stretch
per marker, from that marker to the line before the next one. Without time markers, start
a new stretch every 10 to 20 speaker turns, or wherever the topic changes. Split any
stretch longer than 15,000 characters. Note each stretch's first and last line numbers in
`transcript.md` (`grep -n` finds the markers). Together the stretches run from the first
line to the last, with none skipped.

**Label each stretch** with one of three labels:

- **Covered.** Everything worth keeping in it is in the snapshot. Name what it backs:
  "Quick facts", "Story: Saturday pickup rush", "Opportunity: They can't tell which bikes are
  ready".
- **Left out.** Nothing in it belongs in the snapshot. Give the reason: small talk, setting
  up the call, the interviewer explaining the product, a repeat of an earlier stretch.
- **Needs a decision.** It has at least one point the snapshot doesn't have yet, even if
  other parts of it are used. Decide where you would put each such point, so the user can
  accept your suggestion instead of working it out.

**Write the view** to `/tmp/process-customer-interview/<slug>/coverage.json`. Its `title`
is "Transcript coverage: <name>, <date>". Its `summary` says in plain words what the user is
doing: "Each card is a stretch of the transcript. Cards under Needs a decision have
something the snapshot doesn't include yet: accept the suggestion, change it in the note,
or leave it out. Cards under Left out were skipped on purpose: confirm or add them." Then
link the snapshot file. One item per stretch:

- `id`: `stretch-<first line>-<last line>`, such as `stretch-41-77`.
- `title`: what the stretch is about, then the time range: "Saturday pickup rush,
  00:10:02 to 00:15:40".
- `summary`: Markdown, in this order. The first line shows on the card's row, so it states
  the decision, not the label.
  1. For Needs a decision: `**Not in the snapshot yet:**` and each missing point, with a
     short verbatim quote. Then `**Where it would go:**` and the exact place: the
     section, and the entry or story step it goes under or after ("Quick facts, after the
     line on stores"). The text itself goes in the card's `draft`, not here. Then, if parts
     are used,
     `**Already in the snapshot:**` and where.
     For Left out: `**Left out because:**` and the reason.
     For Covered: `**In the snapshot:**` and where.
  2. A line with `---`, then `**Transcript**`.
  3. The stretch's lines from `transcript.md`, copied exactly. Markdown joins lines
     separated by a single newline into one paragraph, so put a blank line between every
     speaker turn and bold each speaker's name.

  ```
  **Not in the snapshot yet:** the weekday repair load ("weekdays it's maybe ten bikes" (~00:21:00)).

  **Where it would go:** Quick facts, after the line on opening hours.

  **Already in the snapshot:** Story 1 uses the Saturday pickup rush.

  ---

  **Transcript**

  **Dana:** Weekdays it's maybe ten bikes.

  **Interviewer:** And Saturdays?

  **Dana:** Saturdays I lose count.
  ```
- Sections in this order, leaving out empty ones: "Needs a decision", "Left out", "Covered".
- Covered items get `"status": { "label": "Covered", "tone": "success", "complete": true }`
  and no buttons, so they need no click.
- Needs a decision items get `"status": { "label": "Needs a decision", "tone": "warning" }`,
  a `draft` with `draftFormat: markdown` and `draftLabel: "Text to add"` holding the exact
  Markdown that would go into the snapshot, quote lines and timestamps included, written
  as it will appear there, and
  `"note": { "placeholder": "Or say what to change, such as put it under Story 2" }`.
  When the addition extends an existing entry instead of adding a new one, the draft holds
  the whole entry as it would read after the change, and the Where it would go line says
  which entry it replaces. The user reads and edits the text itself rather than a sentence
  describing it:

  ```
  - About ten repairs a weekday, most of them on Saturday.
    - "Weekdays it's maybe ten bikes" (Dana, ~00:21:00)
  ```

  Their buttons say what each one does to the snapshot:
  - **Add to <section>** (primary), such as "Add to Quick facts": sends "Stretch <id>
    (<time range>): add this to the <name> snapshot where the card says: {draft} {note}"
  - **Leave it out**: sends "Stretch <id> (<time range>): leave it out of the <name>
    snapshot. {note}"
- Left out items get `"status": { "label": "Left out" }`, a badge with the reason in two or
  three words ("Small talk"), and
  `"note": { "placeholder": "Where it should go, if you add it" }`. Their buttons:
  - **Agree, leave it out** (primary): sends "Stretch <id> (<time range>): leave it out of
    the <name> snapshot."
  - **Add it after all**: sends "Stretch <id> (<time range>): add it to the <name>
    snapshot: {note}"

**Check the coverage** before publishing:

```bash
python3 ~/.claude/skills/process-customer-interview/check_coverage.py \
  /tmp/process-customer-interview/<slug>/transcript.md \
  /tmp/process-customer-interview/<slug>/coverage.json
```

It names any lines no stretch holds, any overlap, any line missing from a stretch's
summary, and any summary over the 20,000-character limit. Fix each one and run it again
until it prints `OK`. Then publish under its own key:

```bash
bb impromptu-ui publish --file /tmp/process-customer-interview/<slug>/coverage.json --key coverage-<slug>
```

**When the user presses a button,** do what it asks. For an add, make the suggested change, or the change
the note asks for, check any new quote as in step 5, and apply `unslop` to the new text. Then
publish the view again under `coverage-<slug>`, with that item's status complete: "Left out"
or "Added to <section>". The text you add may differ from the card's draft once you
check it against the transcript, such as dropping words the interviewer said rather than
the person. When it does, replace the Where it would go line in the card's summary with
`**Added:**` and the exact text now in the snapshot, so the card matches the file. Either
way, change the card's first line from `**Not in the snapshot yet:**` to
`**Was not in the snapshot:**`, since it is no longer true. Keep every item in the file. The coverage review is done when
`bb impromptu-ui state --key coverage-<slug>` shows no open items.

## 8. Offer the actions as cards

Publish the action cards right after the coverage view, without waiting for the coverage
review to finish, so the user can work on both. When a stretch added during the coverage
review turns up a new action, add a card for it and publish the view again. Run this step only when `bb impromptu-ui help >/dev/null 2>&1` succeeds.
Otherwise, list the actions at the end of your chat reply.

Pull the actions the interview suggests from the snapshot: issues to file, ideas or requirements to
record, research to do, and features to consider. Publish one card per action, following the `bb-global-skills:impromptu-ui` skill and
`bb impromptu-ui schema`. Write the view to `/tmp/process-customer-interview/<slug>/actions.json`
and publish it under the key `actions-<slug>`, a different key from the coverage view.

- Sections by kind, in this order, leaving out empty ones: "Issues to file",
  "Research", "Ideas and requirements", "Features to consider".
- Each card's `title` is the action itself. The first line of its `summary` says why,
  followed by the supporting quote with speaker and timestamp and a link to the snapshot
  file by absolute path. Set `url` to the transcript source when it is a web link.
- Put the text that would be saved (the to-do, the requirement) in `draft`,
  so the user can edit it before pressing a button.
- Give each card one primary button that does the obvious next step, as a `message` button
  whose `text` names the interview and the action. Examples: "Add to Todoist" for a to-do,
  "Record in <file>" when the target folder has a place for ideas or requirements,
  "Draft an issue" for a feature. For research, offer a `thread` button whose prompt
  stands alone and ends with a `Goal:` line and a `Done is:` list. Give every card a
  Revise button with a `note`.
- Ids are stable: `issue-1`, `research-1`, `idea-1`, `feature-1`.

**Issues to file.** When the person ran into problems with the product during the call,
such as a bug, a confusing screen, or something that didn't respond, offer one card per
problem. Look in the target folder's repository for where issues go (its `AGENTS.md`,
`CLAUDE.md`, or `README.md`). If none says, ask the user which repository before
publishing these cards.

Before drafting, list the repository's open issues (`gh issue list --repo <repo> --state open
--limit 200`). When a problem is already filed, the card offers a comment on that issue
instead of a new one, with **Comment on issue** as its primary button. When an open issue
is related but different, link it in the draft. Merge problems that likely share a cause,
such as several screens that stop responding, into one card that lists each symptom.
Merge before the user acts on any card when you can. When merging later, keep the id of
the card the user acted on, and never reuse a dropped id for a different problem, since a
card's id is what carries the user's decision. Write
the issues from what the person saw and did. Don't look up the code for each one: that's
the work of whoever picks the issue up, and the `draft-issue-description` steps for
permalinks and callers don't apply here. A problem from a stretch still open in the
coverage review gets a card anyway; say in its summary which stretch it comes from.

Also list the open milestones (`gh api 'repos/<owner>/<repo>/milestones?state=open'`, reading
each one's title and description; when a description is empty, judge the milestone by the
issues already in it) and who can be assigned
(`gh api repos/<owner>/<repo>/assignees --jq '.[].login'`). Suggest a milestone for each
issue, the one whose goal the problem blocks or belongs to, and an assignee when the
repository's instructions or recent issues in that milestone make one clear. Leave either
out when nothing fits rather than guess.

Each card:

- `title`: the problem, as an issue title.
- `summary`: what happened on the call and when, with the supporting quote and timestamp,
  for the user's eyes only.
- `draft` (`draftFormat: markdown`): the issue body, following the `draft-issue-description`
  skill and the user's rules for issues. Describe the problem and how to reproduce it, and
  quote what the person said when it shows the problem, with its timestamp. Follow the
  repository's instructions if they limit what interview content may go in an issue.
  Check the draft's quotes with `check_quotes.py --timed-only`, since an issue often
  quotes the app's own text without a timestamp.
- `note` with the placeholder "What to change in the issue, milestone, or assignee".
- Badges with the suggested milestone and assignee, and a line in the `summary` saying
  why that milestone.
- Two buttons: **Create issue** (primary), whose text asks you to file `{draft}` with the
  card's title in the named repository, with the suggested milestone and assignee unless
  `{note}` changes them, and **Revise** (`repeat: true`), whose text asks you
  to revise the draft as `{note}` says. After a revision, publish the card again with the
  new draft. After filing, publish it complete with the issue's link as its `url`.

When a button sends you work, do it, then publish the view again under the same key with
that card's `status` marked complete. Keep handled cards in the file.

## 9. Report

After publishing the coverage view, link the snapshot file by its absolute path in chat,
name the person and date in one line, and say how many stretches need a decision. After
publishing the action cards, say how many there are. Don't repeat the snapshot or the
transcript in chat.

## Common mistakes

| Mistake | Instead |
|---|---|
| Quoting Gemini's notes as what the person said | Quote only the transcript tab; notes are a summary |
| Pasting long stretches of transcript into the snapshot | Link to the source; quote only the lines that back a point |
| "Wants a dashboard" as an opportunity | Ask why they want it and write the need it serves; put the request in Insights |
| Treating "I would use that" as evidence of a need | Record it in Insights as speculation |
| An opportunity or insight with no quote under it | Find the quote, or drop the point |
| Tidying a quote's grammar | Quote exactly; correct a misheard word in brackets only when needed |
| Writing to drafts when the user named a folder | Use the named folder and follow its README |
| A link to the Doc without the tab | Include `?tab=` for the transcript tab |
| Publishing the coverage view without running the check | Run `check_coverage.py` until it prints `OK` |
| Covering the transcript by pasting it into the snapshot | The transcript text goes only in the coverage cards |
| Publishing action cards while stretches are still open | Wait until the coverage view has no open items |
