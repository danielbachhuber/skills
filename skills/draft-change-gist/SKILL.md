---
name: draft-change-gist
description: Use when a change someone outside the team asked for has shipped, such as a beta tester's bug report or a customer's feature request, and the user wants to tell that person what changed; when the user asks for a gist, a write-up, or before and after screenshots to link from a reply, such as an inline reply on the person's doc of feature requests, an email, or a chat message; and when a thread tracking feedback with track-feedback marks a point fixed and the user wants to close the loop with the person who raised it. Writes one secret GitHub gist per change, in the person's terms, with before and after screenshots taken from the fix's pull request.
argument-hint: [the point's number or the fix's pull request]
---

# Draft a change gist

Write one secret gist per change for the person who asked for it, so the user can link it
from a reply. The person isn't on the team and can't open the repository, so the gist
carries everything: what they reported, what changed, and what it looks like now.

A secret gist isn't private. Anyone with the link can open it, and it never shows on the
user's profile or in search. Treat everything in it as something the person, and anyone
they forward it to, will read.

## 1. Gather the point and its fix

For each point, collect:

- **The point's number and the person's original text.** Use the number the person's
  source gives it, such as "B2" or "8", so the gist matches their doc. Copy their text
  word for word from the source itself, such as their doc, email, or transcript, not from
  a summary of it. A `track-feedback` file gives the number and says where the point is,
  but its quote may be shortened, so go back to the source for the full text.
- **The fix.** Read the description of each pull request that fixed the point:

  ```bash
  gh pr view <url> --json title,state,mergedAt,body --jq '.title, .state, .mergedAt, .body'
  ```

Write a gist only for a change that merged. When it hasn't shipped where the person uses
the product yet, say so in the closing line.

## 2. Get the before and after

Every gist shows the before and the after. The person should be able to see the change
without opening the product. Prose alone doesn't count.

- **A change on screen** gets screenshots: at least one before and after pair, and a pair
  for each device or screen the change reaches, such as a phone and a Mac.
- **A change off screen**, such as an API response, an MCP tool, an export, or an email,
  gets a worked example: one small, real input, then what came out before and what comes
  out now, in code blocks.
- **A change with both** gets both.

When you can't get a before or an after, such as a screen that no longer exists on the
main branch, say so in the card for the user to decide. Don't publish a gist without one.

Take screenshots from the pull request description. Images pasted into a private repository's
pull request are `user-attachments` URLs that need the user's token, and they won't load
in a gist, so download them:

```bash
D=~/projects/drafts/<topic>; mkdir -p "$D"; T=$(gh auth token)
gh pr view <url> --json body --jq .body | grep -oE 'https://github\.com/user-attachments/assets/[0-9a-f-]+'
curl -sSL -H "Authorization: token $T" -o "$D/<n>-before.png" "https://github.com/user-attachments/assets/<id>"
file "$D/<n>-before.png"   # PNG image data; a failed download is an HTML page
```

Name each file `<n>-before.png` and `<n>-after.png`, with the point's number in lower
case, and add the device when there are several, such as `8-before-phone.png` and
`8-after-mac.png`. Keep spaces out of image names.

Look at every image before using it. It goes to someone outside the team, so it must show
only sample data or the person's own, never another customer's. When the pull request has
no screenshots, take them with `show-dont-tell`'s steps: the before from the commit
before the fix, and the after from the commit that merged it. Ask the user only when you
can't run the product.

For a worked example, run the call on the commit before the fix and on the fix, with the
same input, and paste what each returned. Trim it to the fields the change touched. When
you can't run it, build the before and after from the pull request's tests or
description, and say in the card where they came from.

### Point at a change that is easy to miss

When the change is small, such as a new icon, a changed label, or one badge on a busy
screen, draw an arrow on the after image:

```bash
python3 -I ~/.claude/skills/draft-change-gist/arrow.py "$D/8-after-phone.png" \
  --arrow 369,576,166,482 --preview
```

`--arrow` takes the tail and the tip in the full-size image's pixels. Give it once per
arrow. The first run keeps the unmarked image as `8-after-phone-raw.png`, and every run
draws from that copy, so move an arrow by running the command again with new numbers.

- Put the tip just beside what changed, not on top of it, and bring the tail in from empty
  space. The arrow must not cover the text it points at.
- Look at the `--preview` image after drawing. When the arrow covers something or points
  at the wrong thing, adjust and redraw.
- Skip the arrow when the change fills the screen, such as an open menu or a new page.

## 3. Draft the gist

Write one Markdown file per point to `~/projects/drafts/<topic>/gist-<n>.md`, embedding
images by their local absolute paths so the draft renders in bb. The format:

```markdown
# 4. Archived projects stay out of search

**What you reported:**

> When I search for a client, the projects I archived back in the spring come up first,
> and I have to scroll past them to get to the one I'm actually working on.

**What I changed:** search now leaves archived projects out. To find one, turn on Include
archived under the search box. Your saved searches work the same way.

| Before | After |
|:---:|:---:|
| ![Search before](/Users/<you>/projects/drafts/<topic>/4-before.png) | ![Search after](/Users/<you>/projects/drafts/<topic>/4-after.png) |
| Two archived projects sit above the current one. | Only the current project shows, with Include archived under the box. |

Reload the app to get it.
```

- **Heading:** the point's number, then a plain title of what changed, written as the
  result the person sees ("Archived projects stay out of search"), not the problem.
- **What you reported:** for a bug, or **What you asked for:** for a request, followed by
  the person's original text as a blockquote, word for word, so they recognize it as
  theirs. Keep their spelling and phrasing. When the point runs long, quote the sentences
  that make it and mark the cuts with "…". Don't paraphrase it.
- **What I changed:** in plain words, written as the user, in the first person. Name only
  what the person can see or use: screens, buttons, labels, and tools they call
  themselves, such as an MCP tool's name. Leave out code names, file paths, function
  names, issue and pull request numbers, and links into the repository. The repository is
  private, so those mean nothing to the person and lead nowhere.
- Use a short list under **What I changed:** when the change has several parts, such as
  one part in the app and another over MCP. Bold each part's lead-in.
- **The table:** `Before` and `After` columns, centered, with one row of images and a
  caption row under it for each pair, such as one pair for a phone and one for a Mac.
  Each caption says what to notice in that image, in one sentence. For a worked example,
  use a **Before** paragraph and code block, then an **After** paragraph and code block,
  since code blocks don't fit in a table cell. Say in one line what the input was.
- **The closing line:** one sentence on how to get the change, such as "Reload the app to
  get it", or on what isn't done yet, such as "Recipes you've already imported don't have
  their photos yet. Fetching those is next." Name a related request by the person's own
  number for it, such as "your request 2".

Apply `unslop` to the text, and use no em dashes.

## 4. Show the user each draft in Impromptu UI

The user reads and approves every draft before anything goes to GitHub. Load the
`impromptu-ui` skill and publish one card per gist, in the `cards` layout:

- **`draft`:** the gist's Markdown, with `draftFormat: "markdown"`, so the user sees it
  rendered and can edit it in place. `draftLabel: "Gist text"`.
- **`summary`:** which point it covers and which pull request fixed it, then the before
  and after images embedded by absolute path, so the user can check the screenshots and
  arrows without opening the folder.
- **Actions:**
  - **Create secret gist** (primary), a `message` action whose text names the point and
    includes `{draft}`, so an edit the user makes in the card comes back with the click.
  - **Revise**, a repeatable `message` action that sends the card's `note`, with a note
    placeholder such as "What to change in this gist".
  - **Skip**.

In chat, say only that the drafts are above the composer and anything the user should
know before approving, such as a point with no screenshots. Don't paste the drafts into
chat. On **Revise**, change the draft and its images, then publish the card again under
the same key. Create nothing until the user clicks **Create secret gist**.

## 5. Create the gist

When the user clicks **Create secret gist**, write the text that came back with the click
to the draft file, then run:

```bash
python3 -I ~/.claude/skills/draft-change-gist/create_gist.py \
  ~/projects/drafts/<topic>/gist-4.md \
  --name "4 Archived projects stay out of search.md" \
  --description "<Product>: 4, archived projects stay out of search"
```

Run it with `--dry-run` first when you've changed the draft by hand. The script creates a
secret gist, uploads the images the draft embeds, points each embed at the image's
`gist.githubusercontent.com` raw URL, and pushes. It then checks that the gist is secret
and that every image loads, and prints the gist's URL.

Name the Markdown file with the point's number, a space, and the heading's title, as
above. A gist lists its files by name, ignoring case, and shows them in that order, so a
name like `4-archived-projects.md` lands after `4-after.png` and the screenshots show above
the write-up. A space sorts before a hyphen, so `4 Archived…` comes first. The script
refuses a name that sorts after an image.

## 6. Record the link

After the gist is created:

- Mark its card done, with the gist's URL on the card.
- Add the link to the point's row in the thread's feedback file, when there is one,
  following `track-feedback`'s step 3, such as "Gist: [4 gist](<url>)" in Where and notes.
- Give the user the link in chat, so they can paste it into their reply.

## Common mistakes

| Mistake | Instead |
|---|---|
| Embedding the pull request's `user-attachments` URLs in the gist | Download the images with the user's token and upload them to the gist |
| Linking the pull request or issue, or naming files and functions | Describe the change by what the person sees and uses |
| A heading that restates the bug | A heading that says what is true now |
| A small change with no arrow, or an arrow over the label it points at | An arrow beside the change, checked in the preview |
| Overwriting the only copy of a screenshot with the arrow drawn on it | `arrow.py` keeps the unmarked image as `*-raw.png` |
| `4-archived-projects.md`, which lists after `4-after.png` | `4 Archived projects stay out of search.md` |
| A public gist, or creating it before the user clicks | A secret gist, created from the card's button |
| The draft pasted into chat for approval | The draft in a card above the composer, rendered and editable |
| One gist covering several points | One gist per point, so each reply links its own |
| No screenshots because nothing changed on screen | A worked example: one input, and what came out before and after, in code blocks |
| A gist that only describes the change | A before and after in every gist, screenshots or a worked example |
| Restating what the person reported in your own words | Their original text, word for word, in a blockquote |
| A screenshot with another customer's data in it | Sample data or the person's own, checked by looking at it |
