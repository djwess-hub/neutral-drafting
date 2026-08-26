#!/bin/bash
# Installs the neutral-drafting skills, the book-register output style, and the shared
# rules and lexicon into ~/.claude/. Existing files are left alone unless you pass --force.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
FORCE=0; [ "$1" = "--force" ] && FORCE=1
copy() {
  src="$1"; dst="$2"
  mkdir -p "$(dirname "$dst")"
  if [ -e "$dst" ] && [ "$FORCE" -eq 0 ]; then
    echo "skip (exists): $dst"
  else
    cp "$src" "$dst"; echo "installed:     $dst"
  fi
}
copy "$HERE/claude/output-styles/book-register.md"       "$HOME/.claude/output-styles/book-register.md"
for s in book-draft book-revise book-voice flow-check; do
  copy "$HERE/claude/skills/$s/SKILL.md"                  "$HOME/.claude/skills/$s/SKILL.md"
done
copy "$HERE/claude/skills/flow-check/flow_check.py"       "$HOME/.claude/skills/flow-check/flow_check.py"
copy "$HERE/claude/skills/flow-check/calibrate.py"        "$HOME/.claude/skills/flow-check/calibrate.py"
copy "$HERE/claude/neutral-drafting/no-tells.md"          "$HOME/.claude/neutral-drafting/no-tells.md"
copy "$HERE/claude/neutral-drafting/baseline.json"        "$HOME/.claude/neutral-drafting/baseline.json"
for f in "$HERE"/claude/neutral-drafting/lexicon/*.txt; do
  copy "$f" "$HOME/.claude/neutral-drafting/lexicon/$(basename "$f")"
done
mkdir -p "$HOME/.claude/neutral-drafting/voices"
chmod +x "$HOME/.claude/skills/flow-check/flow_check.py" "$HOME/.claude/skills/flow-check/calibrate.py"
echo
echo "Done. Restart Claude Code, then type /book-draft, /book-revise, /book-voice or /flow-check."
echo "To write every reply in the register, run /output-style and pick 'Book register'. This is optional."
