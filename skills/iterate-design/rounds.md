# Running a round

Rules for every round of options in `iterate-design` and `iterate-ux`. Each skill decides what a round's options are and what its reviewer checks. This file covers how a round runs: what's confirmed before it, what it decides, who reviews it, how decisions are kept, and what happens when the user turns it down.

## Confirm where things stand

Before the first round, and again after any round the user turns down, publish one card that says where things stand, and wait for the user to confirm it:

- **Framing:** the settled lines from the skill's first step, one line each.
- **Decided:** each decision so far, with the user's words quoted.
- **Rejected:** what earlier rounds tried and why each was turned down, in the user's words.
- **Open:** the one decision the next round settles. Parked decisions are listed after it.

A card the user confirms keeps the next round on the right question. A correction to it costs less than a round of options built on the wrong one.

## One decision per round

A design usually holds several decisions, such as what a search covers, how a person reaches a category, and how a count is shown. A round that bundles them gets turned down for whichever one is wrong, and the others learn nothing.

List the decisions once the framing is settled, start with the one the others depend on, and park the rest. Name the round's decision at the top of the round, and vary only it: the options keep everything else the same.

## Evaluate before showing

Nothing reaches the user until a reviewer that hasn't seen your reasoning has checked every option. The author reads an option the way they meant it, so they miss what the user will see first.

- **Start the reviewer fresh each round,** as a subagent, or as a subthread the way the `review-in-subthread` skill starts one. A reviewer that has seen earlier rounds gets worse at catching problems in later ones.
- **Give it only** the settled framing, the renders or canvases with today's first, the rejections in the design log with their reasons as examples of what the user sends back, and whatever else the skill lists.
- **Never give it** your reasoning for each option or which one you recommend.
- **It lists problems only.** It doesn't rate, rank, or pick between options, because a model's choice between two designs is close to chance.

Each skill keeps its own list of checks. Fix each problem the reviewer finds, or drop the option, and run the checks again on what you fixed. The round then says what the evaluation found and what changed because of it, in a line or two above the options, such as "Checked 7 options. Fixed: B lost its Add button. Dropped: F, its chips fail the tap target check."

## Keep a Decided list

The design log (see "Keep a design log" in `iterate-design`) holds a running list of decisions in each design's section. When a decision closes, record it in the same turn, with the user's words quoted:

```markdown
Decided:
1. Search looks everywhere; where you were browsing only sets the order. ("find it anywhere", round 2)
Open: 2. How a person gets from browsing to a category's full list. (this round)
Parked: 3. Store mode on the shopping list.
```

Principles the user states along the way, such as "you shouldn't have to open a dropdown by default", go beside the decisions, and every later option follows them.

When the user picks an option, record the decision and take the next open one. A pick that leaves part of the decision open gets a narrower round of 2 or 3 versions on that part first.

## When a round is rejected

"None of them yet", "I don't love these", and "more options" mean the round missed. Don't produce near-copies of the rejected options. Instead:

1. Ask which option came closest and what was wrong with it, unless the feedback already says.
2. Go back to the skill's first step and rewrite the framing with what the feedback taught. A rejected round often means something that has to stay was never written down, or the line on how the user knows it works named a fix instead.
3. Ask about anything that has to stay and that the feedback exposed, as one round of questions with a recommended answer for each.
4. Publish the where-things-stand card with the rejection added, and wait for the user to confirm it.
5. Build options no earlier round tried, from references no earlier round used. When every reference has been used, look for more.

Record the rejection and its reason in the design log. Never show a rejected option again without saying what changed.
