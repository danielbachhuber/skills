"""Coverage of only the lines a change adds or edits.

Reads istanbul's coverage-final.json for each suite and keeps the statements and
branches that start on a line `git diff -U0 <merge base>` adds or edits, plus every
line of untracked files. Run it from the repo root after each suite has written its
coverage-final.json.

  python3 changed-coverage.py --base origin/main \
    --coverage coverage/web/coverage-final.json coverage/server/coverage-final.json \
    --code '\\.(ts|tsx)$' --exclude '\\.test\\.|\\.stories\\.|^stories/' \
    --out /tmp/change-overview/<name>/changed-coverage.json
"""
import argparse, json, os, re, subprocess

p = argparse.ArgumentParser()
p.add_argument("--base", required=True, help="branch the change left, such as origin/main")
p.add_argument("--coverage", nargs="+", required=True, help="coverage-final.json per suite")
p.add_argument("--code", default=r"\.(ts|tsx|js|jsx)$", help="regex for code files")
p.add_argument("--exclude", default=r"\.test\.|\.spec\.|\.stories\.", help="regex for tests, stories, and fixtures")
p.add_argument("--out", required=True, help="where to write the JSON")
a = p.parse_args()

root = os.getcwd()
merge_base = subprocess.check_output(["git", "merge-base", a.base, "HEAD"], text=True).strip()

# Lines each file adds or edits, from the new side of every hunk.
changed, cur = {}, None
for line in subprocess.check_output(["git", "diff", "-U0", merge_base], text=True).splitlines():
    if line.startswith("+++ "):
        cur = None if line == "+++ /dev/null" else line[6:]
    m = re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", line)
    if m and cur:
        start, n = int(m.group(1)), int(m.group(2) or 1)
        changed.setdefault(cur, set()).update(range(start, start + n))
untracked = subprocess.check_output(["git", "ls-files", "-z", "--others", "--exclude-standard"], text=True)
for f in filter(None, untracked.split("\0")):
    with open(f, errors="ignore") as fh:
        changed[f] = set(range(1, sum(1 for _ in fh) + 1))
code = {f: v for f, v in changed.items() if re.search(a.code, f) and not re.search(a.exclude, f)}

# Hits per statement line and per branch, taking the best across suites.
hits, branch_hits = {}, {}
for path in a.coverage:
    if not os.path.exists(path):
        print(f"skipping {path}: not found")
        continue
    for file, d in json.load(open(path)).items():
        rel = os.path.relpath(file, root)
        h = hits.setdefault(rel, {})
        for sid, loc in d["statementMap"].items():
            ln = loc["start"]["line"]
            h[ln] = max(h.get(ln, 0), d["s"][sid])
        bh = branch_hits.setdefault(rel, {})
        for bid, b in d["branchMap"].items():
            for i, loc in enumerate(b["locations"]):
                ln = loc["start"].get("line") or b["loc"]["start"]["line"]
                bh[(bid, i)] = (ln, max(bh.get((bid, i), (ln, 0))[1], d["b"][bid][i]))

out = []
for f, lines in sorted(code.items()):
    h = hits.get(f, {})
    exe = [l for l in sorted(lines) if l in h]
    branches = [v for v in branch_hits.get(f, {}).values() if v[0] in lines]
    out.append({
        "file": f,
        "statements": len(exe),
        "statementsCovered": sum(1 for l in exe if h[l] > 0),
        "statementsMissedLines": [l for l in exe if h[l] == 0],
        "branches": len(branches),
        "branchesCovered": sum(1 for v in branches if v[1] > 0),
        "branchesMissedLines": sorted({v[0] for v in branches if v[1] == 0}),
    })
json.dump(out, open(a.out, "w"), indent=1)
for o in out:
    print(o["file"], f'{o["statementsCovered"]}/{o["statements"]}', o["statementsMissedLines"],
          "branches", f'{o["branchesCovered"]}/{o["branches"]}', o["branchesMissedLines"])
