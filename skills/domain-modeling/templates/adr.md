# ADR format

Use this format in a repo with no ADRs yet. When the repo already has ADRs, follow its existing format instead, as SKILL.md describes under "A repo that already has ADRs."

ADRs live in `docs/adr/`, one file each, numbered in sequence: `0001-store-uploads-in-object-storage.md`, `0002-send-email-from-a-job-queue.md`. A `README.md` in the same folder explains what an ADR is and lists every one. Create the folder and its README when the first ADR is needed.

## Template

```md
# <N>. <The decision, as a short imperative sentence, such as "Send email from a job queue">

Date: <YYYY-MM-DD>

Author: <Name>

## Status

<Proposed, or Accepted. Add a sentence when it relates to another ADR, such as "Accepted. Amends [0012](0012-<slug>.md) for <what>.">

## Summary

<Optional. Only when the ADR makes more than one decision: one paragraph, then a bullet per decision, each led by the decision in bold.>

## Context

<What forced the decision: how things work today, what changed or broke, and the constraints. Link the earlier ADRs this builds on.>

## Decision

<What we decided, stated plainly, with the names, files, and commands a reader will meet in the code.>

## Rationale

**<A reason, as a bold sentence.>** <Why it holds, in a short paragraph.>

**<Another reason.>** <Why it holds.>

## Alternatives considered

**<An alternative, and what made it tempting.>** <Why we didn't pick it.>

## Consequences

<What follows from the decision, good and bad: what changes, what gets harder, what is now outside this decision.>

## Deferred

<Optional. Bullets for follow-ups this decision makes possible but doesn't make, each led by the follow-up in bold.>
```

Context, Decision, Rationale, Alternatives considered, and Consequences appear in every ADR, in that order. Add Summary, Deferred, or a section such as Out of scope or a worked example only when the ADR needs it. Write as long as the decision needs: a small one is a few paragraphs, a large one runs a few pages.

## README

```md
# Architecture Decision Records

Each ADR records one technical decision that matters: why it came up, what we chose, and what we gave up for it. An ADR describes what we knew when we wrote it, so we don't edit it later. When a decision changes, a new ADR replaces the old one.

* [0001. <Title>](0001-<slug>.md)
```

Add a line to the list for every new ADR, in number order, with the same title as its heading.

## When a decision changes

An ADR records what was known when it was written, so don't rewrite it. When a decision changes, write a new ADR that supersedes or amends the old one, say so in the new ADR's Status with a link, and set the old ADR's Status to "Superseded by [NNNN](NNNN-<slug>.md)." Keep the old ADR.

## Numbering

Scan the ADR folder for the highest existing number and add one. Numbers are never reused, even when an ADR was dropped.

## When to offer an ADR

All three of these must be true:

1. **Hard to reverse**: the cost of changing your mind later is meaningful
2. **Surprising without context**: a future reader will look at the code and wonder "why on earth did they do it this way?"
3. **The result of a real trade-off**: there were genuine alternatives and you picked one for specific reasons

If a decision is easy to reverse, skip it: you'll just reverse it. If it's not surprising, nobody will wonder why. If there was no real alternative, there's nothing to record beyond "we did the obvious thing."

### What qualifies

- **Architectural shape.** "We're using a monorepo." "The write model is event-sourced, the read model is projected into Postgres."
- **Integration patterns between contexts.** "Ordering and Billing communicate via domain events, not synchronous HTTP."
- **Technology choices that carry lock-in.** Database, message bus, auth provider, deployment target. Not every library: just the ones that would take a quarter to swap out.
- **Boundary and scope decisions.** "Customer data is owned by the Customer context; other contexts reference it by ID only." The explicit no-s are as valuable as the yes-s.
- **Deliberate deviations from the obvious path.** "We're using manual SQL instead of an ORM because X." Anything where a reasonable reader would assume the opposite. These stop the next engineer from "fixing" something that was deliberate.
- **Constraints not visible in the code.** "We can't use AWS because of compliance requirements." "Response times must be under 200ms because of the partner API contract."
- **Rejected alternatives when the rejection is non-obvious.** If you considered GraphQL and picked REST for subtle reasons, record it; otherwise someone will suggest GraphQL again in six months.
