---
name: screencast-feedback
description: Use when the user shares a screen recording or screencast (.mp4, .mov, .webm, such as a CleanShot or QuickTime recording) of someone using an app, site, or design while talking through it, and wants it turned into feedback, issues, a to-do list, or a transcript with screenshots. When the session should also be written up as a usability test snapshot kept with customer interviews, use process-usability-testing, which runs this skill first.
argument-hint: <path to video>
---

# Screencast feedback

Turn a narrated screen recording into a list of feedback items someone can act on.
Each item says what to change, quotes what was said, and points to the screenshot
of what was on screen at that moment.

The person recording is usually thinking out loud: they try something, react, change
their mind, and move on. The transcript alone loses what they were looking at ("this
should be a back button"), and the screenshots alone lose why it mattered. The work is
pairing the two and keeping only what they meant.

When the user wants the session kept as a usability test snapshot beside their customer
interviews, the `process-usability-testing` skill writes it from this skill's output
folder. Run this skill first, as usual.

## 1. Extract

```bash
python3 ~/.claude/skills/screencast-feedback/extract.py "<video>"
```

Run it in the background. It checks for an embedded text subtitle track first and uses
its timestamps when it can extract text. Otherwise it transcribes audio on this Mac
with Cohere Transcribe 2 Nano, which takes a few seconds per minute of recording. It
falls back to the slower Whisper `turbo` model, which takes one to three times the
recording's length, when mlx-audio isn't installed or `--language` is a language Nano
doesn't support. Nano supports Arabic, Chinese, Dutch, English, French, German, Greek,
Italian, Japanese, Korean, Polish, Portuguese, Spanish, and Vietnamese. Nothing leaves
the machine.

Within a few seconds the script prints a line starting `Estimate:`, such as "about 7
to 10 minutes for 7 minutes of video". Wait for that line, then tell the user in one
line how long extraction will take, and that reading the screenshots and writing the
feedback comes after it. The estimate starts from default rates and then uses the
last 20 runs on this machine, which the script logs to
`~/.cache/screencast-feedback/timings.jsonl`. Pass `--language en` when you know the
language, and always for a language Nano doesn't support, since Nano can't detect it
on its own. Pass `--out <dir>` to choose where output goes (default
`~/projects/drafts/screencast-feedback-<video name>/`), `--no-transcript` for a silent
recording, and `--whisper` to use Whisper anyway, such as when Nano's transcript
mishears too much.

It needs `ffmpeg` and `ffprobe`. When no usable text subtitle track exists and the
recording has audio, it also needs mlx-audio's `mlx_audio.stt.generate` CLI (`uv
tool install mlx-audio`) or the `whisper` CLI (`brew install openai-whisper`). The
first Nano run downloads its 0.9 GB of weights from Hugging Face. If a required tool
is missing, say which and stop. Captions burned
into the video are not a separate text track and cannot be extracted by this check.

The script writes:

- `timeline.md`: one section per screenshot, each followed by what was said until the
  next screenshot. Read this first.
- `frames/`: JPEG screenshots, named by position and time (`014-01m21s.jpg`).
- `transcript.txt`: the transcript alone, one timestamped phrase per line.
- `manifest.json` and `transcript.json`: the same data as JSON. The timeline and
  manifest identify whether the transcript came from captions, Cohere Transcribe, or
  Whisper.

Screenshots are taken once the screen settles after a change and partway into each
spoken phrase, then dropped when nothing visible changed. A three-minute recording
gives about 30.

## 2. Read

Read `timeline.md` in full, then open every screenshot. The ones beside a remark show
what it is about. The ones with no speech show what the person clicked and where they
went, which is often what a later remark or retraction refers to.

While reading, keep in mind:

- **The transcript is approximate.** Captions and speech models can mishear product
  names and labels, and Nano also transcribes music or video playing in the background. Use
  the screenshot to fix them: "lot a" on a screen showing "Parking Lot A" is
  "Parking Lot A". Quote the corrected words, and keep the original only when the
  correction is a guess.
- **People retract.** "Actually, no, I don't want to change that" cancels the remark
  before it. "Well, no, I guess that's fine" does too. Drop retracted items. When you
  can't tell which remark a retraction cancels, keep the item and say so in **Check**.
- **Sentences span screenshots.** A remark that starts under one screenshot can finish
  under the next. Read across the boundary.
- **The screen shows what words leave out.** "This", "here", and "it" point at
  whatever the cursor is on or what just changed. Name the element in the item.
- **People read the screen aloud.** A label they read ("Back to asking") can land in
  the transcript glued to the end of the previous sentence. Match it to the screen.
- **Typed text is only in the screenshots.** Read search queries and form input off the
  screen when they matter to the remark.

## 3. Write the feedback

Write the items to `feedback.json` in the output directory, in the shape the
docstring at the top of `report.py` gives, then render it:

```bash
python3 ~/.claude/skills/screencast-feedback/report.py <out>/feedback.json
```

It writes `feedback.md` and `report.html` beside the JSON, so the frames, transcript,
and report all live in one folder. When the user names another place for the report,
pass it as `--html-dir`, to `screens.py` in step 4 too, and the screenshots it shows
are copied there into `report-media/`. The report documents every
item with its screenshots, and the Keep, Unclear, and Also on screen lists. Make it
every time, whatever else the user asked for: issues, a to-do list, or a fix. Edit
`feedback.json` and run the script again rather than editing either output by hand.

One item is one change. Merge remarks
that ask for the same change, even when they are minutes apart, and split a remark
that asks for two ("this should be a back button, and the map is zoomed wrong"). Two
remarks on a similar topic about different screens, such as the loading state of the
app and of a panel, are two items. For each item:

- **Title**: the change, as an instruction ("Replace 'Back to asking' with a back
  button"). For a question the person could not answer, phrase it as the question.
- **Kind**: bug, usability, visual design, missing feature, or question.
- **When**: the timestamp or timestamps, as `mm:ss`.
- **Screenshots**: absolute paths, best first. List every screenshot that shows what
  the remark is about, not only the best one: the same problem on another screen, a
  before and an after when the remark is about what a click did, and the screen the
  person was on when they named a fix. Leave out screenshots of unrelated screens.
- **What happened**: one or two sentences on what was on screen and what the person did.
- **Code** (only when you are in the product's repository): the files and lines that
  render what the remark is about, as `path:line`.
- **Quote**: their words, with the corrections above, capitals and punctuation added,
  and filler ("um", repeated false starts) removed. Join remarks that are apart in time
  with "...".
- **Suggested change**: what they asked for. If they named a problem but no fix, say
  so, and label any suggestion of your own as yours.
- **Check** (only when needed): what to confirm with the person before acting, such
  as an ambiguous retraction.

A retraction cancels the whole remark it follows, every sentence of it, not only the
last one. When it could cancel either of two remarks, keep both and say so in **Check**.

After the items, add up to three short lists:

- **Keep**: things the person praised ("nice that clicking on a location takes me to
  that location on the map"), so nobody changes them by accident.
- **Unclear**: remarks you could not tie to the screen or could not interpret, and
  retractions you acted on, each with its timestamp.
- **Also on screen**: problems visible in the screenshots that the person did not
  mention, such as garbled text. These are yours, not theirs, so they never become
  items.

Order items by how much they get in the way of someone using the product: first
anything that stops them from finishing what they came to do, then anything that
confuses them, then visual polish, then open questions. Do not turn your own
observations into items.

## 4. Pin the feedback to its screens

`report.html` is a list, and a list makes it hard to find the remarks about the screen
you are about to change. `annotated-screenshots.html` shows the same items by screen instead: one
section per screen the person used, such as "Search results" or "Checkout: Payment", with
the screenshot from the moment they spoke, a numbered pin on the spot each item is
about, and the item's note beside it. Make it every time, after `report.html`:

1. **Set the crop.** Measure the page area once, as in "Crop screenshots" below, and
   put it in `feedback.json` as `"crop"`. For a session made of several recordings,
   see "Several recordings" below.
2. **Name the screens.** Group the items, and the Keep items, by the screen they are
   about. Name each screen as the product does, with the step or tab after a colon
   ("Checkout: Payment"). A remark about a screen's whole flow goes on the
   screen where the person said it.
3. **Pick a screenshot for each screen.** Use the one beside the remark. Prefer one
   screenshot that holds several items' pins over one screenshot per item, and add a
   second screenshot only when an item's spot isn't visible on the first.
4. **Place the pins.** Make gridded contact sheets of those screenshots, cropped the way
   the page will crop them, with a line every 10%:

   ```bash
   python3 ~/.claude/skills/screencast-feedback/screens.py grid <out>/feedback.json <frame>...
   ```

   Open each sheet and read off the x and y percentages of the element each item is
   about: the button, label, or row, not the middle of the screen. Add a `pins` entry
   to the item, in the shape `screens.py`'s docstring gives: the screen's name, the
   screenshot, and x and y. When one remark covers two spots, give it two pins.
5. **Render and check.**

   ```bash
   python3 ~/.claude/skills/screencast-feedback/screens.py <out>/feedback.json
   ```

   It writes `annotated-screenshots.html` and its crops in `screens-media/` beside `report.html`, and
   names on stderr any item with no pin. Pin every item that has a screen. Screenshot
   the page and look at it, to check each pin sits on the element its item is about
   and that no two pins cover each other:

   ```bash
   "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
     --window-size=1400,3000 --screenshot=/tmp/screens.png "file://<out>/annotated-screenshots.html"
   ```

   Move any pin that is off, and render again.

An item's `outcome` sets its pin's color: open, filed or commented, fixed, or not
decided. Keep items are gray check marks. Dropped and merged items get no pin. Run
`screens.py` again each time you run `report.py`, so the page's colors follow the
outcomes.

**A store's or another company's site.** When the person leaves the product for a
site that shows their account, such as a store's cart, crop that screenshot to the
part they talked about, such as the cart's item panel, and leave out the site's header
with their name, points, and pickup store. Give that pin its own `crop`, and pass the
same crop to `grid` with `--crop` when you place its pins.

**Several recordings.** When one session is split across recordings, run step 1 on
each, then write one `feedback.json` for the session in its own folder, such as
`~/projects/drafts/screencast-feedback-<person>-<date>/`. List each recording's
`frames` folder and the time it starts on the combined timeline in `recordings`, and
write every `when` on that timeline: a remark 4:01 into a second recording that starts
at 52:10 is at 56:11. `screens.py` adds the offset to each screenshot's time, and the
page says where each recording starts. Say in the title that times run from the start
of the first recording.

## 5. Present

Link `report.html` and `annotated-screenshots.html` first, as Markdown links whose targets are their
absolute paths, such as
`[report.html](/Users/<you>/projects/drafts/screencast-feedback-<video name>/report.html)`
and `[annotated-screenshots.html](/Users/<you>/projects/drafts/screencast-feedback-<video name>/annotated-screenshots.html)`,
and say in one line that `annotated-screenshots.html` shows the feedback pinned to each screen.

When `bb impromptu-ui help` succeeds, load the `impromptu-ui` skill and publish one
card per item under the key `screencast-feedback`. Use ordinary cards, not visual
review cards: a visual review shows images but replaces the buttons. Each card's
summary opens with the change, then the quote and timestamp. Its details give the
screenshot paths as text, and the `path:line` references when there are any.

Its draft is the item written as an issue body, following the `draft-issue-description`
skill. Its buttons are:

- **Create issue**: a `message` action that files the issue. The card is where the
  user reviews and edits the issue, so pressing the button is their confirmation: its
  text says to file the issue now with `gh issue create`, using the issue body as the
  user left it (`{draft}`) word for word, the title, the repository, and the
  milestone if there is one, and to reply with the issue's link. It does not ask for
  another draft in `~/projects/drafts/` to confirm. It also says to crop every
  screenshot the item lists (below) and embed all of the crops with `--attach`, each
  with a caption saying what it shows, so the issue shows everything the person saw.
- **Comment on #N**: when an open issue already covers the item, the card's draft is
  a comment for that issue, and this `message` action is the primary button, with
  **Create issue** kept as "Create issue instead". The card's summary opens with that
  issue as a Markdown link with its full title and number, read from `gh issue view`,
  so the user can open it from the card's text. Like Create issue, pressing it is
  the user's confirmation: its text says to post the comment now with
  `gh issue comment`, using `{draft}` word for word, and to reply with the comment's
  link. It does not ask for a draft in `~/projects/drafts/` to confirm. It also says
  to crop every screenshot that shows what the comment is about (below) and embed all
  of the crops with `--attach`, each with a caption, leaving out any about something
  else.
- **Fix in a thread**: a `thread` action in the bb project that holds the product's
  code, on its default branch. Its prompt names the change, quotes the person, gives
  the screenshot paths, and links the issue when one is filed. It also suggests the
  before and after pairs for the pull request description, one pair per screenshot
  that shows the problem:
  - **Before**: that screenshot, cropped (below).
  - **After**: the same screen with the change, in the same state, captured from the
    fix's dev environment at the recording's window width, and at a phone width too
    when the product has a mobile layout.

  The prompt tells the fix thread to show each pair side by side under a "Before and
  after" heading, with a caption naming what changed, so the user can share them
  with the person who recorded the screencast. When you can't tell which project
  that is, leave the button off and say so in chat.
- **Revise**: on every card, a `note` field labeled "Revise" (placeholder: "What to
  change: the item, the quote, the screenshots, or why it's wrong") and a `message`
  action labeled "Revise" with `repeat: true`. Its text names the item and carries
  `{note}` and the issue body as the user left it (`{draft}`).

When the user presses **Revise**, change the item in `feedback.json` to match the
note, going back to the timeline and screenshots when the note questions what was
said or shown. Keep the user's edits to the issue body unless the note asks otherwise.
If the note shows the item is wrong, move it to **Unclear** with the reason. Run
`report.py` and `screens.py` again so `feedback.md` and both pages match, republish the cards under the
same key, and reply in one line saying what changed.

Record what happened to each item in `feedback.json`, so a later thread can read it
without this thread's view, which only this thread can open. After filing an issue,
posting a comment, or dropping or merging an item, set the item's `outcome` (its shape
is in `report.py`'s docstring) with the issue or comment URL, or the reason it was
dropped or which item it merged into. When a fix lands, set it to `fixed`, with the
pull request in `links`. Then run `report.py` and `screens.py` again and republish the
cards.

In chat, say how many items there are and where `feedback.md`, `report.html`, and
`annotated-screenshots.html` are.

Without Impromptu UI, print the items in chat with their screenshot links.

The recording and the extracted screenshots can show private data such as bookmarks,
other tabs, and notifications. Keep them in the output folder in `~/projects/drafts/`,
and do not commit or attach them
anywhere unless the user asks.

## Crop screenshots before they go into an issue or pull request

Before an issue, comment, or pull request attaches a screenshot, crop it to the app
window's page area on all four sides. That cuts the browser's tab strip, address bar,
and bookmarks bar, which show the user's other tabs and bookmarks, and the desktop
around the window, such as the macOS menu bar, the Dock, and other windows.

Measure the crop once per recording, on one screenshot: open it and find the page's
left, top, right, and bottom edges, in pixels. Screenshots from the same recording
share the crop, which `feedback.json` keeps as `crop` for `annotated-screenshots.html`. A screenshot of
a site that shows the person's account, such as a store's cart, gets a tighter crop
that leaves out the account header, as step 4 says. Save each crop beside the draft, in
`~/projects/drafts/<draft-name>-media/`, and leave the original in the output folder
untouched:

```bash
magick <frame>.jpg -crop <width>x<height>+<left>+<top> +repage -quality 82 ~/projects/drafts/<draft-name>-media/<name>.jpg
```

`<width>` is right minus left, and `<height>` is bottom minus top. On one recording's
1568px-wide frames, the crop was `-crop 1336x675+49+231`. Open each cropped image to
check that all four of the page's edges are still there and nothing of the browser
or desktop is. Use `magick`, not `sips`, which crops around the center. If the
recording is of a desktop app with no browser around it, crop to the app's window.

Keep each crop small: a JPEG at quality 80 to 85, at its cropped size, which is
usually under 100 KB. Don't resize it smaller than the crop, since text in the app
has to stay readable.
