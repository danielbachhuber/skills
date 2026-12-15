# AGENTS.md

Agent skills, one per directory under `skills/`. Each skill is a `SKILL.md`
plus any helper files it references, and `~/.claude/skills/<name>` symlinks to
it here. `sync.sh` creates those links for new skills and removes links to
deleted ones. The "Update projects" automation runs it after each pull, so a new
skill doesn't need linking by hand.

## Look for prior art on skills.sh first

Before writing or reworking a skill here, search [skills.sh](https://skills.sh/),
the public directory of agent skills, for ones that cover similar ground, and
read the most relevant. The point is to learn from how they handle the problem:
how they break the task into steps, what helper scripts they ship, which
mistakes they warn about. Do not install them with `npx skills add`; the skill
here is still our own.

Search from the CLI. Matching is loose, so try several short queries and skim
past unrelated hits:

```bash
npx -y skills find "<query>" < /dev/null
```

Each result is `<owner>/<repo>@<skill>` with an install count. Read a skill
from its GitHub repo rather than installing it:

```bash
gh api "repos/<owner>/<repo>/git/trees/HEAD?recursive=1" --jq '.tree[].path' | grep '<skill>/'
gh api "repos/<owner>/<repo>/contents/<path>/SKILL.md" --jq .content | base64 -d
```

Say what you found, and what you took from it, when you present the design.

## Adapt a skill from another collection

When you copy a skill from another collection into this repo, make it match the skills already here:

- **Credit it at the top.** Under the skill's heading, add a source block like the one in `audit-soft-rules`: a link to the file at the commit you copied, the repo it came from, the copyright line from its LICENSE, and a link to the license. MIT and similar licenses require keeping the copyright notice. Add the collection to the README's References list too.
- **Start the description with "Use when".**
- **Put templates in `templates/`,** with lowercase file names and `<placeholder>` syntax, as `draft-feature-spec` does.
- **Fix names that differ here.** When the skill loads another skill by a name that is different in this repo, such as `grilling` where the copy here is `grill-me`, change the name. Leave out files meant for other agents, such as `agents/openai.yaml`.
- **Follow a repo's existing files.** When the skill writes files into a repo, such as ADRs or a glossary, it should match the files that repo already has instead of starting its own.

## Keep everything anonymized

This repo is public. Skills often grow out of real threads, so an example can carry
details from the session it came from. Before you commit, replace anything that points
to a real person, organization, or piece of work:

- Names of customers, interviewees, testers, colleagues, and the user. Write "the
  person", "the tester", or "the user", or use `<Person>` as a placeholder.
- Employers, clients, and private products, with their team names, internal systems,
  and sentences quoted from their docs or code.
- Real repositories, issue and pull request numbers and titles, and links to them. Use
  `<owner>/<repo>`, `acme/widgets`, and `#123`.
- Home directory paths, usernames, and email addresses. Write `~` or `/Users/<you>` in
  docs, and resolve the home directory with `os.homedir()` or `$HOME` in scripts.
- Dates, durations, and quotes that tie an example to one real session.

When an example comes from real work, keep its shape and change its content: a
different domain, invented wording, placeholder numbers. Before committing, search the
diff for the names, products, and repos in the thread that produced it.

Public sources a skill credits, such as an MIT-licensed skill it adapts or an article
it follows, are attribution, not identifying detail. Keep them.

## Push after you commit

A commit stays local until it is pushed, so work that looks finished in this
checkout is still invisible everywhere else. Threads work in this checkout on
`main`, with no branches, worktrees, or pull requests unless the user asks for
a worktree, and commit at the end of each round of work. Push in the same step
as the commit rather than leaving the commit sitting here.
