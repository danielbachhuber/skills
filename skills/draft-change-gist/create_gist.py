"""Create a secret gist from a Markdown draft, with the images it embeds.

Usage:
    python3 -I create_gist.py <draft.md> --name "<gist file name>.md" \
        --description "<description>" [--dry-run]

The draft embeds each image by its local absolute path, as
![alt](/Users/<you>/projects/drafts/<topic>/4-after.png). The script:

1. Checks the draft: it quotes the person in a blockquote, it has a Before and an
   After (screenshots in a table, or code blocks for a worked example), every image
   exists, image file names have no spaces and don't repeat, and --name sorts before
   every image (case-insensitive), so the gist page shows the write-up first.
2. Creates a secret gist holding the Markdown under --name.
3. Clones the gist, adds the images, points each embed at the image's raw URL,
   https://gist.githubusercontent.com/<user>/<id>/raw/<file>, and pushes.
4. Checks the gist is secret, lists its files in name order, and checks that each
   image's raw URL answers 200.

--dry-run does step 1 and prints the Markdown as it would be published, with
<id> in place of the gist's id. It creates nothing.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request

IMAGE = re.compile(r"(!\[[^\]]*\]\()(/[^)\s]+)(\))")


def run(*cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def fail(message):
    sys.exit(f"error: {message}")


def check(draft_text, name):
    if not re.search(r"^> \S", draft_text, re.MULTILINE):
        fail("the draft has no blockquote; quote the person's original text word for word")
    if not (re.search(r"\bBefore\b", draft_text) and re.search(r"\bAfter\b", draft_text)):
        fail("the draft has no Before and After; add screenshots or a worked example")
    if not (IMAGE.search(draft_text) or "```" in draft_text):
        fail("the draft has no screenshots and no code blocks to show the before and after")
    paths = [m.group(2) for m in IMAGE.finditer(draft_text)]
    seen = {}
    for path in paths:
        base = os.path.basename(path)
        if not os.path.isfile(path):
            fail(f"image not found: {path}")
        if " " in base:
            fail(f"image file name has a space, which breaks its raw URL: {base}")
        if base in seen and seen[base] != path:
            fail(f"two images share the file name {base}: {seen[base]} and {path}")
        seen[base] = path
        if name.lower() >= base.lower():
            fail(f'"{name}" sorts after "{base}", so the gist would show the image first. '
                 'Start the name with the point number and a space, such as "4 Archived '
                 'projects stay out of search.md", and the images with the number and a '
                 'hyphen, such as "4-after.png".')
    leftover = [line for line in IMAGE.sub("", draft_text).splitlines()
                if re.search(r"(^|[\s(])(/Users/|/home/|~/)", line)]
    if leftover:
        fail("the draft still has a local path outside an image embed:\n  " + "\n  ".join(leftover))
    if "—" in draft_text:
        print("warning: the draft has an em dash", file=sys.stderr)
    return seen


def rewrite(draft_text, user, gist_id):
    base_url = f"https://gist.githubusercontent.com/{user}/{gist_id}/raw/"
    return IMAGE.sub(lambda m: m.group(1) + base_url + os.path.basename(m.group(2)) + m.group(3),
                     draft_text)


def status(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD")) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("draft")
    parser.add_argument("--name", required=True, help="the Markdown file's name in the gist")
    parser.add_argument("--description", required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if not args.name.endswith(".md"):
        fail("--name must end in .md so the gist renders it")
    with open(args.draft) as handle:
        draft_text = handle.read()
    images = check(draft_text, args.name)
    user = run("gh", "api", "user", "--jq", ".login")

    if args.dry_run:
        print(f"files in gist order: {', '.join(sorted([args.name, *images], key=str.lower))}\n")
        print(rewrite(draft_text, user, "<id>"))
        return

    work = tempfile.mkdtemp(prefix="draft-change-gist.")
    first = os.path.join(work, args.name)
    with open(first, "w") as handle:
        handle.write(draft_text)
    # gh gist create makes a secret gist unless --public is passed.
    url = run("gh", "gist", "create", "--desc", args.description, first).splitlines()[-1]
    gist_id = url.rstrip("/").rsplit("/", 1)[-1]

    repo = os.path.join(work, "repo")
    run("git", "clone", "-q", f"https://gist.github.com/{gist_id}.git", repo)
    for base, path in images.items():
        shutil.copyfile(path, os.path.join(repo, base))
    with open(os.path.join(repo, args.name), "w") as handle:
        handle.write(rewrite(draft_text, user, gist_id))
    if images:
        run("git", "add", "-A", cwd=repo)
        run("git", "commit", "-qm", "Add screenshots", cwd=repo)
        run("git", "push", "-q", "origin", "HEAD", cwd=repo)

    public = run("gh", "api", f"gists/{gist_id}", "--jq", ".public")
    files = run("gh", "api", f"gists/{gist_id}", "--jq", ".files | keys | join(\", \")")
    print(f"public: {public}")
    print(f"files: {files}")
    broken = []
    for base in images:
        code = status(f"https://gist.githubusercontent.com/{user}/{gist_id}/raw/{base}")
        print(f"{base}: {code}")
        if code != 200:
            broken.append(base)
    print(url)
    if public != "false" or broken:
        sys.exit("error: the gist is public or an image doesn't load; fix it before sharing the link")


if __name__ == "__main__":
    main()
