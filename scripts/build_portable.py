#!/usr/bin/env python3
"""
Generates dist/peter-portable-prompt.md – a single self-contained prompt/instruction
file for Grok, Claude App/Projects, ChatGPT, or any chat without local skill loading.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


def strip_frontmatter(md: str) -> str:
    return re.sub(r"^---\n.*?\n---\n+", "", md, count=1, flags=re.DOTALL)


def main() -> int:
    DIST.mkdir(parents=True, exist_ok=True)
    skill_body = strip_frontmatter((ROOT / "SKILL.md").read_text(encoding="utf-8"))
    ref_files = [
        ("Feature-Lebenszyklen (Kontextbezogen)", ROOT / "references" / "feature-lifecycles.md"),
        ("Design, UX & Anti-Slop", ROOT / "references" / "design-ux-checklist.md"),
        ("Spiele-Prüfkatalog (iOS & Cross-Platform)", ROOT / "references" / "game-readiness.md"),
        ("Apple App Store & macOS", ROOT / "references" / "store-rules-apple.md"),
        ("Universelle Store-Regeln", ROOT / "references" / "store-rules-universal.md"),
        ("App-Update-Prüfkatalog", ROOT / "references" / "update-checks.md"),
    ]

    parts = [
        "# 🕷️ PETER // Portabler Prompt (Grok / Claude App / Web-Chats)",
        "",
        "> Kopiere diese Datei als System-/Projekt-Anweisung (z. B. in Grok, Claude Projects oder ChatGPT) oder füge sie zu Beginn eines Chats ein.",
        "",
        skill_body.strip(),
        "",
        "---",
        "",
        "## Hinweis für Web-Chats ohne lokale Shell",
        "- Da du keine lokale Python-CLI ausführen kannst, gib am Ende von Phase 4 zusätzlich einen kopierbaren **Markdown-Report** (als Codeblock) aus und biete auf Wunsch eine eigenständige **Single-File-HTML-Dashboard-Datei** an.",
        "- Kennzeichne den Modus im Banner ehrlich als `[🧪 CODE-CHECK]` (oder `[📸 TEILWEISE VISUELL]`, falls der Nutzer Screenshots hochlädt).",
        "",
        "---",
        "",
        "# Integrierte Prüfkataloge",
        "",
    ]

    for title, path in ref_files:
        parts.append(f"## Referenz: {title}")
        parts.append(path.read_text(encoding="utf-8").strip())
        parts.append("")

    out = DIST / "peter-portable-prompt.md"
    out.write_text("\n".join(parts).strip() + "\n", encoding="utf-8")
    print(f"📦 Portables Prompt-Pack erzeugt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
