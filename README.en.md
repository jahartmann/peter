<div align="center">

<img src="assets/banner.svg" alt="Peter // Release and Update Check" width="100%" />

<p>
  <a href="README.md">🇩🇪 Deutsch</a> · <strong>🇬🇧 English</strong>
</p>

</div>

---

## Why I built this

If you build apps on your own, you probably know the trap: several projects sit at 80 or 90 percent on your drive, never published. Either you get stuck adding side features forever trying to make v1.0 perfect, or you realize last minute that account deletion is missing, dark mode contrast is broken, or the main feature is still too thin to stand on its own.

That is what **Peter** is for (named after Peter Parker). It is a practical skill for **Antigravity, Claude Code, Codex, and Grok**, bundled with a small interactive terminal menu and a local live webview.

<div align="center">
  <img src="assets/dashboard-preview.png" alt="Peter Live Webview" width="100%" />
</div>

---

## What Peter actually checks

Peter does not rubber-stamp half-baked builds, and it does not drown you in wishlists either:

1. **Project brief & targeted follow-up questions:** Auto-detects whether your project is an **app or a game** (and initial release vs. update), reading main goal, features, audience, and stack from code. Asks 2 to 4 short questions only when genuinely needed.
2. **Compact 6-point scorecard:** Scores *core goal / gameplay loop, own angle / content depth, contextual feature completeness, design & anti-slop, focus vs. bloat,* and *store survival chances*.
3. **Contextual feature depth (never rigid):** Evaluates every feature based on what *this specific app or game* actually requires (e.g. full password lifecycle + account deletion for email auth, whereas an offline iOS game needs savegame integrity, auto-pause on phone calls/control center, and hardware mute switch respect).
4. **iOS Game Readiness & Anti-Slop Design:**
   - **For games:** Checks core loop feel (haptics, audio, hit feedback), Dynamic Island / safe areas, and warns honestly if content is still at tech-demo level (Apple Guideline 4.2 risk).
   - **Against broken & AI-slop design:** Flags layout defects, poor contrast, random neon gradients, nested box clutter, or mismatched game assets in code and real simulator/browser screenshots.
5. **Balanced in both directions:** Pushes premature bloat to `v1.1+` (`Web-wrap`), calls out under-built core features honestly, and tells you clearly when to stop tweaking and ship.
6. **Initial releases, updates & dual-session live sync:** Checks `git tag` diffs, schema migrations, and Store Release Notes; ticks off items live in `peter web` when a second coding session runs `peter check B-01`.

---

## Installation

### Add via Git URL in your Agent Skill Library
```text
https://github.com/jahartmann/peter
```
*(Or via Skills CLI: `npx skills add jahartmann/peter`)*

### Local install with the `peter` terminal tool
```bash
git clone https://github.com/jahartmann/peter.git
cd peter && ./install.sh
```
Links Peter for **Antigravity / Codex** (`~/.agents/skills/peter`), **Claude Code** (`~/.claude/skills/peter`), and adds the `peter` command.
For **Grok** or browser-only chats, use [`dist/peter-portable-prompt.md`](dist/peter-portable-prompt.md).

---

## Commands (Chat & Terminal)

| Action | Input |
| :--- | :--- |
| **Start in AI chat** | `/peter` *(or: `Peter, check this app for release.`)* |
| **Interactive terminal menu** | `peter` |
| **Open live browser webview** | `peter web` |
| **Read current & past reports in terminal** | `peter read` *(history: `peter read --history`)* |
| **Copy handoff for a coding agent** | `peter handoff --agent claude --copy` *(also `codex`, `antigravity`, `grok`)* |
| **Tick off a finished item** | `peter check B-01` |
| **Save snapshot + PDF to history** | `peter snapshot --pdf` |
| **Run with sample data** | `peter demo && peter web` *(game: `peter demo --game` · update: `peter demo --update`)* |
| **Update Peter** | `peter update` |
| **Small Easter egg** | `peter pizza` |

All local state, exports (`.md` for AI, `.pdf` for yourself), and history live in `.peter/` (with its own `.gitignore`) and can be removed anytime via `peter clean`.

<details>
<summary><strong>🕸️ Quick glossary (What do Tingle, Bugle, Web-wrap & Co. mean?)</strong></summary>

<br />

Peter uses a few Spider-Man terms as shorthand labels across reports and the UI:

| Term | Technical meaning |
| :--- | :--- |
| **🕸️ Web-Scan (`Netz-Scan`)** | Initial code pass reading stack, feature inventory, target audience, and app version. |
| **⚡ Peter-Tingle** | Triggers when the app drifts away from its main goal, lacks core substance, or hits a hard store blocker. |
| **📸 Bugle-Test** | Live runtime check with real screenshots from the iOS Simulator, macOS, or browser (inspired by the *Daily Bugle* demanding real photos instead of claims). |
| **✂️ Web-wrap (`Einspinnen`)** | Cleanly hiding or feature-flagging a half-finished side feature for the current release so you can ship now. |
| **🎨 Design-Slop** | Generic AI/template look (random neon gradients, triple-nested cards, clashing game assets vs. UI) or broken layouts. |
| **📉 Too Thin (`Zu dünn`)** | Content or feature depth is not yet enough for real users or Apple Guideline 4.2 and needs to be built out before launch. |
| **🚨 Mysterio Illusion** | UI looks finished on the surface, but is backed by a `TODO` alert, mock data, or test keys. |
| **🕸️ Web Tear (`Riss im Netz`)** | Dead button, broken route, or infinite loading spinner without error handling. |
| **🍕 Pizza Time** | 100% ready to ship: `0` blockers and `0` open decisions left. |

</details>

---

<div align="center">
  <sub>Built for shipping real projects · <a href="LICENSE">MIT License</a> · <a href="README.md">Deutsche Version</a></sub>
</div>
