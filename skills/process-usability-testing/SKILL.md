---
name: process-usability-testing
description: Use when the user shares a session where someone used the product, such as a usability test, a screencast they recorded while trying it, or a call where they shared their screen, and wants it written up as a usability test or session snapshot kept with the customer interviews, with the problems they ran into, what worked, and issues to file. For a discovery conversation where nobody used the product, use process-customer-interview. For a recording that only needs to become a feedback list or issues, with no session write-up, use screencast-feedback.
argument-hint: <screen recording, Google Doc URL, file path, or pasted transcript> [target folder or file]
---

# Process a usability test

Turn one session where someone used the product into a usability test snapshot: who
they are, what they set out to do, what they did step by step, the problems they ran
into, and what worked. The snapshot goes with the customer interviews, marked as a
usability test, so that weeks later anyone can recall the session and compare it with
others.

A usability test differs from a customer interview in what counts as evidence. In an
interview, the evidence is the stories the person tells about the past. In a usability
test, the evidence is what they did on screen and what they said while doing it. Each
problem in the snapshot points to the moment it happened.

The `process-customer-interview` skill covers the rest of the method: verbatim quotes,
links to the transcript instead of copies of it, the quote check, and the coverage
review. This skill follows those steps and says only where a usability test differs.
Read `~/.claude/skills/process-customer-interview/SKILL.md` before you start.

A session can be both: an interview, then the person trying the product. Write one
snapshot for the whole session. `process-customer-interview` writes the interview part
and this skill writes the part where they used the product, in the same file.

## 1. Get the session

**A screen recording** (.mp4, .mov, .webm). Look for an earlier `screencast-feedback`
run first: a `~/projects/drafts/screencast-feedback-<video name>/` folder with a
`feedback.json`. If there is none, run the `screencast-feedback` skill in full before
you write anything here. It extracts the transcript and screenshots, writes the
feedback report, pins each item to its screen in `annotated-screenshots.html`, and publishes one card
per problem for filing issues. Don't extract frames or transcribe audio here. If its
folder has `report.html` but no `annotated-screenshots.html`, from a run before the page existed, run
that skill's step 4 on its `feedback.json` now, so the session gets the page too.

**A session made of several recordings**, such as one stopped and restarted partway,
gets one `feedback.json` and one `annotated-screenshots.html`, not one per recording. Follow "Several
recordings" in `screencast-feedback`'s step 4: extract each recording, then write one
`feedback.json` for the session in its own folder, with each recording's frames folder
and start time in `recordings`, and every time on the combined timeline. Use the same
combined times in the snapshot and its transcript, as below.

Then convert its transcript into one with a bare `mm:ss` line before every phrase,
which the quote and coverage checks both read as time markers:

```bash
mkdir -p /tmp/process-usability-testing/<slug>
sed -E 's/^\[([0-9]+:[0-9]{2})\.[0-9]\] /\1\n/' \
  ~/projects/drafts/screencast-feedback-<video name>/transcript.txt \
  > /tmp/process-usability-testing/<slug>/transcript.md
```

For a session of several recordings, convert each transcript the same way, then shift
each later one's markers by its start time in seconds (52:10 is 3130) and append it:

```bash
awk -v off=3130 '/^[0-9]+:[0-9]{2}$/ { split($0, a, ":"); t = a[1] * 60 + a[2] + off;
  printf "%02d:%02d\n", int(t / 60), t % 60; next } { print }' \
  /tmp/process-usability-testing/<slug>/transcript-2.md \
  >> /tmp/process-usability-testing/<slug>/transcript.md
```

Read `timeline.md`, `feedback.json`, and the screenshots. The feedback items are the
starting list of problems. The timeline shows what the person did between them.

**What the earlier run filed.** Each item's `outcome` in `feedback.json` says whether
it was filed, commented on an existing issue, dropped, or merged, with the issue or
comment URL. An item with no `outcome` still has an open card. A `feedback.json` from
before `outcome` existed doesn't say. Then read the thread that ran
`screencast-feedback`, with `bb thread log <thread id> --all`, since the log stops at
the last 20 turns without `--all`. Look for the issue and comment URLs it posted and
the cards the user dropped. `bb impromptu-ui state` reads only the current thread's
views, so it can't show that thread's cards.

**A call transcript** where the person shared their screen, such as a Google Meet
transcript, with no recording to hand. Fetch or save it as in step 1 of
`process-customer-interview`, into `/tmp/process-usability-testing/<slug>/transcript.md`.
Without screenshots, what was on screen comes only from what was said. Say so in The
session, and write each problem from what the person described.

**Link only what will last.** The snapshot never links a local file: not the
recording on the Desktop, the `~/projects/drafts/` output folder, its frames,
`transcript.txt`, `report.html`, or `annotated-screenshots.html`. Those get moved or deleted. A call transcript in a
Google Doc already lasts, so link it as in `process-customer-interview`. For a
recording, first check whether it is already in Google Drive, using the `gws-cli`
skill:

```bash
gws drive files list --params '{"q": "name = '\''<file name>'\'' and trashed = false", "fields": "files(id,name,webViewLink)"}'
```

If it is there, link its `webViewLink`. If not, offer to upload it. Uploading puts the
recording, which can show private data, into the user's Drive, so ask first. When
`bb impromptu-ui help` succeeds, publish one card under the key `upload-<slug>`. Its
title is "Upload the recording to Google Drive?". Its summary names each file and its
size: the recording, plus `feedback.md` when it is worth keeping beside it.
`report.html` loads its screenshots from the folder around it, so it doesn't work on
its own in Drive. Leave it off. The card's `actions`:

- **Upload to Drive** (primary): a `message` asking you to upload the files listed,
  into the folder named in `{note}` or the top of My Drive, and link the recording's
  Drive copy in the snapshot's **Source** line.
- **Don't upload**: a `message` asking you to name the source in plain text instead.

The card's `note` has the placeholder "Drive folder to upload into, if not the top of
My Drive". Without Impromptu UI, ask in chat. To upload, run from the file's folder:

```bash
gws drive files create --json '{"name": "<file name>"}' --upload "<file name>" --params '{"fields": "id,webViewLink"}'
```

When the user declines, the **Source** line names the recording in plain text, such
as "Screen recording, <date>, <length>, kept by the user", with no link.

## 2. Decide where the snapshot goes

Usability tests go in the same folder as customer interviews, not a separate one.

1. If the user or the calling context names a file path, write there.
2. If it names a folder, or the target repository has a folder for interviews or
   sessions, use that folder. Find it in the repository's `AGENTS.md`, `CLAUDE.md`, or
   `README.md`, or by looking for an existing interview snapshot. Follow the folder's
   `README.md` for the filename and header. Its rules win over this skill's template
   where they differ.
3. Otherwise write to `~/projects/drafts/usability-test-YYYY-MM-DD-<name>.md`.

Mark the snapshot as a usability test in its title and in a **Type** line under The
session, so it can be told apart from an interview in the same folder, even where the
filename has to follow the interview pattern. Use the session's date, not today's. If
the file already exists, read it first and ask before replacing it.

When running in bb (`$BB_THREAD_ID` is set), name the thread once you know who it was
and when: `bb thread update --self --title "Usability test: <name>, <YYYY-MM-DD>"`.

## 3. Read the whole session

Read the transcript, and the timeline if there is one, end to end before writing.
Work out:

- Who the person is, who else is there, and whether anyone was guiding them. A
  facilitator's prompts ("try adding a recipe") explain why the person did something,
  and their explanations of the product are not the person's words.
- What the person set out to do. It can be a task the facilitator gave, or a real job
  of their own, such as planning this week's meals.
- Which device, browser, and account they used, when the screen or transcript shows it.
- Each place they got stuck, were confused, or saw something wrong, and what they did
  next. A workaround or a retry shows how much the problem cost them.
- What they praised or did without trouble.
- What they said about their own life along the way, such as how they usually plan or
  shop. That goes in Insights, with the rules from `process-customer-interview`.
- Each stretch where they were off task, with when it started and ended. See below.

### Mark what was off task

A session recorded at home or at work picks up things that have nothing to do with the
product. Mark each one as off task, so it isn't read as part of how they used the
product:

- **Screens outside the product**, such as replying in Messages, checking email, or a
  store's site for something other than the task, such as a holiday gift in the
  Walmart cart while the task is this week's groceries.
- **Time away from the screen**, such as helping a child cook or answering the door.
  The screen sits still or shows the product untouched, and the transcript shows them
  talking to someone else or nothing at all.

Judge by what they were doing, not which app was open. A store's cart they opened to
check an order the product sent there is on task. The same cart opened for an
unrelated purchase is off task. When you can't tell, call it on task and say why in
the Walkthrough entry.

Note each stretch's start and end time and a few plain words on what it was, such as
"Replied to a message" or "Away, helping her son cook". Leave out what the screen or
the conversation showed: who the message was to, what it said, or what was in the
cart. That is private, and it isn't evidence about the product. The same goes for
screenshots and quotes: none from an off-task stretch.

The transcript is approximate, more so for a screencast-feedback transcript than for Meet. Use the screenshots
to work out what a misheard word was, but quote the transcript as it is, with a
correction in brackets only when the meaning depends on it.

## 4. Write the snapshot

The snapshot opens with its title and a memorable quote, then has three sections:
Background, Walkthrough, and Findings. Background holds three subsections: The
session, Session data, and About <name>. Findings holds up to four subsections, in this order: Problems, What worked, Insights, and
Opportunities. Insights and Opportunities are for what the person said about their life
outside the product. Leave out a subsection with nothing in it.

```markdown
# <Name>, <YYYY-MM-DD>, usability test

> "<Memorable quote>"
> <Speaker>, ~<timestamp>

## Background

### The session

- **Who.** <Name>, <one line on who they are, from what the session shows or the user
  tells you>
- **When.** <Date>, <length>
- **Type.** Usability test, <how it was recorded and who was there: a screencast with
  <facilitator> beside them, a screencast they recorded alone, a screen share on a
  call>, on <device and browser>
- **Task.** <What they set out to do>
- **Outcome.** <Whether they finished it, and what stopped them if not>
- **Facilitator.** <Name, or "None">
- **Source.** [<recording or Doc title>](<Drive or Doc URL>), or the recording named in
  plain text when it isn't uploaded

### Session data

- **Length.** <minutes>, from the recording
- **Time on task.** <N> of <M> minutes; <N> minutes off task across <N> stretches
  (<what they were, such as "Messages, another Walmart order, helping her son cook">)
- **Pageviews.** <N> across <N> screens, from <analytics tool>, <time window>:
  <screen> <count>, <screen> <count>
- **Key events.** <event> <count>, <event> <count>, from <analytics tool>
- **Clicks.** Not recorded (<reason, such as "autocapture is off in PostHog">)

### About <name>

- <Context that helps compare sessions: how they usually do the task, what tools they
  use, how long they have used the product.>

## Walkthrough

![<Name>'s session: which screen they were on, minute by minute](images/<YYYY-MM-DD>-<name>-session.png)

*<One sentence: what they did in the session, start to finish.>*

- **<mm:ss>** <What they did at that moment>
  - "<verbatim quote>" (~<timestamp>)
- **<mm:ss>** <What they did next>
- **<mm:ss> to <mm:ss>** Off task: <a few words, such as "away, helping her son cook">

## Findings

### Problems

- <What went wrong, in one plain sentence about what they saw and did, not about the
  cause in the code.> [<Issue title (#N)>](<issue URL>) (Diagram: <marker numbers,
  such as 4, 11>)
  - "<verbatim quote>" (<Speaker>, ~<timestamp>)

  ![<What the screenshot shows>](images/<YYYY-MM-DD>-<name>-<mm>m<ss>s.jpg)
  - Related: [<Issue title (#N)>](<issue URL>)

### What worked

- <What they praised or did without trouble, so nobody changes it by accident.>
  - "<verbatim quote>" (<Speaker>, ~<timestamp>)

### Insights

- <As in process-customer-interview's Insights.>

### Opportunities

- <As in process-customer-interview's Opportunities.>
```

How to fill each part:

- **The session.** The lines that say who, when, how it was recorded, the task, the
  outcome, the facilitator, and the source. The **Type** line marks it as a usability
  test.
- **Session data.** Counts that help compare sessions, each with where it came from.
  Report only what the source records, and leave out or mark "Not recorded" anything
  it doesn't. Never estimate a count. Write it for a reader: minutes rather than
  seconds, screen names rather than raw routes when the name is clearer, and "from the
  recording" or "from PostHog" rather than file or field names. Give the reason a
  count isn't recorded, such as "Not recorded (autocapture is off in PostHog)".
  - A screencast's `manifest.json` gives the length (`duration`, in seconds), the
    number of screenshots (`frames`), and the number of transcript phrases
    (`segments`). Its `screen_changes` counts every visual change on screen, including
    scrolling and typing, so don't report it as screens visited.
  - Product analytics come first when the product sends them, such as PostHog. Look in
    the target repository's instructions for which tool it uses, and use that tool's
    skill or MCP server, such as the `posthog` MCP. Find the person by their email,
    then their events within the session's time window: the recording's start time,
    from its file name or the user, plus its `duration`. Report pageviews, distinct
    routes with a count for each, and the product's key events, such as recipes added
    or items checked off. Cite the tool as the source ("from PostHog"), and say the
    window matches the recording. Clicks can still be missing, for example when
    autocapture is off, so write "Not recorded" rather than count events as clicks.
    Routes can be stored as templates, such as `/recipes/[id]`, so counts of distinct
    items, such as how many recipes they opened, still come from the screenshots.
  - Without analytics, count distinct screens visited from the screenshots or the
    Walkthrough, and label the number "counted from the screenshots". For a
    recording of a browser, reading each frame's address bar is faster than looking
    at every frame. On 1568px-wide frames of a Chrome window, this crop reads the URL:

    ```bash
    for f in <out>/frames/*.jpg; do
      magick "$f" -crop 700x34+215+150 -colorspace gray -resize 400% -threshold 60% png:- |
        tesseract - - --psm 7 2>/dev/null
    done | sort | uniq -c
    ```

    Count screens by route: `/recipes/<id>` is one screen whatever the id, and a query
    string such as `?week=` doesn't make a new one. Pages on other sites, such as a
    recipe page the person imported from, count separately. Measure the address bar's position on
    one frame first when the width or browser differs, and check the result against a few screenshots, since OCR misreads some
    characters.
  - Clicks, taps, and time on each screen aren't recorded by `screencast-feedback`.
    Unless analytics record them, write "Not recorded" for clicks rather than leave a
    reader to guess.
  - A call transcript gives the length only, from its first and last time markers.
  - **Time on task** adds up the off-task stretches from step 3 and subtracts them
    from the length. Round to the minute. Leave the line out when nothing was off task.
    Analytics counts stay as the tool reports them, since the product keeps sending
    events while the person is away, but a count that comes from the screenshots
    leaves out off-task screens.
- **Walkthrough.** What they were doing minute to minute: one entry per action, in
  order, each led by the time it started in bold, then what they did in plain words.
  Put a quote under an entry when they said something that shows it, with its
  timestamp. An entry with no quote is fine here, since the screen shows what they did.
  When an entry is where a problem happened, say so in a few words, rather than
  repeating the problem. Each off-task stretch gets one entry with its start and end
  time, starting "Off task:", in the few words from step 3. When they come back,
  say where they picked up, such as "Back on the cart".
- **Problems.** One entry per problem, merged and split the way `screencast-feedback`
  merges and splits its items. Order them by how much each one got in the way:
  1. Anything that stopped them from finishing.
  2. Anything that confused or slowed them.
  3. Things they wished the product did, such as dragging a meal to another night.
     Write each as what they wanted to do and couldn't.
  4. Visual problems.
  5. Questions they couldn't answer.

  Each one carries the quote that shows it. Nothing that happened off task is a
  problem, even a slow store site, since it says nothing about the product. A
  problem the interruption caused in the product is one, such as losing their place
  in a list after switching back. Problems you noticed that the person didn't
  mention stay out of Problems. They are in the feedback report's "Also on screen" list.
- **Issue links.** Put the link after the problem's sentence once an issue is filed
  for it, or the existing issue its comment went on. A problem whose card is still open
  gets no link yet. Add the link when its card is filed, as in step 8. When an open
  issue covers similar ground but not this problem, such as one named in an item's
  Check line in `feedback.md`, or one you found in the repository's issue list, add it
  under the quotes as a `Related:` sub-bullet.
- **Problems the facilitator raised.** When the facilitator points out a problem the
  person didn't run into or remark on, keep it only if the person reacts to it or it
  already has a card. Start the problem with "Raised by <facilitator>:" and quote the
  facilitator, with their name in the citation.
- **Speakers.** Transcripts from screencast-feedback have no speaker labels. Tell who spoke from what
  was said and what was on screen. The facilitator asks
  questions, explains the product, and refers to the person by name. The person reads
  the screen aloud and reacts to what they did. Name the speaker in a citation only
  when the content makes it clear, and cite the time alone otherwise. A quote you can't
  attribute to the person doesn't back a problem by itself. The quote check doesn't
  check speakers, so check them by eye.
- **Timestamps.** Screencast transcripts give times as `mm:ss`. Cite the time the quote
  starts, such as `~14:07`. Meet transcripts use the nearest marker before the quote, as
  in `process-customer-interview`.
- **Screenshots.** At most five per session, each under the problem it shows, and
  only for a problem where a picture explains what words can't, such as a confusing
  layout or text in the wrong place. A problem about a missing step or a slow flow
  gets none.
  - **Crop** each one to the app window's page area on all four sides: no browser
    tabs, address bar, or bookmarks, and none of the desktop around the window, such
    as the macOS menu bar, the Dock, or an email in another window. Follow "Crop
    screenshots before they go into an issue or pull request" in the
    `screencast-feedback` skill, which measures the crop once per recording, and save
    the crop to `images/` instead of the drafts folder.
  - **Reuse an issue's crop** when the problem was filed with one, but only if it is
    cropped on all four sides. An older crop that cut only the top still shows the
    menu bar and the Dock, so crop the original frame again instead.
  - **Keep them small:** JPEG at quality 80 to 85, at the cropped size, under about
    100 KB each. The crop step's command already sets the quality.
  - **Save** them in the same `images/` folder as the session diagram, named
    `<YYYY-MM-DD>-<name>-<mm>m<ss>s.jpg` after the moment they show. Embed each by its
    path relative to the snapshot, with alt text that says what it shows.
  - Never link a frame in the `screencast-feedback` output folder, which doesn't last.

### Draw the session diagram

Under the Walkthrough heading goes a diagram of where the person went and when. It
has one row per screen and a stepped line that moves between rows at the minute they
navigated, with minutes from the start of the recording along the bottom. Boxes along
the top name the phases of the session, such as "Picking 4 meals" or "Cart". Red
numbered markers sit where each problem happened, numbered 1, 2, 3 in time order from
left to right.
Short callouts under the axis give a stat about a phase. A numbered legend lists each
problem's time, the problem in one line, and its verbatim quote.

Load the `draw-tldraw-diagram` skill and follow it for rendering and checking the PNG.
Build its spec with this skill's `session_diagram.mjs`, from a session spec whose shape
is in the script's header comment:

```bash
node ~/.claude/skills/process-usability-testing/session_diagram.mjs \
  /tmp/process-usability-testing/<slug>/session.json > /tmp/<YYYY-MM-DD>-<name>-session.json
node ~/.claude/skills/draw-tldraw-diagram/render.mjs /tmp/<YYYY-MM-DD>-<name>-session.json \
  --out <snapshot folder>/images/<YYYY-MM-DD>-<name>-session.png
```

Fill the session spec this way:

- **Trace.** Use the analytics pageviews when the product sends them, as in Session
  data. Subtract the recording's start time from each event's time, and map each route
  to a lane. Without analytics, use the Walkthrough's times and screens. The trace is
  blue and solid.
- **Off task.** One muted lane named "Off task" at the bottom, with each off-task
  stretch as an `extra` path that drops to it and comes back, so the grey dashed line
  shows when they left and for how long. Add a grey phase box named "Off task" over
  each stretch. Phases and stats never count off-task time as part of a task, so
  "Picking 4 meals" that ran 0:20 to 14:00 with 4 minutes away is "10 minutes" in its
  stat.
- **Extra.** Screens seen only in the recording, such as another app or a store's own
  site, go in `extra`, which draws grey dashed lines. Mark their lanes `muted`. Say in
  the subtitle where the blue and grey lines come from.
- **Lanes.** One per screen the person used, in the order of the product's flow, not
  of first visit. Merge rarely used screens into one lane, such as "Friends, Spending".
  Keep to about 12.
- **Phases.** Take them from the Walkthrough, where the person moved to a new task.
- **Markers.** One for each moment a problem happened, with the time and the lane they
  were on. A problem that happened more than once can have several markers. Number
  the markers 1, 2, 3 in time order, which the script checks. The legend lists them in
  that order. Problems stays ordered by severity, and each problem ends its own line
  with its marker numbers, such as "(Diagram: 4, 11)". Copy each
  legend quote from the snapshot, which the quote check already covered, rather than
  retyping it. Nudge a marker sideways when two overlap.
- **Stats.** One or two, only for numbers the data supports, such as "102 screens in
  13 minutes", with the phase they describe.

Save the PNG and `.tldr` in an `images/` folder beside the snapshot file, such as
`customer-interviews/images/`, unless the folder's README says otherwise. The `.tldr`
stays beside the PNG so the diagram can be edited by hand. Once it exists, re-render
from it, as `draw-tldraw-diagram` says. Embed the PNG by its path relative to the
snapshot.

Keep the PNG small. The render is about 5000 pixels wide and a few megabytes, so after
every render, including one from the `.tldr`, resize it to 2400 pixels wide with 64
colors, which brings it under about 400 KB:

```bash
magick <name>.png -resize 2400x -colors 64 <name>.png
```

Then open the PNG and check that the smallest text, such as the legend's quotes, is
still legible. Keep the `.tldr` as it is.

### A session that is an interview, then a usability test

Write one snapshot. The interview part comes first, since the test usually follows the
interview, then the test part:

```markdown
# <Name>, <YYYY-MM-DD>, interview and usability test

> "<Memorable quote>"
> <Speaker>, ~<timestamp>

<The interview part, exactly as process-customer-interview writes it: the header lines,
Quick facts, Insights, Opportunities, and Stories. Its Type line says
"Interview, then a usability test from ~<timestamp>".>

## Usability test

- **Task.** <What they set out to do>
- **Outcome.** <Whether they finished it, and what stopped them if not>
- **Facilitator.** <Name>

### Session data

<For the test part only, as above.>

## Walkthrough

<The test part only, with the session diagram, as above.>

## Findings

### Problems

### What worked
```

Who, When, and Source are already in the interview's header, so the Usability test
section leaves them out. What the person said during the test about their own life
goes into the interview's Insights and Opportunities, not a second copy under
Findings. Keep working in `/tmp/process-customer-interview/<slug>/`, and run one quote
check, one coverage review, and one actions view for the whole session.

## 5. Check every quote

Run the quote check from `process-customer-interview` until it prints `OK`. For a
transcript converted from a screencast, add `--nearest`, so a quote can cite the time
it starts and run on across the following phrases:

```bash
python3 ~/.claude/skills/process-customer-interview/check_quotes.py --nearest \
  /tmp/process-usability-testing/<slug>/transcript.md <snapshot file>
```

Leave out `--nearest` for a Meet transcript.

## 6. Tidy the prose

Load the `unslop` skill and apply it to everything you wrote. Leave quotes exactly as
spoken.

## 7. Review what the snapshot covers

Follow step 7 of `process-customer-interview`, with
`/tmp/process-usability-testing/<slug>/` as the working folder, `check_coverage.py`
from that skill, and the key `coverage-<slug>`. Three differences:

- **Stretches.** A converted screencast transcript has a marker on every phrase, which
  is too fine. Start a new stretch at the marker where the person moves to a new task or
  screen, about every two to five minutes.
- **Transcript lines in the cards.** Copy every line of the stretch, time markers
  included, with a blank line between lines. A screencast-feedback transcript has no speaker names
  to bold, so don't add them.
- **Labels.** A stretch is Covered when the snapshot has its problems and its
  Walkthrough entries. Name what it backs: "Problem: The plan's week starts on Sunday",
  "Walkthrough, 03:12 to 05:40". A stretch that is all off task is Covered by its
  Walkthrough entry: "Off task, 12:10 to 15:30".

## 8. Offer the actions as cards

When `screencast-feedback` ran for this session, its cards are the issue cards. Don't
publish a second set. Link each problem to the issue filed from its card, as step 1's
outcomes show. When that skill ran in another thread, its view stays in that thread:
`bb impromptu-ui publish` shows a view only in the thread that runs it, so you can't add
to that view or republish it from here. A problem with no card there, such as one added
during the coverage review, gets an issue card in this thread, in the format below.
When a card in the other thread is filed after the snapshot is written, its `outcome`
appears in `feedback.json`. Add the link to the problem when the user asks you to
update the snapshot.

Otherwise, publish the cards described below under the key `actions-<slug>`, following
the `bb-global-skills:impromptu-ui` skill and `bb impromptu-ui schema`. Write the view to
`/tmp/process-usability-testing/<slug>/actions.json`. Publish them right after the
coverage view, without waiting for the coverage review to finish. Run this step only when
`bb impromptu-ui help >/dev/null 2>&1` succeeds. Otherwise, list the issues at the end of
your chat reply. Research, ideas, and features from what the person said about their own
life go in the same view, with the cards from step 8 of `process-customer-interview`.

**Issues to file.** Offer one card per problem. Look in the target folder's repository
for where issues go (its `AGENTS.md`, `CLAUDE.md`, or `README.md`). If none says, ask the
user which repository before publishing these cards.

Before drafting, list the repository's open issues (`gh issue list --repo <repo> --state open
--limit 200`). When a problem is already filed, the card offers a comment on that issue
instead of a new one, with **Comment on issue** as its primary button. Its `summary` opens
with that issue as a Markdown link with its full title and number, read from `gh issue
view`, such as "On [Import fails with no recipe found (#123)](https://github.com/<owner>/<repo>/issues/123):",
so the user can open the issue from the card's text before deciding. When an open issue
is related but different, link it in the draft. Merge problems that likely share a cause,
such as several screens that stop responding, into one card that lists each symptom.
Merge before the user acts on any card when you can. When merging later, keep the id of
the card the user acted on, and never reuse a dropped id for a different problem, since a
card's id is what carries the user's decision. Write the issues from what the person saw
and did. Don't look up the code for each one: that's the work of whoever picks the issue
up, and the `draft-issue-description` steps for permalinks and callers don't apply here. A
problem from a stretch still open in the coverage review gets a card anyway. Say in its
summary which stretch it comes from.

Also list the open milestones (`gh api 'repos/<owner>/<repo>/milestones?state=open'`, reading
each one's title and description; when a description is empty, judge the milestone by the
issues already in it) and who can be assigned
(`gh api repos/<owner>/<repo>/assignees --jq '.[].login'`). Suggest a milestone for each
issue, the one whose goal the problem blocks or belongs to, and leave it out when nothing
fits rather than guess. Don't suggest an assignee: ask, and file the issue unassigned
unless the user names one.

Each card:

- `id`: stable, `issue-1`, `issue-2`.
- `title`: the problem, as an issue title.
- `summary`: what happened in the session and when, with the supporting quote and
  timestamp, for the user's eyes only.
- `draft` (`draftFormat: markdown`): the issue body, following the `draft-issue-description`
  skill and the user's rules for issues. Describe the problem and how to reproduce it, and
  quote what the person said when it shows the problem, with its timestamp. Follow the
  repository's instructions if they limit what session content may go in an issue.
  Check the draft's quotes with `check_quotes.py --timed-only`, since an issue often
  quotes the app's own text without a timestamp.
- `note` with the placeholder "What to change in the issue, milestone, or assignee".
- A badge with the suggested milestone, a line in the `summary` saying why that
  milestone, and a line asking who to assign it to, if anyone, listing who can be assigned.
- Two buttons, in the view's `actions` field: **Create issue** (primary), whose text asks you to file `{draft}` with the
  card's title in the named repository, with the suggested milestone unless `{note}`
  changes it, assigned only to someone `{note}` names, and **Revise** (`repeat: true`), whose text asks you
  to revise the draft as `{note}` says. After a revision, publish the card again with the
  new draft. After filing, publish it complete with the issue's link as its `url`, and
  link the issue from its problem in the snapshot.

When a button sends you work, do it, then publish the view again under the same key with
that card's `status` marked complete. Keep handled cards in the file.

After publishing the cards, track each point's status with the `track-feedback` skill. It
reuses the thread's feedback document when there is one, such as `screencast-feedback`'s
`feedback.json`, and otherwise starts a feedback file with one row
per problem and per action. Pin the document to the thread, and update its row
each time a card is acted on.

## 9. Report

After publishing the coverage view, link the snapshot file by its absolute path in chat,
and link `screencast-feedback`'s `annotated-screenshots.html` beside it, the feedback pinned to each
screen, when the session had a recording. Name the person and date in one line, and say how many problems there are and how many
stretches need a decision. Don't repeat the snapshot or the transcript in chat.

## Common mistakes

| Mistake | Instead |
|---|---|
| Extracting frames or transcribing the recording here | Run `screencast-feedback`, then work from its output folder |
| Publishing issue cards when `screencast-feedback` already did | Link problems to its issues; publish any missing card in this thread |
| A new folder for usability tests | Write into the customer interviews folder and mark the type |
| A title or The session that doesn't say it was a usability test | Add "usability test" to the title and a **Type** line |
| Writing problems as causes in the code ("the click handler drops events") | Write what the person saw and did |
| Your own observations listed as problems | Leave them in the report's "Also on screen" list |
| Quoting the feedback report's tidied quotes | Quote the transcript as it is; the report corrects words |
| Running the quote check on a screencast transcript without `--nearest` | Add `--nearest`, so quotes can run across phrases |
| A screenshot under every problem | At most five, only where a picture explains what words can't |
| An uncropped frame in the snapshot | Crop to the app window's page area; tabs, bookmarks, and email can show private data |
| A full-size diagram PNG of several megabytes | Resize to 2400 px wide with 64 colors after every render |
| Cropping only the top | Crop all four sides; the menu bar and Dock still show otherwise |
| A new crop for a problem already filed with a tight one | Reuse the issue's crop |
| Counting screens from screenshots when the product sends analytics | Use the analytics; the screenshot count is the fallback |
| Numbering diagram markers in the Problems list's order | Number markers in time order; end each problem's line with "(Diagram: 4, 11)" |
| Field names or seconds in Session data, such as `duration` 2765.96 | Minutes and a plain source: "46 minutes, from the recording" |
| Linking the recording, frames, `report.html`, or `annotated-screenshots.html` by local path | Link the Drive copy, or name the recording in plain text |
| An off-task screen, such as Messages or an unrelated order, written up as part of the session | Mark it off task, count its minutes, and leave it out of Problems |
| Describing what an off-task screen showed, such as a message or a gift in a cart | A few plain words on what it was, with no screenshot or quote |
| Calling a store's site off task because it isn't the product | Judge by what they did there; checking the order the product sent is on task |
| Guessing the speaker of a screencast-feedback quote | Name the speaker only when the content makes it clear |
| Adding a card to another thread's `screencast-feedback` view | Publish the missing card in this thread |
