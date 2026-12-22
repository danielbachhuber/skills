---
name: improve-bb
description: Use when the user invokes /improve-bb, or asks in any thread to improve how bb or its agents behave, such as "bb should have done X here", "make this not happen again", "fix the skill that did this", or "improve bb so threads do Y". Also use when a thread was slowed by the project's own tooling, such as a slow or flaky test command, a missing script, a confusing setup step, or a check that fails without saying why. Starts a thread outside every project, finds the file where the improvement belongs (a skill, a plugin, an instruction file, or the project's own scripts, config, and AGENTS.md), and offers a card with a suggested prompt to run there. The investigating thread archives itself once that prompt is running.
---

# Improve bb

The user noticed something bb or one of its agents should do differently. The
fix could belong in many places: a skill, a bb plugin, a global or project
instruction file, bb itself, or the tooling of the project the thread was
working in. Project tooling counts as much as bb's: when an agent ran a slow
test suite, guessed at a setup step, parsed a wall of output by hand, or
repeated the same five commands, the better fix is often a script, a config
change, or a clearer error in that project. This skill keeps the search for that
place out of the thread where the user noticed the problem, and ends with a
prompt running in the right place.

The work happens in two threads:

1. **The source thread**, where the user invoked the skill. It starts the
   investigation and goes back to its own work.
2. **The investigation thread**, outside every project. It finds where the
   improvement belongs, shows the user a card with a suggested prompt, starts
   that prompt where it belongs, and archives itself.

Find out which one you are in:

```bash
bb thread show --self --json | jq '.thread.projectId'
```

If the prompt says "Use the improve-bb skill to investigate", or the project is
`proj_personal` (no project) and the user's request is right here, you are the
investigation thread.
Go to "Investigate". Otherwise go to "Hand it off".

## Hand it off

Do this, then go back to whatever the thread was doing.

1. **Name the moment.** Find the message the improvement is about, usually
   your reply just before the user's request:

   ```bash
   bb thread log --self --json --all | jq -r '[.[] | select(.type=="item/completed" and .data.item.type=="agentMessage")] | .[-5:][] | .seq'
   bb thread log --self --message <seq>
   ```

   If the request is general and not about one message, leave out `#msg=`.

2. **Write the prompt** to `/tmp/improve-bb/handoff-<this thread's id>.md`. Quote
   the user's words, and add what they can't see from the link alone: which
   skill or command was running, and what it did instead of what they wanted.

   ```
   Use the improve-bb skill to investigate an improvement to bb.

   Source: @thread:<this thread's id>#msg=<seq>
   Project: <this thread's project name and checkout path, or "none">
   The user said: "<their words>"
   What happened: <what the agent did, and which skill, plugin, or project command was involved>
   ```

3. **Start the thread outside every project.** Pass `--project proj_personal`,
   which is what the composer's "No project" option uses, with a fresh personal
   folder, so no repository is checked out and the investigation can look
   anywhere. `--project` is required; if you leave it out, the spawn fails.
   Don't fall back to another project or folder when it does:

   ```bash
   bb thread spawn --project proj_personal --new-environment personal \
     --provider <this thread's providerId> \
     --title "Improve bb: <the problem, in a few words>" \
     --prompt-file /tmp/improve-bb/handoff-<this thread's id>.md --json
   ```

   Do not pass `--parent-self`: the investigation outlives this thread's work,
   and archives itself.

4. **Tell the user in one line** that the investigation started, as
   `@thread:<id>`, and carry on.

## Investigate

### 1. Read the source

Read the message the prompt names, and enough of the thread around it to see
what the agent was doing and why:

```bash
bb thread log <source id> --message <seq>
bb thread log <source id> --json --all | jq -r '.[] | select(.type=="item/completed") | "\(.seq) \(.data.item.type)"' | tail -40
```

Note which skills it loaded, which instructions it followed or ignored, and
which project commands it ran: how long they took, how often they failed, and
how much of their output it read. Those are the candidates.

### 2. Find where the behavior comes from

Trace each candidate to the file that produces it, then to the repository that
owns that file. When the agent made a wrong choice, the cause is usually text
it followed: a skill step, a guide chapter, an instruction file. When the
agent made the right choice and still lost time, the cause is usually the
project's tooling.

| What drove the behavior | Where to look | How to find the owning repository |
|---|---|---|
| A personal skill | `~/.claude/skills/<name>/` | `realpath ~/.claude/skills/<name>`, then `git -C <dir> rev-parse --show-toplevel` |
| A skill or guide shipped by a bb plugin | `~/.bb/runtime/global-skills/*/skills/<name>/`, `bb guide <chapter>` | Find the plugin's source among `bb project list` checkouts: `grep -rl "name: <name>" <checkout>` |
| A bb plugin's CLI command, tool, or panel | `bb <command> --help`, `bb plugin list` | The checkout whose plugin manifest has that id |
| A global instruction | `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md` | `realpath` the file; it is often a symlink into a dotfiles repository |
| A project's instruction | `AGENTS.md` or `CLAUDE.md` in the source thread's project | That project |
| The project's tooling: a slow, flaky, or noisy command, a missing script, a setup step agents keep guessing at, a check whose failure doesn't say what to fix | `package.json` scripts, `Makefile`, `bin/` or `scripts/`, test and lint config, CI workflows, `.bb/` files such as `dev-bar.json` | That project. `bb tokenomics commands --days 7`, when installed, shows whether the command is slow in other threads too |
| bb itself: the app, the CLI's core commands, the thread runtime | Behavior no plugin or skill explains | The bb project in `bb project list`, if there is one; otherwise an issue for bb's maintainers |

Read the current version of the file before deciding. The problem may already
be fixed, or a different line may be the real cause.

When more than one place could take the change, pick the narrowest one that
stops the problem everywhere it happens: a skill step over a global
instruction when only that skill goes wrong, a global instruction over several
skills when every skill goes wrong the same way. Prefer a change to the
project's tooling over an instruction telling agents to work around it: a
script that runs only the affected tests beats a line in AGENTS.md saying
which flags to pass, and it helps people too. Note the runner-up.

### 3. Write the suggested prompt

The prompt starts a thread in the target repository with no memory of this
investigation, so it stands alone:

- What went wrong, in a sentence, with the user's words quoted.
- The file to change and the change to make, as specifically as the
  investigation allows: the step, the section, the line.
- Why that file and not the runner-up, in a sentence.
- How to tell it is done: what an agent does differently afterward.
- `Found in: @thread:<source id>#msg=<seq>`.

Follow the user's instructions about that repository: some repositories have a
skill for starting work, such as one that drafts a change and waits for
review before committing. Say so in the prompt rather than repeating the
repository's rules.

### 4. Show the card

Publish one card following the `impromptu-ui` skill. Its title names the
improvement, its summary says where it goes and why in two or three lines,
with the runner-up, and its `draft` is the suggested prompt, so the user can
edit it before it runs. Give it these buttons:

- **Start it** (primary), a `message` button whose text is
  `Start the improvement in <project or path> with this prompt:\n\n{draft}`.
- **Look elsewhere**, a `message` button whose text is
  `Look for a different place to make this change: {note}`, for when the
  target is wrong.

Use a `message` button, not a `thread` button, for **Start it**: this thread
has to see the new thread running before it archives itself.

If the impromptu-ui plugin is not available (`bb impromptu-ui help` fails),
show the target and the prompt in chat, in a fenced code block, and ask
whether to start it.

### 5. Start it, then archive

When the user presses **Start it**, take the prompt from their message, as
they left it, and start the thread where the investigation pointed. Use
the way the user's instructions give for that repository, such as
`bb thread spawn --environment <checkout path>` for a repository worked on in
its main checkout, or a branch-thread script for one that works on branches.
Without such an instruction:

```bash
bb thread spawn --project <id from bb project list> \
  --title "<what the thread does>" --prompt-file /tmp/improve-bb/prompt.md --json
bb thread wait <new id> --status active --timeout 60s
```

Once the wait succeeds, publish the card again under the same key with a
line that it is running as `@thread:<new id>`, reply with that link in one
line, and archive this thread:

```bash
bb thread archive --self
```

If the thread fails to start, or the wait times out, do not archive. Say what
happened and leave the card up.

When the improvement belongs to bb itself and no checkout of bb is in
`bb project list`, the prompt becomes an issue draft instead: write it to the
location the user's instructions give for drafts, show it, and file it only
when they confirm. Archive after it is filed.

## Common mistakes

- **Investigating in the source thread.** Reading skills, plugins, and
  transcripts fills the source thread's context with work that has nothing to
  do with its task. Hand it off.
- **Starting the investigation in a project.** A project checks out one
  repository and points the search at it. The fix is as likely to live in
  another one. When the spawn fails, fix the command rather than retrying it
  in the source thread's project.
- **Writing instructions around broken tooling.** "Always pass `--no-cache`"
  in AGENTS.md leaves the slow default in place for everyone who doesn't read
  it. Fix the command when the project's tooling is the cause.
- **Patching the symptom's location.** The agent's reply showed the problem,
  but the instruction that caused it is somewhere else. Trace it back to the
  text the agent followed.
- **Making the change from the investigation thread.** This thread finds the
  place and writes the prompt. The change happens in a thread in the target
  repository, where its own rules about branches and commits apply.
- **Archiving before the new thread runs.** If the spawn fails, the prompt is
  lost with the archived thread.
