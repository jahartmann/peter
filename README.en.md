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

1. **Project brief & targeted follow-up questions:** It reads your main goal, existing features, audience, and stack straight from the code. If anything important is unclear before the deep scan, it asks 2 to 4 short questions.
2. **Compact 6-point scorecard:** Keeps the report short while scoring what matters: *core goal hit, own angle/hook, end-to-end feature depth, everyday UI polish, focus vs. bloat,* and *real store survival chances*.
3. **Honest in both directions:**
   - Side features that are too much for the current release get pushed to later updates (`v1.1+`) or cleanly hidden (`Web-wrap`).
   - If the core itself is still too thin or lacks any own angle (building another to-do or timer app is completely fine as long as it brings its own twist), Peter tells you directly what is missing in the core.
   - Once the app is genuinely round and good enough, Peter tells you clearly: **Stop tweaking, ship it.**
4. **Tests the running app when possible:** Boots apps in the **iOS Simulator (`xcrun simctl`)**, as a macOS build, or in a **browser** to inspect real screens instead of only guessing from source files.
5. **Works for initial releases and app updates:** Detects `git tag` and app versions automatically, checks data/schema migrations for existing users, and drafts clean Store Release Notes.
6. **Two sessions side by side:** Leave `peter web` open in one window while a second coding session works through `.peter/HANDOFF.md`. When that agent runs `peter check B-01`, the item ticks off live in the browser.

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
| **Run with sample data** | `peter demo && peter web` *(update mode: `peter demo --update`)* |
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
| **🚨 Mysterio Illusion** | UI looks finished on the surface, but is backed by a `TODO` alert, mock data, or test keys. |
| **🕸️ Web Tear (`Riss im Netz`)** | Dead button, broken route, or infinite loading spinner without error handling. |
| **🍕 Pizza Time** | 100% ready to ship: `0` blockers and `0` open decisions left. |

</details>

---

<div align="center">
  <sub>Built for shipping real projects · <a href="LICENSE">MIT License</a> · <a href="README.md">Deutsche Version</a></sub>
</div>
