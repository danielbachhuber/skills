#!/bin/bash
#
# Link every skill in this checkout into ~/.claude/skills, so a skill that
# arrives in a pull is installed without anyone running `ln -s` by hand.
#
# Each skills/<name>/SKILL.md gets a symlink at ~/.claude/skills/<name>
# pointing at its directory here. Because the link points at the checkout, a
# pull that changes an existing skill needs nothing; only new and deleted
# skills drift.
#
# Usage:
#   sync.sh            report drift and apply it
#   sync.sh --check    report drift and change nothing
#
# --check stays fast and offline and prints nothing when everything is
# current, so a scheduled pull that adds no skill stays quiet.
#
# What it changes:
#   - links a skill that has no entry in ~/.claude/skills yet
#   - removes a link into this checkout whose skill no longer exists
#
# What it leaves alone, and reports: an entry with a skill's name that is a
# real directory or points somewhere else. Someone put it there on purpose.

set -euo pipefail

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
TARGET="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"

CHECK_ONLY=no
case "${1:-}" in
  --check) CHECK_ONLY=yes ;;
  "") ;;
  *) echo "usage: sync.sh [--check]" >&2; exit 2 ;;
esac

missing=()
stale=()
conflicts=()

for skill_md in "$DIR"/skills/*/SKILL.md; do
  [ -f "$skill_md" ] || continue
  source="$(dirname "$skill_md")"
  name="$(basename "$source")"
  link="$TARGET/$name"

  if [ -L "$link" ]; then
    [ "$(readlink "$link")" = "$source" ] && continue
    conflicts+=("$name: points to $(readlink "$link")")
  elif [ -e "$link" ]; then
    conflicts+=("$name: is not a symlink")
  else
    missing+=("$name")
  fi
done

if [ -d "$TARGET" ]; then
  for link in "$TARGET"/*; do
    [ -L "$link" ] || continue
    case "$(readlink "$link")" in
      "$DIR"/skills/*) [ -f "$link/SKILL.md" ] || stale+=("$(basename "$link")") ;;
    esac
  done
fi

# A conflict is reported only on a full run. It needs a person, not this
# script, so --check would otherwise send every scheduled run here for nothing.
if [ "${#missing[@]}" -eq 0 ] && [ "${#stale[@]}" -eq 0 ]; then
  if [ "$CHECK_ONLY" = no ]; then
    for line in ${conflicts[@]+"${conflicts[@]}"}; do echo "  left alone  $line"; done
    echo "skills: everything is linked."
  fi
  exit 0
fi

for name in ${missing[@]+"${missing[@]}"}; do echo "  not linked  $name"; done
for name in ${stale[@]+"${stale[@]}"}; do echo "  stale link  $name (its skill was deleted)"; done
for line in ${conflicts[@]+"${conflicts[@]}"}; do echo "  left alone  $line"; done

if [ "$CHECK_ONLY" = yes ]; then
  echo "Run: ${DIR}/sync.sh"
  exit 0
fi

mkdir -p "$TARGET"
for name in ${missing[@]+"${missing[@]}"}; do
  ln -s "$DIR/skills/$name" "$TARGET/$name"
  echo "==> linked $name"
done
for name in ${stale[@]+"${stale[@]}"}; do
  rm "$TARGET/$name"
  echo "==> unlinked $name"
done
