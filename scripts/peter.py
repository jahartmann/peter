#!/usr/bin/env python3
"""
Peter – Friendly Neighborhood Release-Coach CLI & Interactive TUI (v1.3)
Zero-dependency Python 3 engine:
- Expanded modular HUD + docked Control Deck in Terminal
- Interactive arrow-key Terminal TUI (`peter` / `peter tui`)
- Terminal Report & History Reader (`peter read`)
- Agent-tailored Handoff + Clipboard Copy (`peter handoff`)
- Live-Sync Browser Cockpit (`peter web` / `peter serve --open`)
- Markdown, Handoff & Headless-PDF Exports + Self-Update (`peter update`)
"""

from __future__ import annotations

import argparse
import base64
import datetime
import html
import json
import mimetypes
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import unquote

VERSION = "1.5.0"
SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
TEMPLATE_PATH = SKILL_ROOT / "templates" / "dashboard.html"

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
    shutil.which("chromium-browser") or "",
]

PARKER_QUOTES = [
    "„Große Features bringen große Wartungspflicht.“",
    "„J. Jonah Jameson will keine Ausreden, er will Screenshots.“",
    "„Parker-Regel #1: Erst die Schema-Migration testen, dann schwingen.“",
    "„Web-Fluid-Druck: 100 %. Keine offenen Mysterio-TODOs im Release.“",
    "„Lieber ein kleines Netz, das trägt, als zehn halbe Fäden im Wind.“",
]

SPIDER_ART = r"""
               ╭───────────────────────────────────────────╮
               │      ╱╲   ╲╲   🕷️ PARKER OPS   ╱╱   ╱╲     │
               │     ╱  ╲___╲╲_  DIAGNOSTICS  _╱╱___╱  ╲    │
               │         ╱  ╱  ╭───────────╮  ╲  ╲         │
               │        ╱  ╱   │ TINGLE ON │   ╲  ╲        │
               │               ╰───────────╯               │
               ╰───────────────────────────────────────────╯
"""


class Ansi:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[38;5;203m"
    YELLOW = "\033[38;5;221m"
    GREEN = "\033[38;5;114m"
    BLUE = "\033[38;5;111m"
    CYAN = "\033[38;5;81m"
    MAGENTA = "\033[38;5;177m"
    GRAY = "\033[38;5;245m"
    WHITE = "\033[97m"
    BG_SEL = "\033[48;5;236m"


def paint(text: str, color: str, use_color: bool = True) -> str:
    return f"{color}{text}{Ansi.RESET}" if use_color else text


def vis_len(s: str) -> int:
    """Approximate terminal cell width ignoring ANSI escapes."""
    clean = re.sub(r"\x1b\[[0-9;]*m", "", s)
    w = 0
    for ch in clean:
        cp = ord(ch)
        if cp in (0xFE0F, 0x200D):
            continue
        elif cp >= 0x1F300 or cp in (0x26A1, 0x2705, 0x26A0, 0x274C, 0x2753, 0x2B06, 0x2702, 0x2328):
            w += 2
        elif cp in (0x3010, 0x3011):  # 【 】
            w += 2
        else:
            w += 1
    return w


def pad_box_line(content: str, inner_width: int = 74) -> str:
    cur = vis_len(content)
    if cur < inner_width:
        return content + (" " * (inner_width - cur))
    return content


def now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).astimezone().isoformat(timespec="seconds")


def now_stamp() -> str:
    return datetime.datetime.now().strftime("%Y%m%d-%H%M%S")


def get_peter_dir(project_dir: Path) -> Path:
    return project_dir / ".peter"


def get_report_path(project_dir: Path) -> Path:
    return get_peter_dir(project_dir) / "report.json"


def get_history_dir(project_dir: Path) -> Path:
    return get_peter_dir(project_dir) / "history"


def ensure_peter_dir(project_dir: Path) -> Path:
    pdir = get_peter_dir(project_dir)
    pdir.mkdir(parents=True, exist_ok=True)
    (pdir / "screenshots").mkdir(parents=True, exist_ok=True)
    (pdir / "history").mkdir(parents=True, exist_ok=True)
    gitignore = pdir / ".gitignore"
    if not gitignore.exists():
        gitignore.write_text("# Automatisch von Peter angelegt – hält das App-Repo sauber\n*\n", encoding="utf-8")
    return pdir


def load_report(project_dir: Path) -> Dict[str, Any]:
    rpath = get_report_path(project_dir)
    if not rpath.exists():
        raise FileNotFoundError(
            f"Kein Peter-Report gefunden unter {rpath}. Starte `peter` (Menü), `peter init` oder `peter demo`."
        )
    data = json.loads(rpath.read_text(encoding="utf-8"))
    data.setdefault("questions", [])
    return data


def save_report(project_dir: Path, data: Dict[str, Any], sync_exports: bool = True) -> Path:
    ensure_peter_dir(project_dir)
    data.setdefault("meta", {})
    data.setdefault("questions", [])
    data["meta"]["updated_at"] = now_iso()
    rpath = get_report_path(project_dir)
    rpath.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if sync_exports:
        pdir = get_peter_dir(project_dir)
        (pdir / "report.md").write_text(generate_markdown(data), encoding="utf-8")
        (pdir / "HANDOFF.md").write_text(generate_handoff(data), encoding="utf-8")
    return rpath


def load_history(project_dir: Path) -> List[Dict[str, Any]]:
    idx_path = get_history_dir(project_dir) / "index.json"
    if not idx_path.exists():
        return []
    try:
        entries = json.loads(idx_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []
    pdir = get_peter_dir(project_dir)
    for entry in entries:
        jrel = entry.get("files", {}).get("json")
        if jrel and "snapshot_report" not in entry:
            jpath = pdir / jrel
            if jpath.exists():
                try:
                    snap_data = json.loads(jpath.read_text(encoding="utf-8"))
                    for sc in snap_data.get("screenshots", []):
                        sc.pop("data_uri", None)
                    entry["snapshot_report"] = snap_data
                except Exception:
                    pass
    return entries


def save_history(project_dir: Path, entries: List[Dict[str, Any]]) -> None:
    ensure_peter_dir(project_dir)
    clean_entries = []
    for e in entries[:30]:
        copy_e = dict(e)
        copy_e.pop("snapshot_report", None)
        clean_entries.append(copy_e)
    idx_path = get_history_dir(project_dir) / "index.json"
    idx_path.write_text(json.dumps(clean_entries, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def compute_metrics(report: Dict[str, Any]) -> Dict[str, Any]:
    items = report.get("items", [])
    drifts = report.get("concept_check", {}).get("drift_corrections", [])
    questions = report.get("questions", [])

    blockers = [i for i in items if i.get("severity") == "blocker"]
    unrund = [i for i in items if i.get("severity") == "unrund"]
    later = [i for i in items if i.get("severity") == "later"]

    open_blockers = [i for i in blockers if i.get("status", "open") == "open"]
    open_unrund = [i for i in unrund if i.get("status", "open") == "open"]
    open_drifts = [d for d in drifts if d.get("status", "open") == "open"]
    open_questions = [q for q in questions if q.get("status", "open") == "open"]

    total_weight = len(blockers) * 10 + len(unrund) * 5 + len(drifts) * 6
    open_weight = len(open_blockers) * 10 + len(open_unrund) * 5 + len(open_drifts) * 6

    if total_weight == 0:
        score = 100
    else:
        score = round(((total_weight - open_weight) / total_weight) * 100)
        if open_blockers and score == 100:
            score = 99

    pizza_time = len(open_blockers) == 0 and len(open_unrund) == 0 and len(open_drifts) == 0

    return {
        "score": score,
        "pizza_time": pizza_time,
        "blockers_total": len(blockers),
        "blockers_open": len(open_blockers),
        "unrund_total": len(unrund),
        "unrund_open": len(open_unrund),
        "drifts_total": len(drifts),
        "drifts_open": len(open_drifts),
        "questions_open": len(open_questions),
        "questions_total": len(questions),
        "later_total": len(later),
    }


def spider_sense_line(m: Dict[str, Any]) -> str:
    if m["pizza_time"]:
        return "🍕 PIZZA TIME! Alles rund, keine Blocker offen. Jetzt nichts mehr dranbauen, raus in den Store!"
    score = m["score"]
    if score < 40:
        return f"⚡ Peter-Tingle: Noch {m['blockers_open']} Pflichtpunkte offen, bevor der Release steht."
    if score < 80:
        return "🕸️ Netz trägt fast: Kern steht größtenteils, noch die offenen Kanten glätten."
    return "🏙️ Endspurt in Queens: Nur noch Kleinigkeiten vor dem Upload."


def pick_parker_quote(report: Dict[str, Any]) -> str:
    idx = (report.get("meta", {}).get("iteration", 1) + len(report.get("items", []))) % len(PARKER_QUOTES)
    return PARKER_QUOTES[idx]


def progress_bar(score: int, width: int = 14) -> str:
    filled = round((score / 100) * width)
    return "█" * filled + "░" * (width - filled)


def audit_mode_badge(mode: str) -> str:
    return {
        "live_verified": "📸 LIVE-CHECK",
        "partial_visual": "📸 TEIL-VISUELL",
        "code_only": "🧪 CODE-CHECK",
    }.get(mode, "🧪 CODE-CHECK")


def easter_egg_prefix(tag: Optional[str]) -> str:
    return {
        "mysterio_illusion": "🚨 Mysterio-Illusion: ",
        "web_tear": "🕸️ Riss im Netz: ",
        "store_gate": "🏪 Store-Gate: ",
        "slop_alert": "🎨 Design-Slop: ",
        "thin_content": "📉 Zu dünn: ",
    }.get(tag or "", "")


def format_phase_stepper(phase: str, pizza_time: bool, use_color: bool = True) -> str:
    active_idx = 4 if pizza_time else {"scan": 1, "questions": 1, "drift": 2, "audit": 3, "report": 4, "ready": 4}.get(phase, 4)
    steps = [
        (1, "1 🕸️ Scan"),
        (2, "2 ⚡ Tingle"),
        (3, "3 📸 Bugle"),
        (4, "4 🗽 Ready"),
    ]
    parts = []
    for idx, label in steps:
        if idx == active_idx:
            col = Ansi.GREEN if pizza_time else Ansi.BOLD + Ansi.WHITE
            parts.append(paint(f"[{label}]", col, use_color))
        elif idx < active_idx:
            parts.append(paint(f"✓ {label}", Ansi.GREEN, use_color))
        else:
            parts.append(paint(label, Ansi.DIM, use_color))
    arrow = paint(" ──▶ ", Ansi.GRAY, use_color)
    return arrow.join(parts)


def render_hud(report: Dict[str, Any], history_count: int = 0, use_color: bool = True) -> List[str]:
    W = 74
    m = compute_metrics(report)
    meta = report.get("meta", {})
    app_name = meta.get("app_name", "Unbenannte App")
    stores = ", ".join(meta.get("target_stores", [])) or "Universal"
    badge = audit_mode_badge(meta.get("audit_mode", "code_only"))
    rel_type = meta.get("release_type", "initial")
    kind_icon = "🎮 " if meta.get("app_kind") in ("game", "hybrid") else ""
    if rel_type == "update":
        rel_tag = f"{kind_icon}🔄 UPDATE {meta.get('base_version') or 'alt'}→{meta.get('target_version') or 'neu'}"
    else:
        rel_tag = f"{kind_icon}🆕 RELEASE {meta.get('target_version') or 'v1.0'}"

    border_col = Ansi.GREEN if m["pizza_time"] else Ansi.RED
    b_top = paint(f"╭{'─' * W}╮", border_col, use_color)
    b_mid = paint(f"├{'─' * W}┤", border_col, use_color)
    b_bot = paint(f"╰{'─' * W}╯", border_col, use_color)
    side = paint("│", border_col, use_color)

    title_l = paint(f" 🕷️ PETER v{VERSION} // {app_name[:24]}", Ansi.BOLD + Ansi.WHITE, use_color)
    tags_r = paint(f"[{rel_tag}] [{badge}] ", Ansi.CYAN, use_color)
    gap = max(1, W - vis_len(title_l) - vis_len(tags_r))
    row1 = side + pad_box_line(title_l + (" " * gap) + tags_r, W) + side

    stepper = " 🧭 " + format_phase_stepper(meta.get("phase", "report"), m["pizza_time"], use_color)
    row2 = side + pad_box_line(stepper, W) + side

    score_col = Ansi.GREEN if m["pizza_time"] else (Ansi.YELLOW if m["score"] >= 65 else Ansi.RED)
    bar_str = paint(f"[{progress_bar(m['score'])}] {m['score']:3d} %", score_col, use_color)
    row3_inner = f" 📊 Store-Reife : {bar_str}  ·  Ziel: {stores[:22]}"
    row3 = side + pad_box_line(row3_inner, W) + side

    telem = (
        f" 📡 Telemetrie  : 🔴 {m['blockers_open']}/{m['blockers_total']} Blocker · "
        f"🟡 {m['unrund_open']}/{m['unrund_total']} Unrund · "
        f"⚡ {m['drifts_open']} Drift · 🗂️ {history_count} Runs"
    )
    row4 = side + pad_box_line(paint(telem, Ansi.WHITE, use_color), W) + side

    sense = f" {spider_sense_line(m)}"
    sense_col = Ansi.BOLD + Ansi.GREEN if m["pizza_time"] else Ansi.YELLOW
    row5 = side + pad_box_line(paint(sense[:72], sense_col, use_color), W) + side

    return [b_top, row1, b_mid, row2, row3, row4, row5, b_bot]


def render_control_deck(report: Dict[str, Any], use_color: bool = True) -> List[str]:
    W = 74
    c = Ansi.GRAY
    side = paint("│", c, use_color)
    top_label = "─ 🎛️ PETER · KONTROLL-MODUL & SCHNELLWAHL "
    top = paint("╭" + top_label + ("─" * max(1, W - vis_len(top_label))) + "╮", c, use_color)

    cmds = [
        ("⌨️  peter", "Interaktives Terminal-Cockpit (TUI) öffnen"),
        ("🖥️  peter web", "Live-Webview im Browser starten (Echtzeit)"),
        ("📖  peter read", "Aktuellen & vergangene Berichte lesen"),
        ("🤖  peter handoff --copy", "Fix-Handoff für Claude / Codex / AGY"),
        ("✅  peter check <ID>", "Erledigten Punkt live abhaken (z. B. B-01)"),
        ("⬆️  peter update", "Peter direkt über GitHub aktualisieren"),
    ]
    rows = [top]
    for cmd, desc in cmds:
        cmd_pad = cmd + (" " * max(1, 26 - vis_len(cmd)))
        line = f"  {paint(cmd_pad, Ansi.CYAN + Ansi.BOLD, use_color)}{paint(desc, Ansi.DIM, use_color)}"
        rows.append(side + pad_box_line(line, W) + side)

    quote = pick_parker_quote(report)
    foot_label = f"─ 🕸️ {quote[:66]} "
    bot = paint("╰" + foot_label + ("─" * max(1, W - vis_len(foot_label))) + "╯", c, use_color)
    rows.append(bot)
    return rows


def score_dots(val: int) -> str:
    v = max(1, min(5, int(val or 1)))
    return ("●" * v) + ("○" * (5 - v))


def render_terminal(report: Dict[str, Any], history_count: int = 0, use_color: bool = True, include_deck: bool = True) -> str:
    meta = report.get("meta", {})
    profile = report.get("profile", {})
    concept = report.get("concept_check", {})
    scorecard = report.get("scorecard", {})
    rel_type = meta.get("release_type", "initial")

    lines: List[str] = []
    lines.extend(render_hud(report, history_count=history_count, use_color=use_color))
    lines.append("")

    # Steckbrief
    lines.append(paint("📋 01 · APP-STECKBRIEF", Ansi.BOLD + Ansi.BLUE, use_color))
    lines.append(f"  🎯 Hauptfunktion : {profile.get('main_function', '-')}")
    lines.append(f"  👥 Zielgruppe    : {profile.get('target_audience', '-')}")
    if meta.get("detected_stack"):
        lines.append(f"  🛠️ Stack         : {', '.join(meta['detected_stack'])}")
    other = profile.get("other_features", [])
    if other:
        status_de = {"complete": "Komplett", "partial": "Teilweise", "stub": "Entwurf", "cut_for_v1": "Eingesponnen"}
        feat_names = ", ".join(f"{f.get('name')} ({status_de.get(f.get('status', ''), f.get('status', '?'))})" for f in other)
        lines.append(f"  🧩 Funktionen    : {feat_names}")
    lines.append("")

    # Einschätzungsbogen
    dims = scorecard.get("dimensions", [])
    if dims or scorecard.get("verdict"):
        lines.append(paint("🧭 02 · EINSCHÄTZUNGSBOGEN (PRODUKT & REIFE)", Ansi.BOLD + Ansi.WHITE, use_color))
        for d in dims:
            sc = int(d.get("score", 3))
            col = Ansi.GREEN if sc >= 4 else (Ansi.YELLOW if sc == 3 else Ansi.RED)
            dots = paint(f"{score_dots(sc)} ({sc}/5)", col, use_color)
            lbl = (d.get("label", "-") + ":").ljust(22)
            lines.append(f"  {lbl} {dots}  {d.get('note', '')}")
        if scorecard.get("verdict"):
            lines.append(paint(f"  👉 Fazit: {scorecard['verdict']}", Ansi.CYAN, use_color))
        lines.append("")

    upd = report.get("update_info")
    if rel_type == "update" and upd:
        lines.append(paint("🔄 02 · UPDATE-CHECK (DIFF, MIGRATION & STORE-NOTES)", Ansi.BOLD + Ansi.CYAN, use_color))
        if upd.get("changed_summary"):
            lines.append(f"  📝 Änderungen    : {upd['changed_summary']}")
        lines.append(f"  🗄️ Migration     : [{upd.get('migration_risk', 'none').upper()}] {upd.get('migration_notes', '-')}")
        if upd.get("version_bumped") is not None:
            lines.append(f"  🔢 Version/Build : {'✅ Hochgezählt' if upd.get('version_bumped') else '⚠️ Vor Upload noch hochzählen'}")
        lines.append("")

    open_qs = [q for q in report.get("questions", []) if q.get("status", "open") == "open"]
    if open_qs:
        lines.append(paint("❓ OFFENE RÜCKFRAGEN VOR GROSSSCAN", Ansi.BOLD + Ansi.CYAN, use_color))
        for q in open_qs:
            lines.append(f"  • [{q.get('id')}] {q.get('question')}")
        lines.append("")

    drifts = concept.get("drift_corrections", [])
    if drifts:
        lines.append(paint("⚡ PETER-TINGLE · KONZEPT-TREUE", Ansi.BOLD + Ansi.MAGENTA, use_color))
        for d in drifts:
            mark = "✅" if d.get("status") != "open" else "•"
            lines.append(f"  {mark} [{d.get('id')}] {d.get('title')}")
            lines.append(f"      Empfehlung : {d.get('recommendation')}")
        lines.append("")

    blockers = [i for i in report.get("items", []) if i.get("severity") == "blocker"]
    lines.append(paint("🔴 RELEASE-BLOCKER (Muss auf 0 vor Store-Upload)", Ansi.BOLD + Ansi.RED, use_color))
    if not blockers:
        lines.append("  ✅ Keine Release-Blocker gefunden.")
    else:
        for b in blockers:
            mark = "✅" if b.get("status") != "open" else "•"
            lines.append(f"  {mark} [{b.get('id')}] {easter_egg_prefix(b.get('easter_egg_tag'))}{b.get('title')}")
            lines.append(f"      {b.get('description')}")
            if b.get("location"):
                lines.append(paint(f"      📍 {b.get('location')}", Ansi.DIM, use_color))
    lines.append("")

    unrund = [i for i in report.get("items", []) if i.get("severity") == "unrund"]
    lines.append(paint("🟡 UNRUND · ENTSCHEIDUNG ([A] 🛠️ Fertigbauen ODER [B] ✂️ Einspinnen)", Ansi.BOLD + Ansi.YELLOW, use_color))
    if not unrund:
        lines.append("  ✅ Alle bestehenden Features wirken in sich rund.")
    else:
        for u in unrund:
            mark = "✅" if u.get("status") != "open" else "•"
            dec = {"finish": " [→ 🛠️ Fertigbauen]", "cut": " [→ ✂️ Einspinnen]"}.get(u.get("decision", ""), " [⏳ Offen]")
            lines.append(f"  {mark} [{u.get('id')}] {u.get('title')}{dec}")
            if u.get("option_finish"):
                lines.append(f"      ├─ [A] {u.get('option_finish')}")
            if u.get("option_cut"):
                lines.append(f"      └─ [B] {u.get('option_cut')}")
    lines.append("")

    later = [i for i in report.get("items", []) if i.get("severity") == "later"]
    if later:
        lines.append(paint("🟢 SPÄTERE UPDATES (v1.1+ / Jetzt bewusst weglassen)", Ansi.BOLD + Ansi.GREEN, use_color))
        for s in later:
            lines.append(f"  • [{s.get('id')}] {s.get('title')}: {s.get('description')}")
        lines.append("")

    if include_deck:
        lines.extend(render_control_deck(report, use_color=use_color))
    return "\n".join(lines)


def generate_handoff(report: Dict[str, Any], target_agent: str = "universal") -> str:
    """Generates .peter/HANDOFF.md or agent-specific handoff prompt."""
    m = compute_metrics(report)
    meta = report.get("meta", {})
    app_name = meta.get("app_name", "App")
    agent_labels = {
        "claude": "Claude Code",
        "codex": "OpenAI Codex",
        "antigravity": "Google Antigravity",
        "grok": "Grok",
        "universal": "KI-Coding-Sitzung",
    }
    agent_title = agent_labels.get(target_agent, "KI-Coding-Sitzung")

    out: List[str] = [
        f"# 🤖 Peter Fix-Handoff für {agent_title} ({app_name})",
        "",
        f"> **Store-Reife:** `{m['score']} %` · **Modus:** `{'Update' if meta.get('release_type') == 'update' else 'Erst-Release'}` · **Iteration:** `#{meta.get('iteration', 1)}`",
        ">",
        "> **Auftrag:** Arbeite die offenen Punkte unten sauber ab. Keine ungefragten Zusatzfeatures einbauen.",
    ]
    if target_agent != "grok":
        out.extend([
            "> **Live-Sync mit Peters Cockpit:** Hake jeden erledigten Punkt direkt im Terminal ab:",
            "> ```bash",
            f"> peter check <ID> --by \"{agent_title}\"",
            "> ```",
        ])
    out.append("")

    open_drifts = [d for d in report.get("concept_check", {}).get("drift_corrections", []) if d.get("status") == "open"]
    if open_drifts:
        out.append("## ⚡ Konzept-Kurskorrekturen")
        for d in open_drifts:
            out.append(f"- [ ] **`{d.get('id')}` {d.get('title')}**")
            if d.get("location"):
                out.append(f"  - Datei/Ort: `{d.get('location')}`")
            out.append(f"  - Aktion: {d.get('recommendation')}")
        out.append("")

    open_blockers = [i for i in report.get("items", []) if i.get("severity") == "blocker" and i.get("status") == "open"]
    out.append(f"## 🔴 Release-Blocker ({len(open_blockers)} offen)")
    if not open_blockers:
        out.append("- ✅ Keine offenen Blocker.")
    else:
        for b in open_blockers:
            out.append(f"- [ ] **`{b.get('id')}` {b.get('title')}** (`{b.get('category')}`)")
            out.append(f"  - Problem: {b.get('description')}")
            if b.get("location"):
                out.append(f"  - Fundort: `{b.get('location')}`")
            if b.get("option_finish"):
                out.append(f"  - Lösung: {b.get('option_finish')}")
    out.append("")

    open_unrund = [i for i in report.get("items", []) if i.get("severity") == "unrund" and i.get("status") == "open"]
    out.append(f"## 🟡 Unrund / Entscheidungen ({len(open_unrund)} offen)")
    if not open_unrund:
        out.append("- ✅ Keine offenen Unrund-Punkte.")
    else:
        for u in open_unrund:
            dec = u.get("decision", "undecided")
            if dec == "finish":
                mode = "🛠️ **ENTSCHIEDEN: FERTIGBAUEN**"
                action = u.get("option_finish") or u.get("description")
            elif dec == "cut":
                mode = "✂️ **ENTSCHIEDEN: EINSPINNEN (SAUBER AUSBLENDEN/ENTFERNEN)**"
                action = u.get("option_cut") or "Sauber für diesen Release ausblenden."
            else:
                mode = "⏳ **NOCH UNENTSCHIEDEN** (kurz klären oder Option A/B wählen)"
                action = f"[A] {u.get('option_finish', '-')} | [B] {u.get('option_cut', '-')}"
            out.append(f"- [ ] **`{u.get('id')}` {u.get('title')}** ({mode})")
            if u.get("location"):
                out.append(f"  - Fundort: `{u.get('location')}`")
            out.append(f"  - Umsetzung: {action}")
    out.append("")

    out.append("## 🟢 Parkdeck für später (NICHT umsetzen!)")
    later = [i for i in report.get("items", []) if i.get("severity") == "later"]
    for s in later:
        out.append(f"- `{s.get('id')}` {s.get('title')}")
    if not later:
        out.append("- Keine Einträge.")
    out.append("")
    return "\n".join(out)


def generate_markdown(report: Dict[str, Any]) -> str:
    m = compute_metrics(report)
    meta = report.get("meta", {})
    profile = report.get("profile", {})
    concept = report.get("concept_check", {})

    app_name = meta.get("app_name", "Unbenannte App")
    stores = ", ".join(meta.get("target_stores", [])) or "Universal"
    badge = audit_mode_badge(meta.get("audit_mode", "code_only"))

    out: List[str] = [
        f"# 🕷️ Peter Release-Report: {app_name}",
        "",
        f"> **Store-Reife:** `{m['score']} %` (`[{progress_bar(m['score'])}]`) · "
        f"**Modus:** {badge} · **Ziel-Stores:** {stores} · "
        f"**Iteration:** `#{meta.get('iteration', 1)}` · **Stand:** {meta.get('updated_at', '-')}",
        "",
    ]

    if m["pizza_time"]:
        out.append("> 🍕 **Pizza Time!** Keine Release-Blocker oder offenen Entscheidungen mehr – bereit für den Store-Upload.")
        out.append("")

    out.append("## 📋 1. App-Steckbrief")
    out.append(f"- **🎯 Hauptfunktion:** {profile.get('main_function', '-')}")
    out.append(f"- **👥 Zielgruppe:** {profile.get('target_audience', '-')}")
    if meta.get("detected_stack"):
        out.append(f"- **🛠️ Stack:** {', '.join(meta['detected_stack'])}")
    out.append("")

    other = profile.get("other_features", [])
    if other:
        out.append("| Feature | Status | Konzept-Passung | Hinweis |")
        out.append("| :--- | :--- | :--- | :--- |")
        for f in other:
            out.append(
                f"| {f.get('name', '-')} | `{f.get('status', '-')}` | `{f.get('alignment', '-')}` | {f.get('description', '')} |"
            )
        out.append("")

    scorecard = report.get("scorecard", {})
    if scorecard.get("dimensions") or scorecard.get("verdict"):
        out.append("## 🧭 2. Einschätzungsbogen")
        if scorecard.get("verdict"):
            out.append(f"> **Fazit:** {scorecard['verdict']}")
            out.append("")
        if scorecard.get("dimensions"):
            out.append("| Aspekt | Wertung | Einschätzung |")
            out.append("| :--- | :--- | :--- |")
            for d in scorecard["dimensions"]:
                sc = int(d.get("score", 3))
                out.append(f"| **{d.get('label', '-')}** | `{score_dots(sc)} ({sc}/5)` | {d.get('note', '')} |")
            out.append("")

    upd = report.get("update_info")
    if meta.get("release_type") == "update" and upd:
        out.append(f"## 🔄 Update-Check ({meta.get('base_version', '')} -> {meta.get('target_version', '')})")
        if upd.get("changed_summary"):
            out.append(f"- **Änderungen:** {upd['changed_summary']}")
        out.append(f"- **Migrationsrisiko:** `{upd.get('migration_risk', 'none')}` ({upd.get('migration_notes', '-')})")
        if upd.get("version_bumped") is not None:
            out.append(f"- **Version & Build hochgezählt:** {'✅ Ja' if upd.get('version_bumped') else '⚠️ Nein'}")
        if upd.get("release_notes_draft"):
            out.append("")
            out.append("### Entwurf: „Neu in dieser Version“ (Store-Release-Notes)")
            out.append("```text")
            out.append(upd["release_notes_draft"].strip())
            out.append("```")
        out.append("")

    questions = report.get("questions", [])
    if questions:
        out.append("## ❓ Rückfragen vor dem Großscan")
        for q in questions:
            chk = "x" if q.get("status") != "open" else " "
            ans = f" → *Antwort:* {q.get('answer')}" if q.get("answer") else ""
            out.append(f"- [{chk}] **`{q.get('id')}`** {q.get('question')}{ans}")
        out.append("")

    out.append("## ⚡ Konzept-Treue (Peter-Tingle)")
    out.append(concept.get("summary", "-"))
    out.append("")
    for d in concept.get("drift_corrections", []):
        chk = "x" if d.get("status") != "open" else " "
        out.append(f"- [{chk}] **`{d.get('id')}` {d.get('title')}**: {d.get('recommendation')}")
    out.append("")

    out.append(f"## 🔴 Release-Blocker ({m['blockers_open']} offen / {m['blockers_total']} gesamt)")
    blockers = [i for i in report.get("items", []) if i.get("severity") == "blocker"]
    if not blockers:
        out.append("- [x] Keine Release-Blocker offen.")
    else:
        for b in blockers:
            chk = "x" if b.get("status") != "open" else " "
            out.append(f"- [{chk}] **`{b.get('id')}`** {easter_egg_prefix(b.get('easter_egg_tag'))}**{b.get('title')}**")
            out.append(f"  - {b.get('description', '')}")
            if b.get("location"):
                out.append(f"  - *Fundort:* `{b.get('location')}`")
    out.append("")

    out.append(f"## 🟡 Unrund / Zu Ende denken ({m['unrund_open']} offen / {m['unrund_total']} gesamt)")
    unrund = [i for i in report.get("items", []) if i.get("severity") == "unrund"]
    if not unrund:
        out.append("- [x] Alle bestehenden Features sind in sich rund.")
    else:
        for u in unrund:
            chk = "x" if u.get("status") != "open" else " "
            dec = {"finish": " → **🛠️ Fertigbauen**", "cut": " → **✂️ Einspinnen**"}.get(u.get("decision", ""), "")
            out.append(f"- [{chk}] **`{u.get('id')}`** **{u.get('title')}**{dec}")
            out.append(f"  - {u.get('description', '')}")
            if u.get("option_finish"):
                out.append(f"  - **[A] Fertigbauen:** {u.get('option_finish')}")
            if u.get("option_cut"):
                out.append(f"  - **[B] Einspinnen:** {u.get('option_cut')}")
    out.append("")

    later = [i for i in report.get("items", []) if i.get("severity") == "later"]
    out.append(f"## 🟢 Geparkt für v1.1+ ({len(later)})")
    for s in later:
        out.append(f"- **`{s.get('id')}` {s.get('title')}:** {s.get('description', '')}")
    out.append("")
    return "\n".join(out) + "\n"


def copy_to_clipboard(text: str) -> bool:
    for cmd in (["pbcopy"], ["wl-copy"], ["xclip", "-selection", "clipboard"]):
        if shutil.which(cmd[0]):
            res = subprocess.run(cmd, input=text, text=True, capture_output=True)
            if res.returncode == 0:
                return True
    return False


def inline_screenshots(project_dir: Path, report: Dict[str, Any]) -> Dict[str, Any]:
    enriched = json.loads(json.dumps(report))
    pdir = get_peter_dir(project_dir)
    for sc in enriched.get("screenshots", []):
        raw_path = sc.get("path", "")
        if not raw_path or sc.get("data_uri"):
            continue
        candidate = Path(raw_path)
        if not candidate.is_absolute():
            candidate = pdir / raw_path
            if not candidate.exists():
                candidate = pdir / "screenshots" / raw_path
        if candidate.exists() and candidate.is_file() and candidate.stat().st_size <= 2_500_000:
            mime, _ = mimetypes.guess_type(str(candidate))
            b64 = base64.b64encode(candidate.read_bytes()).decode("ascii")
            sc["data_uri"] = f"data:{mime or 'image/png'};base64,{b64}"
    return enriched


def build_ui(project_dir: Path, live_sync: bool = False) -> Path:
    report = load_report(project_dir)
    history = load_history(project_dir)
    if not TEMPLATE_PATH.exists():
        raise FileNotFoundError(f"Dashboard-Template nicht gefunden: {TEMPLATE_PATH}")

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    enriched = inline_screenshots(project_dir, report)
    payload_json = json.dumps(enriched, ensure_ascii=False).replace("</", "<\\/")
    history_json = json.dumps(history[:15], ensure_ascii=False).replace("</", "<\\/")

    rendered = template.replace("__PETER_REPORT_JSON__", payload_json)
    rendered = rendered.replace("__PETER_HISTORY_JSON__", history_json)
    rendered = rendered.replace("__PETER_LIVE_SYNC__", "true" if live_sync else "false")
    rendered = rendered.replace("__PETER_APP_TITLE__", html.escape(report.get("meta", {}).get("app_name", "Peter")))

    out_path = get_peter_dir(project_dir) / "report.html"
    out_path.write_text(rendered, encoding="utf-8")
    return out_path


def find_chrome() -> Optional[str]:
    for c in CHROME_CANDIDATES:
        if c and Path(c).exists():
            return c
    return None


def export_pdf(project_dir: Path, target_path: Optional[Path] = None) -> Tuple[bool, str]:
    html_path = build_ui(project_dir, live_sync=False)
    pdf_path = target_path or (get_peter_dir(project_dir) / "report.pdf")
    chrome = find_chrome()
    if not chrome:
        return (
            False,
            f"Kein Headless-Chrome gefunden. Öffne {html_path} im Browser und nutze „PDF“ (⌘P).",
        )
    cmd = [
        chrome,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not pdf_path.exists():
        cmd[1] = "--headless"
        res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0 and pdf_path.exists():
        return True, str(pdf_path)
    return False, f"PDF-Export fehlgeschlagen ({res.stderr.strip()[:200]})."


def create_snapshot(project_dir: Path, label: Optional[str] = None, with_pdf: bool = False) -> Dict[str, Any]:
    report = load_report(project_dir)
    ensure_peter_dir(project_dir)
    m = compute_metrics(report)
    stamp = now_stamp()
    iteration = report.get("meta", {}).get("iteration", 1)

    base = f"iter-{iteration:02d}_{stamp}"
    json_rel = f"history/{base}.json"
    md_rel = f"history/{base}.md"
    (get_peter_dir(project_dir) / json_rel).write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (get_peter_dir(project_dir) / md_rel).write_text(generate_markdown(report), encoding="utf-8")

    pdf_rel = None
    if with_pdf:
        ok, _ = export_pdf(project_dir, target_path=get_peter_dir(project_dir) / f"history/{base}.pdf")
        if ok:
            pdf_rel = f"history/{base}.pdf"
    elif (get_peter_dir(project_dir) / "report.pdf").exists():
        shutil.copy2(get_peter_dir(project_dir) / "report.pdf", get_peter_dir(project_dir) / f"history/{base}.pdf")
        pdf_rel = f"history/{base}.pdf"

    entry = {
        "id": base,
        "iteration": iteration,
        "label": label or f"Durchlauf #{iteration}",
        "created_at": now_iso(),
        "score": m["score"],
        "blockers_open": m["blockers_open"],
        "unrund_open": m["unrund_open"],
        "drifts_open": m["drifts_open"],
        "pizza_time": m["pizza_time"],
        "files": {"json": json_rel, "md": md_rel, "pdf": pdf_rel},
    }
    entries = load_history(project_dir)
    entries.insert(0, entry)
    save_history(project_dir, entries[:30])
    return entry


def toggle_ids(project_dir: Path, ids: List[str], resolved: bool, note: Optional[str] = None) -> List[str]:
    report = load_report(project_dir)
    wanted = {i.upper() for i in ids}
    matched: List[str] = []

    for item in report.get("items", []):
        if item.get("id", "").upper() in wanted:
            if resolved:
                item["status"] = "cut_done" if item.get("decision") == "cut" else "done"
                if note:
                    item["resolved_by"] = note
            else:
                item["status"] = "open"
            matched.append(item["id"])

    for drift in report.get("concept_check", {}).get("drift_corrections", []):
        if drift.get("id", "").upper() in wanted:
            drift["status"] = "done" if resolved else "open"
            matched.append(drift["id"])

    if matched:
        save_report(project_dir, report, sync_exports=True)
    return matched


def run_self_update() -> Tuple[bool, str]:
    if not (SKILL_ROOT / ".git").exists() or not shutil.which("git"):
        return False, "Peter wurde nicht als Git-Repo installiert. Nutze `npx skills update` oder `git clone`."
    dirty = subprocess.run(["git", "-C", str(SKILL_ROOT), "status", "--porcelain"], capture_output=True, text=True)
    if dirty.stdout.strip():
        return False, f"In {SKILL_ROOT} liegen ungesicherte Änderungen. Bitte zuerst committen oder stashen."
    before = subprocess.run(["git", "-C", str(SKILL_ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    pull = subprocess.run(["git", "-C", str(SKILL_ROOT), "pull", "--ff-only"], capture_output=True, text=True)
    if pull.returncode != 0:
        return False, f"Update fehlgeschlagen: {pull.stderr.strip()}"
    after = subprocess.run(["git", "-C", str(SKILL_ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    if before == after:
        return True, f"✨ Peter ist bereits auf dem neuesten Stand ({after})."
    return True, f"🕷️ Peter aktualisiert: {before} → {after} (alle verlinkten Agents sind sofort aktuell)."


def find_free_port(start: int = 8765) -> int:
    for port in range(start, start + 50):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    return 0


def serve_dashboard(project_dir: Path, port: Optional[int] = None, open_browser: bool = False) -> None:
    build_ui(project_dir, live_sync=True)
    chosen_port = port or find_free_port()
    pdir = get_peter_dir(project_dir).resolve()

    class PeterHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            pass

        def _send_bytes(self, content: bytes, content_type: str, status: int = 200, filename: Optional[str] = None) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-store")
            if filename:
                self.send_header("Content-Disposition", f'inline; filename="{filename}"')
            self.end_headers()
            self.wfile.write(content)

        def do_GET(self) -> None:
            path = unquote(self.path.split("?", 1)[0])
            if path in ("/", "/index.html", "/report.html"):
                html_path = build_ui(project_dir, live_sync=True)
                self._send_bytes(html_path.read_bytes(), "text/html; charset=utf-8")
            elif path == "/api/state":
                rpath = get_report_path(project_dir)
                mtime = rpath.stat().st_mtime if rpath.exists() else 0
                payload = {
                    "mtime": mtime,
                    "report": inline_screenshots(project_dir, load_report(project_dir)),
                    "history": load_history(project_dir)[:15],
                }
                self._send_bytes(json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")
            elif path == "/api/export/md":
                md = generate_markdown(load_report(project_dir))
                self._send_bytes(md.encode("utf-8"), "text/markdown; charset=utf-8", filename="peter-report.md")
            elif path.startswith("/api/export/handoff"):
                agent = "universal"
                if "agent=" in self.path:
                    agent = self.path.split("agent=", 1)[1].split("&", 1)[0]
                hd = generate_handoff(load_report(project_dir), target_agent=agent)
                self._send_bytes(hd.encode("utf-8"), "text/markdown; charset=utf-8", filename="HANDOFF.md")
            elif path.startswith("/files/"):
                rel = path.removeprefix("/files/")
                target = (pdir / rel).resolve()
                if pdir in target.parents and target.exists() and target.is_file():
                    mime, _ = mimetypes.guess_type(str(target))
                    self._send_bytes(target.read_bytes(), mime or "application/octet-stream", filename=target.name)
                else:
                    self._send_bytes(b"Not Found", "text/plain", status=404)
            else:
                self._send_bytes(b"Not Found", "text/plain", status=404)

        def do_POST(self) -> None:
            path = unquote(self.path.split("?", 1)[0])
            if path == "/api/report":
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length)
                try:
                    updated = json.loads(raw.decode("utf-8"))
                    for sc in updated.get("screenshots", []):
                        sc.pop("data_uri", None)
                    save_report(project_dir, updated, sync_exports=True)
                    rpath = get_report_path(project_dir)
                    self._send_bytes(json.dumps({"ok": True, "mtime": rpath.stat().st_mtime}).encode("utf-8"), "application/json")
                except Exception as exc:
                    self._send_bytes(json.dumps({"ok": False, "error": str(exc)}).encode("utf-8"), "application/json", status=400)
            elif path == "/api/snapshot":
                try:
                    entry = create_snapshot(project_dir, with_pdf=True)
                    self._send_bytes(json.dumps({"ok": True, "entry": entry, "history": load_history(project_dir)[:15]}).encode("utf-8"), "application/json")
                except Exception as exc:
                    self._send_bytes(json.dumps({"ok": False, "error": str(exc)}).encode("utf-8"), "application/json", status=500)
            else:
                self._send_bytes(b"Not Found", "text/plain", status=404)

    server = ThreadingHTTPServer(("127.0.0.1", chosen_port), PeterHandler)
    actual_port = server.server_address[1]
    url = f"http://127.0.0.1:{actual_port}/"
    print(paint(f"🕷️ Peter Live-Webview aktiv: {url}", Ansi.BOLD + Ansi.GREEN, sys.stdout.isatty()))
    print("   Echtzeit-Watch aktiv: Punkte aus einer 2. Sitzung (`peter check B-01`) haken sich live ab.")
    print("   Beenden mit Ctrl+C.")
    if open_browser:
        threading.Timer(0.35, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n🕸️ Peter Live-Webview beendet.")
    finally:
        server.server_close()


def detect_release_context(project_dir: Path) -> Dict[str, Any]:
    latest_tag: Optional[str] = None
    changed_files = 0
    if shutil.which("git") and (project_dir / ".git").exists():
        res = subprocess.run(
            ["git", "-C", str(project_dir), "describe", "--tags", "--abbrev=0"],
            capture_output=True,
            text=True,
        )
        if res.returncode == 0 and res.stdout.strip():
            latest_tag = res.stdout.strip()
            diff = subprocess.run(
                ["git", "-C", str(project_dir), "diff", "--name-only", f"{latest_tag}..HEAD"],
                capture_output=True,
                text=True,
            )
            if diff.returncode == 0:
                changed_files = len([ln for ln in diff.stdout.splitlines() if ln.strip()])

    detected_version: Optional[str] = None
    pkg = project_dir / "package.json"
    if pkg.exists():
        try:
            detected_version = json.loads(pkg.read_text(encoding="utf-8")).get("version")
        except Exception:
            pass
    if not detected_version:
        for pbx in project_dir.glob("*.xcodeproj/project.pbxproj"):
            m = re.search(r"MARKETING_VERSION\s*=\s*([0-9]+\.[0-9]+(?:\.[0-9]+)?)", pbx.read_text(encoding="utf-8", errors="ignore"))
            if m:
                detected_version = m.group(1)
                break

    suggested_mode = "update" if latest_tag else "initial"
    if not latest_tag and detected_version and not detected_version.startswith(("0.", "1.0")):
        suggested_mode = "update"

    # Auto-detect game frameworks (SpriteKit, SceneKit, RealityKit, Unity, Godot, Phaser, Pixi, Three, Bevy)
    detected_kind = "app"
    game_markers = ("SpriteKit", "SceneKit", "GameplayKit", "GameKit", "phaser", "pixi.js", "godot", "UnityEngine", "bevy")
    if (project_dir / "project.godot").exists() or (project_dir / "ProjectSettings" / "ProjectVersion.txt").exists():
        detected_kind = "game"
    else:
        sample_files = list(project_dir.glob("package.json")) + list(project_dir.glob("Cargo.toml")) + list(project_dir.rglob("*.swift"))[:25]
        for sf in sample_files:
            try:
                txt = sf.read_text(encoding="utf-8", errors="ignore")
                if any(gm in txt for gm in game_markers):
                    detected_kind = "game"
                    break
            except Exception:
                pass

    return {
        "detected_kind": detected_kind,
        "suggested_mode": suggested_mode,
        "latest_tag": latest_tag,
        "detected_version": detected_version,
        "changed_files_since_tag": changed_files,
    }


def create_game_demo_report(project_dir: Path) -> Dict[str, Any]:
    return {
        "meta": {
            "schema_version": "1.5",
            "app_kind": "game",
            "release_type": "initial",
            "base_version": "",
            "target_version": "v1.0.0",
            "app_name": "SkyHopper",
            "project_path": str(project_dir),
            "created_at": now_iso(),
            "updated_at": now_iso(),
            "agent": "Peter CLI",
            "audit_mode": "live_verified",
            "phase": "report",
            "target_stores": ["iOS App Store"],
            "detected_stack": ["Swift", "SpriteKit", "GameKit", "CoreHaptics"],
            "iteration": 1,
        },
        "profile": {
            "main_function": "Vertikaler One-Thumb-Arcade-Climber mit Greifhaken-Physik für kurze Runden.",
            "other_features": [
                {"name": "Greifhaken-Core-Loop", "description": "Schwung-Physik & Kollisionen mit 60 fps", "status": "complete", "alignment": "core"},
                {"name": "Wellen- & Biom-Generator", "description": "Aktuell nur 1 Hintergrund und 2 Gegner-Typen ohne Steigerung", "status": "partial", "alignment": "core"},
                {"name": "iOS Pause- & Audio-Session", "description": "Hintergrund-Pause & Stummschalter-Handling", "status": "partial", "alignment": "supporting"},
                {"name": " Globaler Clan-Shop", "description": "Angefangenes Echtgeld-/Clan-Menü ohne Funktion", "status": "stub", "alignment": "drift"},
            ],
            "target_audience": "Mobile-Arcade-Spieler auf dem iPhone (kurze Sessions zwischendurch).",
            "user_confirmed": True,
            "user_notes": "Soll ein ehrliches kleines Premium-/Highscore-Spiel für iOS werden.",
        },
        "scorecard": {
            "ready_signal": "needs_work",
            "verdict": "Die Greifhaken-Physik macht in den ersten 45 Sekunden richtig Spaß, aber danach wiederholt sich alles sofort: Mit nur zwei Hindernissen ist das aktuell noch eher eine Tech-Demo (Risiko für Apple Guideline 4.2). Zudem überlappt die Lebensanzeige mit der Dynamic Island und die bunten Neon-Menübuttons beißen sich mit der Pixel-Optik.",
            "dimensions": [
                {"key": "core_value", "label": "Core-Loop & Spielspaß", "score": 4, "note": "Greifhaken-Schwung fühlt sich direkt und griffig an."},
                {"key": "uniqueness", "label": "Inhalt & Umfang", "score": 2, "note": "Nach 90 Sekunden hat man alles gesehen. Mindestens 2 weitere Stufen/Gefahren nötig."},
                {"key": "completeness", "label": "iOS-Lebenszyklus", "score": 2, "note": "Spiel läuft bei Control-Center-Wisch weiter; würgt Spotify im Hintergrund ab."},
                {"key": "ux_polish", "label": "Grafik, UI & Anti-Slop", "score": 2, "note": "Stilbruch: Pixel-Art-Welt, aber generische Lila-Neon-Verlaufsbuttons im Hauptmenü."},
                {"key": "scope_focus", "label": "Fokus statt Ballast", "score": 3, "note": "Angefangener Clan-Shop passt nicht und hält nur auf."},
                {"key": "store_survival", "label": "Store-Chancen (4.2)", "score": 2, "note": "Zu wenig Spieltiefe + Dynamic-Island-Überlappung gefährden das Apple Review."},
            ],
        },
        "questions": [
            {
                "id": "Q-01",
                "question": "Soll der Highscore rein lokal gespeichert werden oder über Apple Game Center laufen?",
                "context": "GameKit ist importiert, aber noch kein Leaderboard konfiguriert.",
                "suggested_options": ["Game Center aktivieren", "Für v1.0 nur lokaler Highscore"],
                "answer": "",
                "status": "open",
            }
        ],
        "concept_check": {
            "aligned": False,
            "summary": "Der Greifhaken-Kern trägt, aber der angefangene Clan-Shop lenkt vom schnellen Highscore-Prinzip ab, während im eigentlichen Spielverlauf noch Abwechslung fehlt.",
            "drift_corrections": [
                {
                    "id": "K-01",
                    "title": "„Clan-Shop“-Button im Hauptmenü entfernen",
                    "reason": "Kein Backend, passt nicht zum Solo-Highscore-Spiel.",
                    "recommendation": "✂️ Button & leere Scene für v1.0 komplett einspinnen.",
                    "location": "Scenes/MenuScene.swift:74",
                    "status": "open",
                }
            ],
        },
        "items": [
            {
                "id": "B-01",
                "severity": "blocker",
                "category": "core_gap",
                "feature_area": "Spielinhalt",
                "title": "Umfang noch auf Tech-Demo-Niveau (Apple Guideline 4.2 Risiko)",
                "description": "Ab Meter 300 spawnen immer dieselben 2 Plattformen ohne Temposteigerung oder neue Mechanik.",
                "location": "Systems/LevelSpawner.swift:51",
                "easter_egg_tag": "thin_content",
                "option_finish": "3 Höhen-Zonen (Wind, bröckelnde Anker, Tempo-Anstieg) + Haptik bei Kombo-Treffern ergänzen.",
                "option_cut": "",
                "decision": "finish",
                "status": "open",
            },
            {
                "id": "B-02",
                "severity": "blocker",
                "category": "feature",
                "feature_area": "iOS-Lebenszyklus",
                "title": "Kein Auto-Pause bei Anruf / Control-Center-Swipe",
                "description": "Die PhysicsWorld läuft weiter, wenn `scenePhase` auf `.inactive` wechselt. Der Spieler stirbt im Hintergrund.",
                "location": "App/GameViewContainer.swift:28",
                "easter_egg_tag": "web_tear",
                "option_finish": "Bei `willResignActive` / `.inactive` sofort `scene.isPaused = true` + Pause-Overlay öffnen.",
                "option_cut": "",
                "decision": "finish",
                "status": "open",
            },
            {
                "id": "B-03",
                "severity": "blocker",
                "category": "design",
                "feature_area": "HUD & Safe Area",
                "title": "Herzen und Pause-Button liegen unter der Dynamic Island",
                "description": "Feste Y-Koordinate am oberen Rand statt `view.safeAreaInsets.top`.",
                "location": "Scenes/HUDNode.swift:19",
                "easter_egg_tag": "",
                "option_finish": "HUD-Anker dynamisch an `safeAreaInsets.top + 8pt` ausrichten.",
                "option_cut": "",
                "decision": "finish",
                "status": "open",
            },
            {
                "id": "U-01",
                "severity": "unrund",
                "category": "design",
                "feature_area": "Menü-Design",
                "title": "Stilbruch: Generische KI-Neon-Verlaufsbuttons über Pixel-Art-Hintergrund",
                "description": "Das Hauptmenü nutzt abgerundete Lila-Cyan-Gradient-Boxen mit Emojis, die völlig fremd zur Pixel-Spielwelt wirken.",
                "location": "Views/MainMenuOverlay.swift:41",
                "easter_egg_tag": "slop_alert",
                "option_finish": "Buttons in derselben klaren Pixel-/Retro-Palette und Schrift wie das HUD gestalten.",
                "option_cut": "Überflüssiges SwiftUI-Overlay entfernen und direkt per Tap in der Spielszene starten.",
                "decision": "finish",
                "status": "open",
            },
            {
                "id": "U-02",
                "severity": "unrund",
                "category": "feature",
                "feature_area": "iOS-Audio",
                "title": "Spiel stoppt laufende Hintergrundmusik (Spotify/Podcasts) und ignoriert Stummschalter",
                "description": "`AVAudioSession` steht auf `.playback` statt `.ambient`.",
                "location": "Audio/SoundManager.swift:14",
                "easter_egg_tag": "",
                "option_finish": "Auf `.ambient` umstellen + getrennte Mute-Toggles für SFX & Musik ins Pause-Menü.",
                "option_cut": "Hintergrundmusik für v1.0 weglassen und nur dezente SFX über `.ambient` abspielen.",
                "decision": "finish",
                "status": "open",
            },
            {
                "id": "S-01",
                "severity": "later",
                "category": "feature",
                "feature_area": "Meta-Game",
                "title": "Freischaltbare Charakter-Skins & Daily Challenge",
                "description": "Gutes Futter für Update v1.1, sobald der Kern-Climber im Store steht.",
                "location": "",
                "decision": "park",
                "status": "open",
            },
        ],
        "screenshots": [],
    }


def create_demo_report(project_dir: Path, update_mode: bool = False, game_mode: bool = False) -> Dict[str, Any]:
    if game_mode:
        return create_game_demo_report(project_dir)
    report: Dict[str, Any] = {
        "meta": {
            "schema_version": "1.5",
            "app_kind": "app",
            "release_type": "update" if update_mode else "initial",
            "base_version": "v1.3.0" if update_mode else "",
            "target_version": "v1.4.0" if update_mode else "v1.0.0",
            "app_name": "FocusFlow",
            "project_path": str(project_dir),
            "created_at": now_iso(),
            "updated_at": now_iso(),
            "agent": "Peter CLI",
            "audit_mode": "live_verified",
            "phase": "report",
            "target_stores": ["iOS App Store", "macOS App Store"],
            "detected_stack": ["SwiftUI", "SwiftData", "StoreKit 2"],
            "iteration": 2,
        },
        "profile": {
            "main_function": "Fokus-Timer mit kurzem Tagesziel-Abgleich für Einzelpersonen.",
            "other_features": [
                {"name": "Pomodoro-Timer", "description": "Kern-Timer mit Pausenlogik & Live Activity", "status": "complete", "alignment": "core"},
                {"name": "Tagesziel-Reflexion", "description": "Eigener Ansatz der App: 1-Satz-Check nach dem Fokus-Block (fehlt noch)", "status": "partial", "alignment": "core"},
                {"name": "Tages-Statistik", "description": "Übersicht abgeschlossener Fokus-Blöcke", "status": "partial", "alignment": "supporting"},
                {"name": "Cloud-Sync & Konto", "description": "E-Mail-Login zur Synchronisation zwischen iPhone & Mac", "status": "partial", "alignment": "supporting"},
                {"name": "Team-Chat", "description": "Angefangener Gruppen-Chat ohne Backend", "status": "stub", "alignment": "drift"},
            ],
            "target_audience": "Studierende und Solo-Entwickler auf iPhone & Mac.",
            "user_confirmed": True,
            "user_notes": "v1.0 soll schlank bleiben, aber sich klar vom Standard-Timer abheben.",
        },
        "scorecard": {
            "ready_signal": "needs_work",
            "verdict": "Der Timer läuft sauber, aber ohne deinen geplanten Tagesziel-Abgleich hebt sich die App noch kaum vom Standard-Timer ab. Gleichzeitig bremst der halbfertige Team-Chat nur aus. Bau den Tagesziel-Check fertig, rüste die Account-Löschung nach und wirf den Chat für v1.0 raus.",
            "dimensions": [
                {"key": "core_value", "label": "Hauptziel & Nutzen", "score": 4, "note": "Timer-Kern, Pausen und Live Activity sitzen stabil."},
                {"key": "uniqueness", "label": "Eigener Ansatz", "score": 2, "note": "Der Tagesziel-Abgleich fehlt noch, aktuell zu nah an Standard-Timern."},
                {"key": "completeness", "label": "Zu Ende gedacht", "score": 2, "note": "Login existiert, aber Account-Löschung und Sync-Timeout fehlen."},
                {"key": "ux_polish", "label": "Design & Anti-Slop", "score": 3, "note": "Ruhiger Kern, aber leerer Statistik-Start und überladene Neon-Paywall-Karte."},
                {"key": "scope_focus", "label": "Fokus statt Ballast", "score": 3, "note": "Angefangener Team-Chat passt nicht zum Solo-Fokus und kostet nur Zeit."},
                {"key": "store_survival", "label": "Store-Chancen", "score": 2, "note": "Scheitert im Apple Review aktuell sicher an fehlender Account-Löschung."},
            ],
        },
        "questions": [
            {
                "id": "Q-01",
                "question": "Soll Cloud-Sync zwingend im Release enthalten sein oder reicht vorerst der lokale Offline-Modus?",
                "context": "Cloud-Sync löst Apple-Pflichten (Account-Löschung + Passwort-Reset) aus. Ohne Sync wäre der Release sofort schlanker.",
                "suggested_options": ["Mit Cloud-Sync (B-01 fixen)", "Lokal starten (Sync einspinnen)"],
                "answer": "",
                "status": "open",
            },
            {
                "id": "Q-02",
                "question": "Geht die macOS-Version ebenfalls in den Mac App Store oder als Direkt-Download (Notarized DMG)?",
                "context": "Bestimmt, ob strikte App-Sandbox-Entitlements geprüft werden müssen.",
                "suggested_options": ["Mac App Store", "Direkt-Download (DMG)"],
                "answer": "Mac App Store",
                "status": "answered",
            },
        ],
        "concept_check": {
            "aligned": False,
            "summary": "Der Kern-Timer ist klar und ruhig umgesetzt. Der angefangene Team-Chat widerspricht jedoch dem Solo-Fokus-Konzept und sollte vor dem Release raus.",
            "drift_corrections": [
                {
                    "id": "K-01",
                    "title": "„Team-Chat“-Tab verwässert das Solo-Fokus-Konzept",
                    "reason": "Kein Backend, Dummy-Nachrichten und falsche Zielgruppe.",
                    "recommendation": "✂️ Komplett ausblenden (Tab-Eintrag & Route entfernen).",
                    "location": "Sources/App/MainTabView.swift:48",
                    "status": "open",
                }
            ],
        },
        "items": [
            {
                "id": "B-01",
                "severity": "blocker",
                "category": "core_gap",
                "feature_area": "Kernnutzen",
                "title": "Eigener Ansatz fehlt noch: Tagesziel-Abgleich nach Session endet im Nichts",
                "description": "Das Hauptargument der App (Tagesziel setzen + kurzer Haken nach dem Timer) speichert aktuell nichts. Ohne das ist die App nur ein weiterer Standard-Timer.",
                "location": "Sources/Features/Timer/SessionCompleteSheet.swift:34",
                "easter_egg_tag": "",
                "option_finish": "Kurzes Abschluss-Sheet fertig verdrahten (Ziel erreicht / offen + 1 Notizzeile in SwiftData speichern).",
                "option_cut": "",
                "decision": "finish",
                "status": "open",
            },
            {
                "id": "B-02",
                "severity": "blocker",
                "category": "store",
                "feature_area": "Authentifizierung",
                "title": "Account-Löschung fehlt trotz Konto-Registrierung",
                "description": "In den Einstellungen gibt es nur „Abmelden“, kein „Account löschen“. Führt nach Apple Review Guideline 5.1.1(v) zur Ablehnung.",
                "location": "Sources/Features/Settings/AccountSettingsView.swift:62",
                "easter_egg_tag": "store_gate",
                "option_finish": "Button „Account dauerhaft löschen“ inkl. Bestätigungsdialog und Datenlöschung ergänzen.",
                "option_cut": "",
                "decision": "finish",
                "status": "open",
            },
            {
                "id": "B-03",
                "severity": "blocker",
                "category": "feature",
                "feature_area": "Authentifizierung",
                "title": "„Passwort vergessen“ öffnet nur einen TODO-Alert",
                "description": "Klick auf „Passwort vergessen?“ zeigt Alert(\"TODO: Reset-Mail senden\"). Außerdem fehlt „Passwort ändern“ im Profil.",
                "location": "Sources/Features/Auth/LoginView.swift:142",
                "easter_egg_tag": "mysterio_illusion",
                "option_finish": "Echten Passwort-Reset-Flow + Passwort-Ändern-Dialog anschließen.",
                "option_cut": "",
                "decision": "finish",
                "status": "done",
                "resolved_by": "Claude Code (Auth-Fix)",
            },
            {
                "id": "U-01",
                "severity": "unrund",
                "category": "design",
                "feature_area": "Tages-Statistik",
                "title": "Statistik-Tab zeigt beim Erststart eine weiße Fläche",
                "description": "Bei 0 abgeschlossenen Sessions rendert das Diagramm nichts – der Screen wirkt kaputt.",
                "location": "Sources/Features/Stats/StatsView.swift:29",
                "easter_egg_tag": "",
                "option_finish": "Ruhigen Empty State + „Erste Session starten“-Button ergänzen (~15 Min).",
                "option_cut": "Statistik-Tab erst ab der 1. abgeschlossenen Session einblenden.",
                "decision": "finish",
                "status": "open",
            },
            {
                "id": "U-02",
                "severity": "unrund",
                "category": "design",
                "feature_area": "Design & Kontrast",
                "title": "Pro-Banner nutzt grellen Lila-Cyan-Verlauf + kaum lesbaren Dark-Mode-Text",
                "description": "Das Upgrade-Banner wirkt wie ein generisches KI-Template mit 3 Rahmen ineinander, während Sekundärtext (#444) auf #1C1C1E absäuft.",
                "location": "Sources/DesignSystem/CardModifier.swift:19",
                "easter_egg_tag": "slop_alert",
                "option_finish": "Verlaufs-Slop durch ruhige System-Oberfläche + semantisches `.secondary` ersetzen (~10 Min).",
                "option_cut": "Pro-Banner für v1.0 komplett ausblenden.",
                "decision": "undecided",
                "status": "open",
            },
            {
                "id": "U-03",
                "severity": "unrund",
                "category": "feature",
                "feature_area": "Cloud-Sync",
                "title": "Offline-Zustand beim Sync erzeugt Endlos-Spinner",
                "description": "Im Flugmodus dreht der Sync-Indikator unendlich ohne Timeout oder Hinweis.",
                "location": "Sources/Services/SyncEngine.swift:88",
                "easter_egg_tag": "web_tear",
                "option_finish": "10s-Timeout + dezentes Offline-Banner ergänzen.",
                "option_cut": "Cloud-Sync vorerst ausblenden und als reine lokale App starten.",
                "decision": "cut",
                "status": "open",
            },
            {
                "id": "S-01",
                "severity": "later",
                "category": "feature",
                "feature_area": "Erweiterungen",
                "title": "Apple Watch Companion App",
                "description": "Stark für ein späteres Update, aber nicht nötig für einen runden Start.",
                "location": "",
                "decision": "park",
                "status": "open",
            },
            {
                "id": "S-02",
                "severity": "later",
                "category": "feature",
                "feature_area": "Audio",
                "title": "Eigene MP3-Hintergrundsounds importieren",
                "description": "Die 3 eingebauten Fokus-Sounds reichen völlig aus.",
                "location": "",
                "decision": "park",
                "status": "open",
            },
        ],
        "screenshots": [],
    }
    if update_mode:
        report["update_info"] = {
            "changed_summary": "Neue Wochen-Statistik, iCloud-Sync-Optimierung und überarbeiteter Dark Mode seit v1.3.0.",
            "migration_risk": "medium",
            "migration_notes": "SwiftData-Modell `FocusSession` hat neues Feld `tagName` – Default-Wert setzen, damit v1.3-Nutzer keinen Start-Crash erleben.",
            "version_bumped": False,
            "release_notes_draft": "Neu in Version 1.4:\n• Neue Wochen-Übersicht für deine Fokus-Blöcke\n• Stabilerer Sync zwischen iPhone & Mac\n• Verbesserte Lesbarkeit im Dark Mode",
        }
    return report


# ============================================================================
# INTERACTIVE TERMINAL TUI (Pure Python Stdlib termios/tty)
# ============================================================================

def read_key() -> str:
    """Reads a single keypress (including arrow keys) on POSIX TTY."""
    if not sys.stdin.isatty():
        return "q"
    try:
        import termios
        import tty
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
            if ch == "\x1b":
                seq = sys.stdin.read(2)
                if seq == "[A":
                    return "UP"
                if seq == "[B":
                    return "DOWN"
                if seq == "[C":
                    return "RIGHT"
                if seq == "[D":
                    return "LEFT"
                return "ESC"
            if ch in ("\r", "\n"):
                return "ENTER"
            if ch == "\x03":  # Ctrl+C
                return "QUIT"
            return ch
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)
    except Exception:
        line = input("> ").strip()
        return line[0] if line else "ENTER"


def clear_screen() -> None:
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()


def render_pizza_diagnostic(project_dir: Path, use_color: bool = True) -> str:
    lines = [paint(SPIDER_ART, Ansi.RED, use_color)]
    lines.append(paint(f"  🕷️ PETER v{VERSION} · SEKTOR: QUEENS / LOCALHOST", Ansi.BOLD + Ansi.WHITE, use_color))
    lines.append(paint(f"  📁 Projektpfad   : {project_dir}", Ansi.GRAY, use_color))
    lines.append(paint(f"  🏠 Skill-Root    : {SKILL_ROOT}", Ansi.GRAY, use_color))
    chrome = find_chrome() or "Nicht gefunden"
    lines.append(paint(f"  📸 Bugle-Kamera  : {Path(chrome).name if chrome != 'Nicht gefunden' else chrome}", Ansi.GRAY, use_color))
    if get_report_path(project_dir).exists():
        rep = load_report(project_dir)
        m = compute_metrics(rep)
        lines.append(paint(f"  ⚡ Spider-Sense  : {spider_sense_line(m)}", Ansi.YELLOW, use_color))
    else:
        lines.append(paint("  ⚡ Spider-Sense  : Ruhig, noch kein Report in diesem Ordner.", Ansi.CYAN, use_color))
    lines.append("")
    lines.append(paint("  📖 BEGRIFFE KURZ ERKLÄRT:", Ansi.BOLD + Ansi.WHITE, use_color))
    lines.append(paint("  • 🕸️ Netz-Scan        : Erster Code-Scan (Stack, Features, Zielgruppe, Version)", Ansi.GRAY, use_color))
    lines.append(paint("  • ⚡ Peter-Tingle     : Warnung bei Konzept-Abdrift, dünnem Kern oder Store-Blocker", Ansi.GRAY, use_color))
    lines.append(paint("  • 📸 Bugle-Test       : Echter Live-Test mit Screenshots (Simulator / Browser)", Ansi.GRAY, use_color))
    lines.append(paint("  • ✂️ Einspinnen       : Halbfertiges Nebenfeature sauber für diesen Release ausblenden", Ansi.GRAY, use_color))
    lines.append(paint("  • 🚨 Mysterio-Illusion: UI wirkt fertig, dahinter steckt aber TODO / Mock / Test-Key", Ansi.GRAY, use_color))
    lines.append(paint("  • 🍕 Pizza Time       : 0 Blocker & 0 offene Entscheidungen -> bereit für den Store", Ansi.GRAY, use_color))
    lines.append("")
    lines.append(paint("  „Aus großer Codelänge folgt große Release-Verantwortung.“", Ansi.DIM, use_color))
    return "\n".join(lines)


def tui_checklist_reader(project_dir: Path) -> None:
    """Interactive terminal reader & live toggler for the active report."""
    cursor = 0
    msg = "↑/↓ Navigieren · [Leertaste] Abhaken · [A] Fertigbauen · [B] Einspinnen · [V] Vollbericht · [Q] Zurück"

    while True:
        report = load_report(project_dir)
        hist = load_history(project_dir)
        drifts = report.get("concept_check", {}).get("drift_corrections", [])
        actionable = [("drift", d) for d in drifts] + [
            ("item", i) for i in report.get("items", []) if i.get("severity") in ("blocker", "unrund")
        ]
        if cursor >= len(actionable):
            cursor = max(0, len(actionable) - 1)

        clear_screen()
        print("\n".join(render_hud(report, history_count=len(hist), use_color=True)))
        print("")
        print(paint("  📖 INTERAKTIVER TERMINAL-LESER & TRIAGE", Ansi.BOLD + Ansi.WHITE))
        print(paint(f"  {msg}", Ansi.DIM))
        print("")

        if not actionable:
            print(paint("  🍕 Keine Blocker oder Unrund-Punkte vorhanden!", Ansi.GREEN))
        else:
            for idx, (kind, obj) in enumerate(actionable):
                sel = idx == cursor
                done = obj.get("status", "open") != "open"
                chk = paint("[✓]", Ansi.GREEN) if done else paint("[ ]", Ansi.WHITE)
                oid = obj.get("id", "?")
                title = obj.get("title", "")
                if kind == "drift":
                    tag = paint("⚡ DRIFT  ", Ansi.MAGENTA)
                    dec_str = ""
                else:
                    sev = obj.get("severity")
                    tag = paint("🔴 BLOCKER", Ansi.RED) if sev == "blocker" else paint("🟡 UNRUND ", Ansi.YELLOW)
                    dec = obj.get("decision", "undecided")
                    dec_str = {"finish": paint(" [🛠️ A: Fertigbauen]", Ansi.CYAN), "cut": paint(" [✂️ B: Einspinnen]", Ansi.YELLOW)}.get(dec, "")

                prefix = paint(" ❯ ", Ansi.BOLD + Ansi.RED) if sel else "   "
                row_txt = f"{prefix}{chk} {tag} {paint(oid, Ansi.BOLD)}  {title}{dec_str}"
                if sel:
                    print(f"{Ansi.BG_SEL}{row_txt}{Ansi.RESET}")
                    desc = obj.get("description") or obj.get("reason") or ""
                    print(paint(f"        └─ {desc}", Ansi.GRAY))
                    if kind == "item" and obj.get("severity") == "unrund":
                        if obj.get("option_finish"):
                            print(paint(f"           [A] 🛠️  {obj['option_finish']}", Ansi.DIM))
                        if obj.get("option_cut"):
                            print(paint(f"           [B] ✂️  {obj['option_cut']}", Ansi.DIM))
                    elif kind == "drift" and obj.get("recommendation"):
                        print(paint(f"           → {obj['recommendation']}", Ansi.DIM))
                else:
                    print(row_txt)

        key = read_key()
        if key in ("q", "Q", "ESC", "QUIT", "LEFT"):
            break
        elif key in ("UP", "k"):
            cursor = (cursor - 1) % max(1, len(actionable))
        elif key in ("DOWN", "j"):
            cursor = (cursor + 1) % max(1, len(actionable))
        elif key in (" ", "ENTER") and actionable:
            kind, obj = actionable[cursor]
            obj["status"] = "open" if obj.get("status", "open") != "open" else (
                "cut_done" if obj.get("decision") == "cut" else "done"
            )
            save_report(project_dir, report, sync_exports=True)
            msg = f"✓ Status für {obj.get('id')} gespeichert (.peter/report.json & HANDOFF.md aktualisiert)"
        elif key in ("a", "A") and actionable:
            kind, obj = actionable[cursor]
            if kind == "item" and obj.get("severity") == "unrund":
                obj["decision"] = "finish"
                save_report(project_dir, report, sync_exports=True)
                msg = f"🛠️ {obj.get('id')} auf [A] Fertigbauen gesetzt"
        elif key in ("b", "B") and actionable:
            kind, obj = actionable[cursor]
            if kind == "item" and obj.get("severity") == "unrund":
                obj["decision"] = "cut"
                save_report(project_dir, report, sync_exports=True)
                msg = f"✂️ {obj.get('id')} auf [B] Einspinnen gesetzt"
        elif key in ("v", "V"):
            clear_screen()
            print(render_terminal(report, history_count=len(hist), use_color=True, include_deck=False))
            print("")
            print(paint("  [Beliebige Taste drücken für Rückkehr zur Triage]", Ansi.BOLD + Ansi.CYAN))
            read_key()


def tui_history_browser(project_dir: Path) -> None:
    """Interactive selector for current & historical reports."""
    cursor = 0
    while True:
        entries = load_history(project_dir)
        clear_screen()
        if get_report_path(project_dir).exists():
            print("\n".join(render_hud(load_report(project_dir), history_count=len(entries), use_color=True)))
        print("")
        print(paint("  🗂️ VERLAUF & GESPEICHERTE BERICHTE AUSWÄHLEN", Ansi.BOLD + Ansi.WHITE))
        print(paint("  ↑/↓ Auswählen · [Enter] Bericht im Terminal lesen · [N] Neuer Snapshot+PDF · [Q] Zurück", Ansi.DIM))
        print("")

        items: List[Tuple[str, Optional[Dict[str, Any]]]] = []
        if get_report_path(project_dir).exists():
            cur = load_report(project_dir)
            cm = compute_metrics(cur)
            items.append((f"AKTUELL · Iteration #{cur.get('meta', {}).get('iteration', 1)} · Score {cm['score']} % ({cm['blockers_open']} Blocker)", cur))
        for e in entries:
            snap_rep = e.get("snapshot_report")
            lbl = f"{e.get('label', e.get('id'))} · {e.get('created_at', '')[:16].replace('T', ' ')} · Score {e.get('score', 0)} %"
            if e.get("files", {}).get("pdf"):
                lbl += " [📄 PDF]"
            items.append((lbl, snap_rep))

        if cursor >= len(items):
            cursor = max(0, len(items) - 1)

        if not items:
            print(paint("  Noch keine Berichte vorhanden.", Ansi.GRAY))
        else:
            for idx, (label, _) in enumerate(items):
                sel = idx == cursor
                prefix = paint(" ❯ ", Ansi.BOLD + Ansi.RED) if sel else "   "
                line = f"{prefix}{label}"
                print(f"{Ansi.BG_SEL}{line}{Ansi.RESET}" if sel else line)

        key = read_key()
        if key in ("q", "Q", "ESC", "QUIT", "LEFT"):
            break
        elif key in ("UP", "k"):
            cursor = (cursor - 1) % max(1, len(items))
        elif key in ("DOWN", "j"):
            cursor = (cursor + 1) % max(1, len(items))
        elif key in ("n", "N") and get_report_path(project_dir).exists():
            clear_screen()
            print("🗂️ Erstelle Snapshot & PDF-Dossier…")
            create_snapshot(project_dir, with_pdf=True)
        elif key == "ENTER" and items:
            _, chosen_rep = items[cursor]
            if chosen_rep:
                clear_screen()
                print(render_terminal(chosen_rep, history_count=len(entries), use_color=True, include_deck=False))
                print("")
                print(paint("  [Beliebige Taste drücken für Rückkehr zur Berichtsauswahl]", Ansi.BOLD + Ansi.CYAN))
                read_key()


def tui_handoff_picker(project_dir: Path) -> str:
    agents = [
        ("claude", "Claude Code          (Optimiert für Terminal & `peter check`)"),
        ("codex", "OpenAI Codex         (Optimiert für CLI-Execution & `peter check`)"),
        ("antigravity", "Google Antigravity   (Optimiert für Agent-Workspace & Live-Watch)"),
        ("grok", "Grok / Web-Chat      (Selbstenthaltener Markdown-Handoff)"),
    ]
    cursor = 0
    while True:
        clear_screen()
        report = load_report(project_dir)
        print("\n".join(render_hud(report, history_count=len(load_history(project_dir)), use_color=True)))
        print("")
        print(paint("  🤖 HANDOFF AN CODE-ANBIETER", Ansi.BOLD + Ansi.WHITE))
        print(paint("  Wähle deinen Ziel-Agenten – Peter aktualisiert .peter/HANDOFF.md und kopiert den Auftrag:", Ansi.DIM))
        print("")
        for idx, (_, label) in enumerate(agents):
            sel = idx == cursor
            prefix = paint(" ❯ ", Ansi.BOLD + Ansi.RED) if sel else "   "
            line = f"{prefix}[{idx + 1}] {label}"
            print(f"{Ansi.BG_SEL}{line}{Ansi.RESET}" if sel else line)
        print("")
        print(paint("  [Enter] Kopieren & Speichern · [Q] Zurück", Ansi.DIM))

        key = read_key()
        if key in ("q", "Q", "ESC", "QUIT"):
            return ""
        elif key in ("UP", "k"):
            cursor = (cursor - 1) % len(agents)
        elif key in ("DOWN", "j"):
            cursor = (cursor + 1) % len(agents)
        elif key in ("1", "2", "3", "4"):
            cursor = int(key) - 1
            key = "ENTER"
        if key == "ENTER":
            ag_key, _ = agents[cursor]
            text = generate_handoff(report, target_agent=ag_key)
            out_path = get_peter_dir(project_dir) / "HANDOFF.md"
            out_path.write_text(text, encoding="utf-8")
            copied = copy_to_clipboard(text)
            return (
                f"🤖 Handoff für {ag_key.upper()} in Zwischenablage kopiert & unter .peter/HANDOFF.md gespeichert!"
                if copied
                else f"🤖 Handoff gespeichert unter: {out_path}"
            )


def run_tui(project_dir: Path) -> int:
    """Main interactive Peter Terminal Cockpit."""
    cursor = 0
    status_flash = ""

    while True:
        has_report = get_report_path(project_dir).exists()
        clear_screen()

        if has_report:
            report = load_report(project_dir)
            hist = load_history(project_dir)
            print("\n".join(render_hud(report, history_count=len(hist), use_color=True)))
            menu = [
                ("read", "📖  Aktuellen Bericht lesen & Punkte interaktiv abhaken"),
                ("history", f"🗂️  Berichte & Verlauf durchsuchen ({len(hist)} Snapshots)"),
                ("web", "🖥️  Live-Webview im Browser starten (Echtzeit-Sync)"),
                ("handoff", "🤖  Handoff für Claude / Codex / Antigravity / Grok kopieren"),
                ("pdf", "📄  Snapshot + PDF-Dossier jetzt erzeugen"),
                ("update", "⬆️  Peter auf neueste GitHub-Version updaten"),
                ("pizza", "🍕  Parker Ops & Spider-Sense Diagnose"),
                ("quit", "🚪  Beenden"),
            ]
        else:
            print(paint(f"╭{'─' * 74}╮", Ansi.RED))
            print(paint("│", Ansi.RED) + pad_box_line(paint(f" 🕷️ PETER v{VERSION} // INTERAKTIVES TERMINAL-COCKPIT", Ansi.BOLD + Ansi.WHITE), 74) + paint("│", Ansi.RED))
            print(paint("│", Ansi.RED) + pad_box_line(paint(f" 📁 Projekt: {str(project_dir)[:60]}", Ansi.GRAY), 74) + paint("│", Ansi.RED))
            print(paint("│", Ansi.RED) + pad_box_line(paint(" ⚡ Noch kein .peter/report.json in diesem Ordner gefunden.", Ansi.YELLOW), 74) + paint("│", Ansi.RED))
            print(paint(f"╰{'─' * 74}╯", Ansi.RED))
            menu = [
                ("demo_init", "📱  Demo-Bericht laden (App · Erst-Release v1.0)"),
                ("demo_game", "🎮  Demo-Bericht laden (iOS-Spiel · SpriteKit)"),
                ("demo_upd", "🔄  Demo-Bericht laden (App-Update v1.3 → v1.4)"),
                ("init", "🕸️  Leeren Peter-Report für dieses Projekt initialisieren"),
                ("update", "⬆️  Peter auf neueste GitHub-Version updaten"),
                ("pizza", "🍕  Parker Ops & Begriffe"),
                ("quit", "🚪  Beenden"),
            ]

        if cursor >= len(menu):
            cursor = 0

        print("")
        print(paint("  🎛️ STEUERZENTRALE (↑/↓ oder 1-8 wählen · [?] Begriffe · Enter · Q beenden)", Ansi.DIM))
        if status_flash:
            print(paint(f"  ✨ {status_flash}", Ansi.GREEN))
            status_flash = ""
        print("")

        for idx, (_, label) in enumerate(menu):
            sel = idx == cursor
            num = paint(f"[{idx + 1}]", Ansi.GRAY)
            prefix = paint(" ❯ ", Ansi.BOLD + Ansi.RED) if sel else "   "
            row = f"{prefix}{num} {paint(label, Ansi.BOLD + Ansi.WHITE if sel else Ansi.WHITE)}"
            print(f"{Ansi.BG_SEL}{row}{Ansi.RESET}" if sel else row)

        print("")
        quote = pick_parker_quote(load_report(project_dir)) if has_report else PARKER_QUOTES[0]
        print(paint(f"  🕸️ {quote}", Ansi.DIM))

        key = read_key()
        if key in ("q", "Q", "QUIT", "ESC"):
            clear_screen()
            return 0
        elif key in ("p", "P", "?", "h", "H"):
            action = "pizza"
        elif key in ("UP", "k"):
            cursor = (cursor - 1) % len(menu)
            continue
        elif key in ("DOWN", "j"):
            cursor = (cursor + 1) % len(menu)
            continue
        elif key.isdigit() and 1 <= int(key) <= len(menu):
            cursor = int(key) - 1
            action = menu[cursor][0]
        elif key == "ENTER":
            action = menu[cursor][0]
        else:
            continue

        if action == "quit":
            clear_screen()
            return 0
        elif action == "read":
            tui_checklist_reader(project_dir)
        elif action == "history":
            tui_history_browser(project_dir)
        elif action == "web":
            clear_screen()
            serve_dashboard(project_dir, open_browser=True)
            return 0
        elif action == "handoff":
            res_msg = tui_handoff_picker(project_dir)
            if res_msg:
                status_flash = res_msg
        elif action == "pdf":
            clear_screen()
            print("📄 Erzeuge PDF-Dossier & Verlaufs-Snapshot…")
            entry = create_snapshot(project_dir, with_pdf=True)
            ok, pdf_msg = export_pdf(project_dir)
            status_flash = f"Snapshot {entry['id']} & PDF gesichert ({pdf_msg})" if ok else f"Snapshot {entry['id']} gesichert"
        elif action == "update":
            clear_screen()
            print("⬆️ Prüfe GitHub auf Peter-Updates…")
            _, umsg = run_self_update()
            status_flash = umsg
        elif action == "pizza":
            clear_screen()
            print(render_pizza_diagnostic(project_dir, use_color=True))
            print("")
            print(paint("  [Beliebige Taste drücken für Rückkehr]", Ansi.BOLD + Ansi.CYAN))
            read_key()
        elif action in ("demo_init", "demo_upd", "demo_game"):
            ensure_peter_dir(project_dir)
            d = create_demo_report(project_dir, update_mode=(action == "demo_upd"), game_mode=(action == "demo_game"))
            save_report(project_dir, d, sync_exports=True)
            build_ui(project_dir, live_sync=False)
            status_flash = "Demo-Bericht angelegt – du kannst ihn jetzt lesen oder im Webview öffnen!"
        elif action == "init":
            ensure_peter_dir(project_dir)
            skeleton = {
                "meta": {
                    "schema_version": "1.2",
                    "release_type": "initial",
                    "app_name": project_dir.name,
                    "project_path": str(project_dir),
                    "created_at": now_iso(),
                    "updated_at": now_iso(),
                    "agent": "Peter TUI",
                    "audit_mode": "code_only",
                    "phase": "scan",
                    "target_stores": [],
                    "detected_stack": [],
                    "iteration": 1,
                },
                "profile": {"main_function": "Noch nicht gescannt", "other_features": [], "target_audience": "-", "user_confirmed": False, "user_notes": ""},
                "questions": [],
                "concept_check": {"aligned": True, "summary": "", "drift_corrections": []},
                "items": [],
                "screenshots": [],
            }
            save_report(project_dir, skeleton, sync_exports=True)
            status_flash = f"Report initialisiert für {project_dir.name}."


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="peter",
        description="🕷️ Peter – Friendly Neighborhood Release-Coach (Interaktives CLI & Webview)",
    )
    parser.add_argument("--project", "-p", default=".", help="Pfad zum App-Projekt (Standard: aktueller Ordner)")
    sub = parser.add_subparsers(dest="command", required=False)

    sub.add_parser("tui", aliases=["menu"], help="Öffnet das interaktive Terminal-Cockpit (Standard bei `peter`)")
    sub.add_parser("web", help="Startet die Live-Webview direkt im Browser (Kurzform für `serve --open`)")

    p_read = sub.add_parser("read", help="Berichte (aktuell & Verlauf) interaktiv im Terminal lesen")
    p_read.add_argument("--history", action="store_true", help="Direkt in die Verlaufs-Auswahl springen")

    p_ho = sub.add_parser("handoff", aliases=["export-handoff"], help="Handoff für Code-Agent erzeugen / kopieren")
    p_ho.add_argument("--agent", choices=["claude", "codex", "antigravity", "grok", "universal"], default="universal")
    p_ho.add_argument("--copy", action="store_true", help="Direkt in die Zwischenablage kopieren")

    p_init = sub.add_parser("init", help="Initialisiert .peter/report.json")
    p_init.add_argument("--name", default=None, help="App-Name")

    p_render = sub.add_parser("render", help="Standardisierter Terminal-Report inkl. HUD & Kontroll-Modul")
    p_render.add_argument("--no-color", action="store_true")

    sub.add_parser("build-ui", help="Erzeugt .peter/report.html")
    sub.add_parser("export-md", help="Erzeugt .peter/report.md")
    sub.add_parser("export-pdf", help="Erzeugt .peter/report.pdf")

    p_snap = sub.add_parser("snapshot", help="Archiviert aktuellen Stand inkl. MD/PDF in .peter/history/")
    p_snap.add_argument("--label", default=None)
    p_snap.add_argument("--pdf", action="store_true")

    p_check = sub.add_parser("check", help="Hakt IDs live ab (z. B. peter check B-01 U-02)")
    p_check.add_argument("ids", nargs="+")
    p_check.add_argument("--by", default=None)

    p_uncheck = sub.add_parser("uncheck", help="Öffnet abgehakte IDs wieder")
    p_uncheck.add_argument("ids", nargs="+")

    p_serve = sub.add_parser("serve", help="Startet das Live-Webview-Backend")
    p_serve.add_argument("--port", type=int, default=None)
    p_serve.add_argument("--open", action="store_true")

    p_open = sub.add_parser("open", help="Öffnet das Dashboard im Browser")
    p_open.add_argument("--live", action="store_true")

    sub.add_parser("status", help="Kompakte Statuszeile")
    sub.add_parser("detect-release", help="Erkennt automatisch Erst-Release vs. App-Update")
    sub.add_parser("update", aliases=["self-update"], help="Aktualisiert Peter selbst via GitHub")
    sub.add_parser("pizza", help="Parker Ops & Spider-Sense Diagnose (Easter Egg)")

    p_demo = sub.add_parser("demo", help="Erzeugt Demo-Report inkl. Verlauf, HANDOFF.md, UI & MD")
    p_demo.add_argument("--update", action="store_true", help="Demo im App-Update-Modus (v1.3 → v1.4)")
    p_demo.add_argument("--game", action="store_true", help="Demo für ein iOS-Spiel (SpriteKit)")

    sub.add_parser("clean", help="Entfernt .peter/ sauber")

    args = parser.parse_args()
    project_dir = Path(args.project).resolve()
    cmd = args.command

    try:
        # Default `peter` with no args: open interactive TUI if TTY, else render status/report
        if cmd is None or cmd in ("tui", "menu"):
            if sys.stdin.isatty() and sys.stdout.isatty():
                return run_tui(project_dir)
            if get_report_path(project_dir).exists():
                rep = load_report(project_dir)
                print(render_terminal(rep, history_count=len(load_history(project_dir)), use_color=False))
                return 0
            parser.print_help()
            return 0

        if cmd == "web":
            serve_dashboard(project_dir, open_browser=True)
            return 0

        if cmd == "read":
            if sys.stdin.isatty() and sys.stdout.isatty():
                if args.history:
                    tui_history_browser(project_dir)
                else:
                    tui_checklist_reader(project_dir)
                return 0
            rep = load_report(project_dir)
            print(render_terminal(rep, history_count=len(load_history(project_dir)), use_color=False))
            return 0

        if cmd in ("handoff", "export-handoff"):
            rep = load_report(project_dir)
            ensure_peter_dir(project_dir)
            agent = getattr(args, "agent", "universal")
            text = generate_handoff(rep, target_agent=agent)
            out = get_peter_dir(project_dir) / "HANDOFF.md"
            out.write_text(text, encoding="utf-8")
            if getattr(args, "copy", False) and copy_to_clipboard(text):
                print(f"🤖 Handoff ({agent}) in Zwischenablage kopiert & gespeichert: {out}")
            else:
                print(f"🤖 Handoff ({agent}) gespeichert: {out}")
            return 0

        if cmd == "pizza":
            print(render_pizza_diagnostic(project_dir, use_color=sys.stdout.isatty()))
            return 0

        if cmd == "init":
            ensure_peter_dir(project_dir)
            rpath = get_report_path(project_dir)
            if rpath.exists():
                print(f"🕷️ Report existiert bereits: {rpath}")
                return 0
            skeleton = {
                "meta": {
                    "schema_version": "1.2",
                    "release_type": "initial",
                    "app_name": args.name or project_dir.name,
                    "project_path": str(project_dir),
                    "created_at": now_iso(),
                    "updated_at": now_iso(),
                    "agent": "Peter CLI",
                    "audit_mode": "code_only",
                    "phase": "scan",
                    "target_stores": [],
                    "detected_stack": [],
                    "iteration": 1,
                },
                "profile": {"main_function": "", "other_features": [], "target_audience": "", "user_confirmed": False, "user_notes": ""},
                "questions": [],
                "concept_check": {"aligned": True, "summary": "", "drift_corrections": []},
                "items": [],
                "screenshots": [],
            }
            save_report(project_dir, skeleton, sync_exports=False)
            print(f"🕷️ Peter initialisiert: {rpath}")
            return 0

        if cmd == "demo":
            ensure_peter_dir(project_dir)
            demo_data = create_demo_report(project_dir, update_mode=args.update, game_mode=args.game)
            save_report(project_dir, demo_data, sync_exports=True)
            if not load_history(project_dir):
                iter1 = create_demo_report(project_dir, update_mode=args.update, game_mode=args.game)
                iter1["meta"]["iteration"] = 1
                for it in iter1["items"]:
                    if it["id"] == "B-02":
                        it["status"] = "open"
                (get_history_dir(project_dir) / "iter-01_initial.json").write_text(
                    json.dumps(iter1, indent=2, ensure_ascii=False), encoding="utf-8"
                )
                (get_history_dir(project_dir) / "iter-02_current.json").write_text(
                    json.dumps(demo_data, indent=2, ensure_ascii=False), encoding="utf-8"
                )
                save_history(
                    project_dir,
                    [
                        {
                            "id": "iter-02_current",
                            "iteration": 2,
                            "label": "Nach Auth-Fix (Claude Code)",
                            "created_at": now_iso(),
                            "score": compute_metrics(demo_data)["score"],
                            "blockers_open": 1,
                            "unrund_open": 3,
                            "drifts_open": 1,
                            "pizza_time": False,
                            "files": {"json": "history/iter-02_current.json", "md": "report.md", "pdf": None},
                        },
                        {
                            "id": "iter-01_initial",
                            "iteration": 1,
                            "label": "Erst-Scan (Netz-Scan)",
                            "created_at": now_iso(),
                            "score": 0,
                            "blockers_open": 2,
                            "unrund_open": 3,
                            "drifts_open": 1,
                            "pizza_time": False,
                            "files": {"json": "history/iter-01_initial.json", "md": "report.md", "pdf": None},
                        },
                    ],
                )
            html_path = build_ui(project_dir, live_sync=False)
            hist_len = len(load_history(project_dir))
            print(render_terminal(demo_data, history_count=hist_len, use_color=sys.stdout.isatty()))
            print("")
            print(f"🖥️ Webview : {html_path}")
            print(f"🤖 Handoff : {get_peter_dir(project_dir) / 'HANDOFF.md'}")
            print(f"📝 Report  : {get_peter_dir(project_dir) / 'report.md'}")
            return 0

        if cmd == "render":
            rep = load_report(project_dir)
            print(render_terminal(rep, history_count=len(load_history(project_dir)), use_color=(not args.no_color and sys.stdout.isatty())))
            return 0

        if cmd == "build-ui":
            print(f"🖥️ Webview gebaut: {build_ui(project_dir, live_sync=False)}")
            return 0

        if cmd == "export-md":
            out = get_peter_dir(project_dir) / "report.md"
            ensure_peter_dir(project_dir)
            out.write_text(generate_markdown(load_report(project_dir)), encoding="utf-8")
            print(f"📝 Markdown exportiert: {out}")
            return 0

        if cmd == "export-pdf":
            ok, msg = export_pdf(project_dir)
            print(f"📑 PDF exportiert: {msg}" if ok else f"ℹ️ {msg}")
            return 0

        if cmd == "snapshot":
            entry = create_snapshot(project_dir, label=args.label, with_pdf=args.pdf)
            print(f"🗂️ Snapshot gespeichert: {entry['id']} ({entry['score']} %)")
            return 0

        if cmd == "check":
            matched = toggle_ids(project_dir, args.ids, resolved=True, note=args.by)
            if not matched:
                print(f"⚠️ Keine passende ID gefunden für: {', '.join(args.ids)}", file=sys.stderr)
                return 1
            m = compute_metrics(load_report(project_dir))
            tail = "🍕 PIZZA TIME! 100 % Store-Ready!" if m["pizza_time"] else f"[{progress_bar(m['score'])}] {m['score']} %"
            print(f"✅ Abgehakt: {', '.join(matched)} · {tail}")
            return 0

        if cmd == "uncheck":
            matched = toggle_ids(project_dir, args.ids, resolved=False)
            if not matched:
                print(f"⚠️ Keine passende ID gefunden für: {', '.join(args.ids)}", file=sys.stderr)
                return 1
            print(f"↩️ Wieder geöffnet: {', '.join(matched)}")
            return 0

        if cmd == "serve":
            serve_dashboard(project_dir, port=args.port, open_browser=args.open)
            return 0

        if cmd == "open":
            if args.live:
                serve_dashboard(project_dir, open_browser=True)
                return 0
            rep = load_report(project_dir)
            save_report(project_dir, rep, sync_exports=True)
            html_path = build_ui(project_dir, live_sync=False)
            webbrowser.open(html_path.as_uri())
            print(f"🖥️ Webview geöffnet: {html_path}")
            return 0

        if cmd == "status":
            rep = load_report(project_dir)
            m = compute_metrics(rep)
            name = rep.get("meta", {}).get("app_name", "App")
            tag = "🍕 PIZZA TIME!" if m["pizza_time"] else f"🔴 {m['blockers_open']} Blocker · 🟡 {m['unrund_open']} Unrund · ⚡ {m['drifts_open']} Drift"
            print(f"🕷️ {name} · [{progress_bar(m['score'])}] {m['score']} % · {tag}")
            return 0

        if cmd == "detect-release":
            print(json.dumps(detect_release_context(project_dir), indent=2, ensure_ascii=False))
            return 0

        if cmd in ("update", "self-update"):
            ok, msg = run_self_update()
            print(msg, file=sys.stdout if ok else sys.stderr)
            return 0 if ok else 1

        if cmd == "clean":
            pdir = get_peter_dir(project_dir)
            if pdir.exists():
                shutil.rmtree(pdir)
                print(f"🧹 Aufgeräumt: {pdir} entfernt.")
            else:
                print("✨ Kein .peter/-Ordner vorhanden.")
            return 0

    except FileNotFoundError as err:
        print(f"🕷️ Fehler: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
