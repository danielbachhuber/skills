# <Feature> features

How <the feature> works for <the people who use it>: what a person can do, what happens when they do it, and the rules behind it. There is one page for each feature. <Either "The pages describe <the feature> as it will work when it's finished, and each page lists what isn't decided yet under Open questions." or "Each page describes what the app does today.">. The product requirements are in <link to the one-pager or PRD>, and the order the work is built in is in <the work plan or tickets>.

## The pages

| Feature | Where | Page |
| --- | --- | --- |
| <Feature name> | <The screen or route, or "No screen. It runs in the background."> | [<page>.md](<page>.md) |

How <the feature> is built, and why, is in [decisions.md](decisions.md).

## Terms used across features

- **<Term>**: <what it means, in a sentence.>

## Writing a page

Each page follows the same outline: what the feature is for, Terms, What you can do, Rules, Analytics, API, Open questions, and Code. A page for something that runs in the background, with nothing a person does, has What happens in place of What you can do.

Write from the point of view of <the kinds of people, such as a member, an admin, or someone hosting it>. Someone who hasn't read the code should be able to check each sentence against the app. A page is at most 400 words above its Code section.

Leave out how the code does it: table names, batch sizes, function names, data shapes beyond the API table, and the files it edits. When a detail matters, write a test for it rather than a sentence.

## Not on these pages

- **Engineering decisions**, such as <an example or two>. These are in [decisions.md](decisions.md).
- **<Another kind of detail>**, such as <an example>. <Where it lives instead.>
