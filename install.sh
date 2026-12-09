#!/usr/bin/env bash
set -euo pipefail

PETER_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

chmod +x "$PETER_ROOT/scripts/peter.py" "$PETER_ROOT/scripts/visual_capture.py" "$PETER_ROOT/scripts/build_portable.py"

python3 "$PETER_ROOT/scripts/build_portable.py"

link_skill() {
  local target_dir="$1"
  local label="$2"
  mkdir -p "$(dirname "$target_dir")"
  if [ -L "$target_dir" ] || [ -e "$target_dir" ]; then
    rm -rf "$target_dir"
  fi
  ln -s "$PETER_ROOT" "$target_dir"
  echo "  ✅ $label → $target_dir"
}

echo ""
echo "╭────────────────────────────────────────────────────────────────────╮"
echo "│ 🕷️ PETER // INSTALLATION                                           │"
echo "╰────────────────────────────────────────────────────────────────────╯"

link_skill "$HOME/.agents/skills/peter" "Antigravity / Codex (Universal)"
link_skill "$HOME/.claude/skills/peter" "Claude Code"

mkdir -p "$HOME/.local/bin"
ln -sf "$PETER_ROOT/scripts/peter.py" "$HOME/.local/bin/peter"
echo "  ✅ Terminal-CLI          → $HOME/.local/bin/peter"
echo "  ✅ Grok / Web-Prompt     → $PETER_ROOT/dist/peter-portable-prompt.md"
echo ""
echo "💡 Hinweis: Falls 'peter' im Terminal nicht direkt gefunden wird, prüfe ob \$HOME/.local/bin im PATH ist."
echo "🕷️ Fertig! Starte in jedem App-Projekt mit: „Peter, prüfe diese App für den Release.“"
