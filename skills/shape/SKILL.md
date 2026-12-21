---
name: shape
description: Use when a thread starts on a request that is vague, broad, or open-ended, such as "a design for X", "redesign Y", "we should support Z", a feature idea, or a complaint, before any design options or code; when the user asks to shape or frame something, or asks "what's the problem here?" or "how should we approach this?"; when a build keeps surfacing unanswered questions or scope keeps growing; and when a thread has run past its goal's estimate and needs to decide whether the work is still worth it.
argument-hint: [request-or-issue]
---

# Shape

Shaping takes a request from "someone asked for something" to work that is ready to build.
It starts with the problem: what is really going wrong, whether solving it is worth the
time, and how much time it is worth. Then it works out a solution concrete enough that
building it holds no big surprises, and rough enough that the details are left to the
build. It ends with a short document: the problem, the solution, what success looks
like, the questions still open, the milestones in the order the work will happen, who
does what, and the rabbit holes and no-gos.

The problem statement drives everything after it, and the success criteria say how you'll
know it's solved. Every solution is judged against the criteria, and when a shape shows the problem was stated wrong, you go back and fix the problem
statement instead of forcing a shape to fit.

The method comes from Ryan Singer's Shape Up. In
[Framing](https://www.ryansinger.co/framing/) he describes the first half as the work "to
challenge a problem," narrow it, and check that solving it matters. In
[What's the right level of detail when shaping?](https://www.ryansinger.co/whats-the-right-level-of-detail-when-shaping/)
he describes the second half: work is shaped enough when the mechanics are proven, the
boundaries of what we're doing and not doing are explicit, and the builder can start with
confidence.

For agent threads, the time budget is turns, tokens, and minutes rather than weeks. A
thread with no appetite keeps taking on each new request until it has run several times
past its estimate. As Singer puts it in
[The cost of not shaping](https://www.ryansinger.co/the-cost-of-not-shaping/), "that time
isn't free."

## The shaping document

Each shaping session gets its own folder in the project's repo, `docs/shaping/<slug>/`, on
its own branch, `shape/<slug>`, both named after the problem, such as
`docs/shaping/archive-warning/` on `shape/archive-warning`. The branch keeps the reasoning
behind the work in Git history, where anyone can find it later. The build happens on its
own branches; the shaping branch only holds the folder.

Check the branch out in its own worktree, beside the project checkout:

```bash
git fetch origin
git worktree add -b shape/archive-warning ../acme-shape-archive-warning origin/main
```

If the repository has no commits yet, a worktree can't branch from it: first commit an
empty `README.md` to the default branch, then add the worktree.

After creating the shaping worktree, switch the thread to it with
`update_environment_directory`, so the thread's diff shows the shaping files and the user
can review each pass there before approving it.

Don't commit as you write. Leave each pass of edits uncommitted in the worktree, show the
user what changed, and commit it to the shaping branch only once they approve the text,
staging only the folder. Push the branch once the user approves the shape in step 7, not
before. Don't open a pull request for it. Everything in the folder ends up in the repo's
history, so leave out what shouldn't be there, such as credentials or private details from
a customer conversation.

The project repo is the default. Use `~/projects/drafts/shape-<slug>/`, with no branch,
only when there's no obvious repo for the work, such as a process change or a question
that spans several projects.

The document is `shape.md` in that folder. Write it from
[templates/shape.md](templates/shape.md) and link it in chat by absolute path, inside the
worktree, so it opens in bb.

```
docs/shaping/archive-warning/
├── shape.md              the shaping document
├── source.md             the request and the user's answers, verbatim
├── current-archive.md    research: how archiving works today, with file:line references
└── member-activity.md    research: who archives projects, and how often
```

Pin the folder's files above the composer so the user can open them while you talk, with
the shaping document first. When you create the folder, create `shape.md` (its Problem
Statement can start as a placeholder) and pin it before anything else, then pin each other
file as you create it:

```bash
bb impromptu-ui pin ../acme-shape-archive-warning/docs/shaping/archive-warning/shape.md --title "Shape: archive warning"
bb impromptu-ui pin ../acme-shape-archive-warning/docs/shaping/archive-warning/source.md
```

When you delete a research file, unpin it with `bb impromptu-ui unpin <path>`. If the user
unpinned a file, leave it off.

The format follows this
[project plan template](https://danielbachhuber.com/second-brain/project-plan-template/),
with one section added after the Solution Description: Success Criteria. It has these seven
sections and nothing else. The appetite goes in the thread goal, not here:

1. **Problem Statement:** 250 words at most, in three or four paragraphs of no more than
   four sentences each, defining the problem at a high level. Open with one plain sentence
   that states the problem: who has to do what, and what makes it hard. For example,
   "Admins have to decide whether archiving a project will cut off people still using it."
   Background on how the system works comes after that sentence, or goes in a research
   file. Together, the paragraphs answer the template's four questions, in whatever order
   and grouping reads best:

   - What is the problem or need to be solved?
   - Who experiences it, how often, and what do they do about it today?
   - How do other products, or other teams and tools, solve it?
   - What makes it important, urgent, or valuable to solve now?

   When a question has no answer yet, such as nobody having looked at how others solve
   it, find the answer before the checkpoint in step 3 rather than leaving it out. A
   problem with two parts gets one paragraph per part.

   Each paragraph makes one claim and backs it with one count, quote, or example, linked
   to the research file that holds the rest. Leave out how the evidence was found, such
   as which thread asked for what and what came back; that story goes in the research
   file. Counts, code references, surveys of how each team or partner does things, and
   quotes beyond a short one go there too. Stop after the last claim. A closing paragraph
   that sums up the others repeats the opening sentence, and the outcome belongs in the
   Solution Description.
2. **Solution Description:** three to five paragraphs at most. Open with one sentence in the
   form "We will build <the chosen shape, in a few words> so that <the outcome from step
   3>." For example, "We will build a confirmation step on archive so that admins can see
   who still uses a project before they hide it." The outcome in step 3 and the goal text
   stay free of any solution; this sentence is where the shape joins it. Then give a
   high-level description of the chosen shape, "rough, bounded, and solved": rough enough
   to leave details to the build, bounded by the no-gos, and solved enough that the main
   pieces are known to work. Describe the main pieces, what each does for the people who
   use it, and how they connect. Leave out file paths, function names, field lists,
   library calls, and schedules: they belong in the build, or in a research file if a
   spike settled them. A test for each sentence: if the builder made a different
   reasonable choice there, would the shape change? If not, the sentence is too detailed
   for this section.
3. **Success Criteria:** two to five bullets, each a statement someone could check once the
   problem is solved, followed by how they'd check it. Write them about the people who have
   the problem, and name no solution. For example, "Nobody loses access to a project they
   opened in the last 30 days because someone else archived it. Check: archive a project a
   member opened yesterday." Include one or two metrics, each with today's number and the
   target, such as "Admins archive a project without first asking in chat who uses it:
   from 9 of the last 20 archives to 2 or fewer." Together they say what "solved" means;
   the build ends by checking each one.
4. **Open Questions:** decisions still waiting on the user, or "None".
5. **Milestones:** the stages of the work set in step 6, numbered in the order they happen:
   research if it isn't done, a rough proof of concept, then incremental passes. Each has a
   name for its stage and one sentence on what is true when it's done, which becomes a
   "Done is" entry in the same order.
6. **People:** who is responsible for what. Who decides each open question, who builds
   each milestone (the user, this thread, or a subthread), who reviews or accepts the
   work, and anyone else who has to be involved, such as design or the people who will
   test it.
7. **Rabbit Holes and No Gos:** one bullet per rabbit hole with how it was settled, then
   one bullet per thing the work deliberately leaves out, then one bullet per solution
   from step 4 that wasn't chosen, with why.

### Research files

A research file holds facts about the world as it is today that the document relies on
but is too detailed to carry: what the current code does, with `file:line` references;
counts pulled from data; how each team, partner, or fork handles the problem; the
verbatim source material from step 1. Give each one a name that says what it covers,
such as `current-archive.md`, and start it with a sentence on what question it answers.

- Link each research file from the paragraph or bullet it supports, by absolute path, such
  as "Archiving hides a project from every member, including ones who opened it this week
  ([current-archive.md](/Users/<you>/projects/acme-shape-archive-warning/docs/shaping/archive-warning/current-archive.md))."
  A research file nothing links to doesn't belong in the folder.
- When a fact changes, such as when the user corrects you, update the research file in
  place, the same way you rewrite the document. It describes what is true now, not what
  you once thought.
- When the user answers a question or new research comes in, put the detail in a research
  file first. Then ask whether it changes the problem definition. If it does, rewrite the
  Problem Statement paragraph it affects; if it doesn't, a link from an existing sentence is enough.
  Adding a paragraph per finding is how a Problem Statement grows past its limit.

### What shaping throws away

The folder is the only thing shaping keeps. Everything else you make along the way, such
as the solutions you compared, breadboards, and spike
experiments, exists to reach the solution and is thrown away once it has:

- Post solution sketches and breadboards in chat at each checkpoint. Don't save them to
  files.
- Put experiments and throwaway prototypes in `/tmp`. When a spike settles a question, its
  finding becomes one rabbit-hole bullet, and the spike is done. If the finding needs more
  than a bullet, such as the code path the spike traced, write that up as a research file
  and link it from the bullet.
- Once the document has a section, later steps read that section, not the chat tables that
  led to it. Earlier rounds are superseded, not reference material.
- Hand the build the folder: the document and the research it links. A builder that reads
  old shapes or spike notes picks up options that were rejected and facts that have since
  changed.

The document describes the shape as it stands now. When a revision changes it, rewrite the
paragraph or bullet in place. Don't add 🟡 markers, dated notes, struck-through sections, or
a history of earlier rounds. If a section won't fit its limit, the shape is too big for the
appetite or the paragraphs are carrying detail that belongs in the build: cut, don't grow
the section.

Each pass of text you write into the folder, whether a new or rewritten section of
`shape.md` or a new or changed research file, gets three checks before you show it:

- **Check each claim.** Go through the text one claim at a time and confirm it against its
  source: open the `file:line` and read what is there, rerun the count, find the quote in
  `source.md` or the issue. Fix a claim that's wrong, mark one you inferred as an
  inference, and drop one you can't trace. Then check that each claim in `shape.md`
  matches the research file it links to.

  When the evidence is a missing record, such as no entry in a log or no link between two
  things, say what the record shows, not what it implies about people. "312 of 340
  archived projects have no warning logged" is a fact; "most admins archive without
  thinking about who uses the project" is an inference, and usually a wrong one, since
  people often check things without leaving a record.
- **Cut repeats.** After checking claims, read each changed section from top to bottom as
  a whole. Cut any sentence that says what another sentence already said, including a
  claim restated as its negative, such as "All the code lives in this repo" followed by
  "Nothing is committed to the other repo." Keep whichever version is more direct. Then
  count the Problem Statement's words. Over 250 means detail that belongs in a research
  file: move it there and keep the link. Then check that it still answers all four of its
  questions.
- **Apply `unslop`.** Load the `unslop` skill and apply it to each changed section as a
  whole, not only to the sentences you edited. Leave quotes, including everything in
  `source.md`, exactly as they were said.

When you show the user the pass, list what the claim check and `unslop` each changed,
such as the phrases rewritten and the sentences cut. If a check changed nothing, say so.

Shaping sets the thread goal (`bb tokenomics goal`):

| From shaping | Thread goal |
|------------------|-------------|
| Outcome | The goal text, in one sentence |
| Success criteria | Checked one by one before closing the goal: `met` when all hold, `partly` when some do |
| Appetite | The estimate: `--turns`, `--tokens`, `--minutes` |
| Milestones | One "Done is" entry each, in milestone order, written as an end state |
| No-gos | The `--reason` on the refine, so the goal's history records what was cut |
| "Not worth it now" | The goal closed as `not` |

## 1. Capture the source

Quote the request verbatim in `source.md` in the shaping folder: the user's message, the
issue body, and any comments or linked threads that change what it asks for. Everything
later has to trace back to this material. Add the user's later answers to it as they come
in.

If the request points at existing code or a running product, look at the current behavior
before going further, so the problem describes what happens today rather than what you
assume happens.

When the problem is about how people do something today, look at every place that work
happens before writing the Problem Statement: forks and downstream copies of the repo,
other tools the team uses, and the issue tracker. Someone may already have solved it for
themselves, and that solution is a shape to consider.

Then look at how others solve it: competing products, the platform's own guidelines, and
published methods or research. Write what you find to a research file. The Problem
Statement says how others solve it, and step 4 can borrow from it.

## 2. Narrow the problem

Don't take the request at face value. Ask what is really going wrong, for whom, and at what
moment the current workflow breaks down. Shape Up's example: a request for complex
permission rules turned out to need a warning on one archive action, a one-day change
instead of a six-week project.

- **Grab-bags.** "Redesign", "v2", "clean up", or a message with several asks in it is not
  one problem. List the separate problems with who each one affects and how strong the
  signal is: did several people raise it, or did one mention it and nobody pick it up? Pick
  the one to shape now and say why. Note the others without ranking or scheduling them;
  they are "not now," not "never."
- **Solutions dressed as problems.** "Add a donut to the header" is a solution. Ask what the
  user can't see or do today that the donut would fix. Keep the proposed solution as one
  solution to consider in step 4, not as the problem.
- **Evidence, not inference.** Each line of the problem should point to something in the
  source. If a line is your inference, mark it as one. If you can't trace it at all, drop
  it.
- **Facts about the system aren't problems.** A fact about the system is not a problem
  until it stops someone from doing something. For each Problem Statement sentence, ask "is this
  really a problem?" If the sentence describes how things are rather than what breaks for
  someone, move it to background or a research file, and lead with the part that breaks.

Ask the user only what you can't answer from the source, the code, or the thread's history.
One or two questions, asked together.

## 3. Set the outcome, success criteria, and appetite

The **outcome** is what is different when the problem is solved, without naming a
solution. It has to fit in one sentence, because it becomes the goal text. If the outcome
names a control, a layout, or a count of them, such as "the inbox has one filter bar," it
describes a fix. Rewrite it as what the person can do, such as "showing only unread
messages takes the same steps whether or not a search is typed," and keep the fix as one
solution for step 4.

The **success criteria** make the outcome checkable. Each one is a statement that is
either true or false once the work ships, with how you'd find out: a count, a test, or a
person trying the task.

Include one or two metrics: numbers you can measure now and again after the build, such
as "planning a week takes 5 taps or fewer, down from 14." Give each one today's number,
measured during shaping, and the target. Put how you measured it in a research file and
link it, so the build can measure it the same way. Pick a number that moves only when the
problem is solved, even when an easier count is at hand. If the problem has nothing to
measure, say so in the chat post at the checkpoint, and let the user decide whether to go
without. The other criteria can be checks that pass or fail.

Like the outcome, the criteria name no solution: "the archive dialog lists active members"
is a mechanism, while "an admin knows who still uses a project before archiving it" is a
criterion. Reject activity, such as "investigate archiving," and wishes nobody could
check, such as "archiving feels safer." Two to five is enough; more usually means some
describe a solution's features.

The **appetite** is how much the outcome is worth spending, chosen before anyone designs a
solution. It is not an estimate. Shape Up: "Estimates start with a design and end with a
number. Appetites start with a number and end with a design." Propose one and let the user
change it; choosing it is their call.

- **Small batch:** a few turns, one sitting. Most fixes, single-screen changes, and skill
  edits.
- **Big batch:** a dozen or so turns, maybe across days. New features with a design round.
- **Bigger than that:** split the problem, or pick a smaller first outcome.

Give the appetite in turns, tokens, and minutes. `bb tokenomics goal set` prints what past
threads that started the same way used.

If the problem and outcome could lead someone to the wrong kind of solution, add two short
lists: **Less about** (what this is not trying to solve, and the obvious-but-wrong
direction) and **More about** (what kind of solution fits). Skip them when nobody would
head the wrong way.

### Checkpoint: is it worth it?

Write the Problem Statement and Success Criteria in the document, leaving the Solution
Description between them as a placeholder. Post them in chat with the outcome, the
appetite, and the "not now" list. The outcome stays out of the document until step 7,
where it finishes the Solution Description's opening sentence. Then ask above the composer with
an Impromptu UI inline question: shape it, change the appetite, narrow further, or drop
it. "Not worth it now" is a good outcome, not a failure: close the goal with
`bb tokenomics goal close not --note "<why>"` and stop.

Once the user agrees, record the goal. Most threads already have one from their first
response, so replace it with `refine`:

```bash
bb tokenomics goal refine "<outcome in one sentence>" \
  --stage "Problem and appetite agreed" --stage "Shaped" \
  --stage "<end state of the work>" --stage "<entry that ends the thread>" \
  --turns 4-10 --tokens 5M-20M --minutes 30-90 \
  --reached 1 --reason "Problem: <a few words>, appetite <small|big> batch"
```

Use `goal set ... --by agent` instead when the thread has no goal yet. The middle entries
are placeholders that step 7 replaces. When the user will review what gets made, the last
entry is their acceptance, such as "Refined on your feedback."

**Small batch with an obvious fix:** write the real end states now, leave out "Shaped",
write the document with a paragraph or two in Problem Statement and Solution Description
and two or three success criteria, and go to `work-on`. Steps 4 to 6 can be a sentence
each, with no checkpoints between them.

## Work out the solution with the user

Work through steps 4 to 7 with the user over several turns. Don't run them all in one turn
and present a finished shape. The user often knows things the code and the source don't,
such as a solution they already have in mind, a constraint nobody wrote down, or which
rough edge they'd accept. Each step ends at a checkpoint above the composer, and you build
the next step on the answer:

- **Step 4, first pass:** a wide list of directions, each in a sentence or two, for the
  user to choose which to explore and add their own.
- **Step 4, second pass:** two or three of those sketched as solutions, for the user to
  pick one, combine them, or go back to the list.
- **Step 5:** the chosen solution as a high-level Solution Description, for the user to
  approve as the direction.
- **Step 6:** each piece of that description, one at a time, with how it works and the way
  out you propose for each rabbit hole in it.
- **Step 7:** the finished document, which by then the user has seen piece by piece.

How to ask depends on the checkpoint:

- **Choosing among options,** such as the directions and solutions in step 4: publish an
  Impromptu UI view with the `cards` layout and one item per option, with the cases or
  criteria in the view's `compare` so the side panel shows a grid of options against
  them. The item's title is the option's name, and its `fit` gives a one or two word
  verdict per case, such as "Strong", "Partly", or "No help". Its summary holds the whole
  option: the idea, then a line on how it handles each case. Add a badge for where it came from, such as "Your idea"
  or "Research"; buttons to develop or choose it and to skip it; and a `note` field for
  push-back. Make the last item a `closing` item that sends the user's picks back with
  `{tally}` and has a draft field for what's missing. Chat then gives a short lead-in and
  doesn't repeat the cards.
- **Approving a step,** such as the Solution Description in step 5: an Impromptu UI
  inline question.

When the answer to a checkpoint is obvious, such as only one solution fits the appetite,
say so and fold it into the next checkpoint's question instead of stopping twice. Each
answer goes into `source.md` like any other.

## 4. Sketch solutions

Read the code, screens, or documents the change would touch, and write what you find to a
research file with `file:line` references. Call the existing system CURRENT. A small
change to CURRENT may be a solution of its own.

When the user names a platform, library, or service to build on, survey what it offers
before sketching: the parts the user named, the features that bear on the success
criteria, and the limits that could rule a solution out, such as pricing, quotas, and
permissions. Read its docs rather than relying on what you remember, and write the survey
to a research file. Each solution then uses features the survey confirmed.

Then work in two passes: go wide first, then develop a few.

**Go wide.** List five to eight directions in chat, each a short title and a sentence or
two on the main idea, with no mechanics yet. Make them differ in kind, not only in
detail. Look for:

- a small change to CURRENT, or a rule or habit that needs no new tool;
- borrowing what another team, tool, or piece of research already does;
- splitting the problem by kind of case, with a different answer for each;
- doing nothing, and what that costs.

Ideas the user or the research brought in are one direction each. Don't let them become
the frame that every other option is a variation of. Then take two or three concrete
cases from the source, such as real requests, past threads, or a trial the user named,
and say in a line how each direction would handle each case. A case no direction handles
well usually means the list is missing a kind of direction, or the problem has a kind of
case the Problem Statement hasn't named. Don't recommend one yet. Put the directions in a
cards view, one card each with its cases, and ask the user which two or three to develop,
and what's missing.

**Develop a few.** Sketch the chosen directions as solutions (A, B, C). Give each a short
title that says what it does, such as "B: Warn on archive instead of new permissions," and
one paragraph of prose: what the person does with it, the main pieces, and how they
connect. Follow each with a sentence or two on the success criteria and the cases from the
first pass: which it meets, and where it falls short or strains the appetite. Recommend
one, comparing cost against the appetite rather than against perfection. The best
solution is often the one that does less. Put the solutions in a cards view, one card
each, with the recommendation as a badge, and ask the user to pick one, combine them, or
go back to the list.

**When comparing solutions teaches you something about the problem,** go back. A solution
that meets every criterion but still feels wrong means a criterion is missing. A criterion
no solution can meet within the appetite may mean the problem is stated too broadly.
Rewrite the Problem Statement or Success Criteria in the document, then compare again.

## 5. Describe the chosen solution

Write the Solution Description into the document now, at a high level, following its rules
in the section list above: the "We will build ... so that ..." sentence, then three to
five paragraphs on the main pieces, what each does for the people who use it, and how they
connect. Stay at the level of the pieces. Mechanics come in step 6.

For an interface, a breadboard can help you work out the pieces: a list of places, what a
user can do in each, and where each action leads. Post it in chat, not in the document.
Not mockups: visual direction is for the `iterate-design` skill once the shape is chosen.

As you write, note in chat each piece where you can say what it does but not yet how.
Those are the rabbit holes for step 6. Run the three checks on the section, show it, and
ask the user to approve the direction before going on.

## 6. Deal with rabbit holes, then set no-gos, milestones, and people

A rabbit hole is an unknown that could swallow the appetite: an unclear mechanism, an edge
case nobody has decided, a dependency on code nobody has read.

Work through the Solution Description one piece at a time, starting with the riskiest.
For each piece, describe in chat how it works and the way out you propose for each rabbit
hole in it. Run the spikes you can run yourself and report what they found; leave
decisions about what the product should do to the user. Once the user agrees, revise that
piece's paragraph in place with what was settled, as its own pass with the three checks,
and move to the next piece. A later piece that breaks an earlier one sends you back to
rewrite that paragraph, not to start the description over.

For each rabbit hole, pick one way out before building starts:

- **Spike it.** Read the code, run a quick experiment, or build a throwaway prototype until
  you can describe how the part works. Write down what you found.
- **Decide it.** Pick the simple answer and write it down, such as "imported items keep
  their original dates."
- **Cut it.** Move it to the no-gos.

Every piece should end this step with a known way to work: no "what but not how" left.

- **No-gos:** what the work deliberately leaves out to fit the appetite. Requests that
  arrive during the build and match a no-go get pointed back to this list.
- **Milestones:** write milestones as stages of the work in the order they happen, not as
  acceptance criteria for the finished product. The first is usually a rough proof of
  concept that runs the riskiest path end to end; put research before it if the research
  isn't done. Each later milestone is an incremental pass that adds coverage or polish to
  something that already works. Name each one for its stage, such as "Proof of concept:
  the archive dialog lists active members for one project", and follow it with one
  sentence on what is true when it's done. That sentence becomes the "Done is" entry. Mark
  nice-to-have passes with `~` and put them last; they are the first to go. Keep to five
  or fewer. More than that means the shape is too big for the appetite.
- **People:** say who owns each milestone and each open question. When you don't know who
  should decide something, that is itself an open question.

## 7. Write the document and hand off

Finish the document from the template. By now the Solution Description from step 5 has
been revised piece by piece in step 6. Read it as a whole: the opening sentence and the
paragraphs should still describe the main pieces, what each does for the people who use
it, and how they connect. Move out anything the spikes added that is build detail, such
as file paths, function names, field lists, library calls, and schedules. It goes to the
build, or to a research file if a spike settled it. Anything you couldn't settle without
the user goes under Open Questions. The milestones and people from step 6 fill their
sections. Each rabbit hole becomes one bullet with its resolution under Rabbit Holes and
No Gos, followed by the no-gos and then the solutions you passed over, each with why.

Link the document in chat by absolute path, with the milestones as a short numbered list
(`~` on nice-to-haves). Don't repost the document.

Ask for approval above the composer with an Impromptu UI inline question: build it, pick a
different shape, change what's cut, or rethink the problem.

Once the user approves, push the shaping branch with `git push -u origin shape/<slug>`
from its worktree. Then rewrite the goal's list from the milestones, in order. Keep the
goal text and leave the estimate flags out, so the appetite stays as agreed:

```bash
bb tokenomics goal refine \
  --stage "Problem and appetite agreed" --stage "Shaped" \
  --stage "<milestone 1 as an end state>" --stage "<milestone 2 as an end state>" \
  --stage "<entry that ends the thread>" \
  --reached 2 --reason "Shaped as <shape title>. No-gos: <cut items>"
```

If the chosen shape can't fit the appetite even after cutting, don't stretch the estimate
here. Go back to step 3 and ask the user for a bigger appetite or a smaller outcome.

Then:

- If the work is tied to a GitHub issue, offer to add the problem and package to it with
  the `draft-issue-description` skill.
- Build with `work-on` on a new branch, passing it the shaping branch's name and the
  document's path in it, and nothing else from shaping. The research files reach the
  build through the document's links. Use `iterate-design` first if a piece needs a visual
  direction.

## During the build: the circuit breaker

- Mark entries as pieces finish (`goal entry done N`), and check `bb tokenomics goal show`
  at the end of each round.
- Before closing the goal, check each success criterion the way the document says to,
  and report which hold.
- When feedback asks for something new, check it against the no-gos and success criteria. If it
  is outside them, say so and offer to shape it separately instead of folding it in.
- When `goal show` reports "past estimate", stop taking new requests and re-plan:
  1. List what the thread has done, and what is left, against the outcome.
  2. Ask whether the remaining work serves the original outcome or a new one. Requests that
     crept in often belong to a different problem.
  3. Offer three choices, each of which changes the goal:
     - **Ship what is done and cut the rest:** `goal entry drop N` for the cut entries,
       then finish and close the goal as `met` or `partly`.
     - **Set a new appetite for the remaining work:** `goal estimate` with the new numbers,
       or `goal refine` if the outcome changed too, with a `--reason` that says what grew.
     - **Split the new problem into its own thread,** shaped on its own.

  Extending the appetite is the user's decision, made out loud. Don't keep working past it
  by default.

## What shaping doesn't do

- It doesn't produce mockups, task lists, or code. Details that don't change the shape are
  left to the build.
- It doesn't estimate. The appetite is fixed; the scope bends to fit it.
- It doesn't plan the problems it set aside.
