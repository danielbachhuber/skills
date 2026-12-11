---
name: domain-modeling
description: Use when discussing a codebase's terminology, writing or editing a GLOSSARY.md, or recording or editing an ADR, to build and sharpen the project's domain model.
---

# Domain Modeling

Source: [skills/engineering/domain-modeling/SKILL.md](https://github.com/mattpocock/skills/blob/5bcbabacf49c8158152a05ce361e0b5b846dd888/skills/engineering/domain-modeling/SKILL.md)
in [mattpocock/skills](https://github.com/mattpocock/skills), copyright (c) 2026
Matt Pocock, used under the
[MIT License](https://github.com/mattpocock/skills/blob/main/LICENSE).

Actively build and sharpen the project's domain model as you design. This is the *active* discipline: challenging terms, inventing edge-case scenarios, and writing the glossary and decisions down the moment they crystallise. (Merely *reading* `GLOSSARY.md` for vocabulary is not this skill: that's a one-line habit any skill can do. This skill is for when you're changing the model, not just consuming it.)

## File structure

Most repos have a single [bounded context](https://martinfowler.com/bliki/BoundedContext.html), in the DDD sense:

```
/
├── GLOSSARY.md
├── docs/
│   └── adr/
│       ├── 0001-event-sourced-orders.md
│       └── 0002-postgres-for-write-model.md
└── src/
```

If a `GLOSSARY-MAP.md` exists at the root, the repo has multiple contexts. The map points to where each one lives:

```
/
├── GLOSSARY-MAP.md
├── docs/
│   └── adr/                          ← system-wide decisions
├── src/
│   ├── ordering/
│   │   ├── GLOSSARY.md
│   │   └── docs/adr/                 ← context-specific decisions
│   └── billing/
│       ├── GLOSSARY.md
│       └── docs/adr/
```

Create files lazily: only when you have something to write. If no `GLOSSARY.md` exists, create one when the first term is resolved. If the repo has no ADRs anywhere, create `docs/adr/` when the first ADR is needed.

### A repo that already has ADRs

Before writing an ADR, look for the repo's existing ADRs wherever they live, such as `docs/adr/`, `docs/architecture/adr/`, `docs/decisions/`, or `adr/`. Search for numbered files such as `0001-*.md` and for a README next to them. When the repo has ADRs, its format wins over [adr.md](templates/adr.md):

- **Where it goes.** Put the new ADR in the same folder, numbered one past the highest existing number, with the same file naming.
- **Format.** Copy the format of the most recent ADRs: the title line, header lines such as Date, Author, and Status, the sections they always include and their order, and roughly how long they run. Follow any rules the folder's README states.
- **Index.** When the README lists the ADRs, add the new one in the same form as the other entries.
- **Changed decisions.** When a decision replaces an earlier one, write a new ADR that supersedes it and keep the old one. Mark the old ADR as superseded the way the repo already does, such as in its Status section, and link the two. Never delete an existing ADR.

Use [adr.md](templates/adr.md) only in a repo with no ADRs yet.

## During the session

### Challenge against the glossary

When the user uses a term that conflicts with the existing language in `GLOSSARY.md`, call it out immediately. "Your glossary defines 'cancellation' as X, but you seem to mean Y. Which is it?"

### Sharpen fuzzy language

When the user uses vague or overloaded terms, propose a precise canonical term. "You're saying 'account': do you mean the Customer or the User? Those are different things."

### Discuss concrete scenarios

When domain relationships are being discussed, stress-test them with specific scenarios. Invent scenarios that probe edge cases and force the user to be precise about the boundaries between concepts.

### Cross-reference with code

When the user states how something works, check whether the code agrees. If you find a contradiction, surface it: "Your code cancels entire Orders, but you just said partial cancellation is possible. Which is right?"

### Update GLOSSARY.md inline

When a term is resolved, update `GLOSSARY.md` right there. Don't batch these up: capture them as they happen. Use the format in [glossary.md](templates/glossary.md).

`GLOSSARY.md` should be totally devoid of implementation details. Do not treat `GLOSSARY.md` as a spec, a scratch pad, or a repository for implementation decisions. It is a glossary and nothing else.

### Offer ADRs sparingly

Only offer to create an ADR when all three are true:

1. **Hard to reverse**: the cost of changing your mind later is meaningful
2. **Surprising without context**: a future reader will wonder "why did they do it this way?"
3. **The result of a real trade-off**: there were genuine alternatives and you picked one for specific reasons

If any of the three is missing, skip the ADR. Use the format in [adr.md](templates/adr.md).
