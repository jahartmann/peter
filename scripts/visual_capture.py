#!/usr/bin/env python3
"""
Peter – Daily Bugle Visual Capture Helper
Detects available simulator / browser screenshot tools and captures screenshots
cleanly into .peter/screenshots/.
"""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
    shutil.which("chromium-browser") or "",
]


def find_chrome() -> Optional[str]:
    for c in CHROME_CANDIDATES:
        if c and Path(c).exists():
            return c
    return None


def get_booted_simulators() -> List[Dict[str, str]]:
    if not shutil.which("xcrun"):
        return []
    res = subprocess.run(
        ["xcrun", "simctl", "list", "devices", "booted", "--json"],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        return []
    try:
        data = json.loads(res.stdout)
    except json.JSONDecodeError:
        return []
    booted: List[Dict[str, str]] = []
    for runtime, devices in data.get("devices", {}).items():
        for dev in devices:
            if dev.get("state") == "Booted":
                booted.append(
                    {
                        "name": dev.get("name", "Simulator"),
                        "udid": dev.get("udid", ""),
                        "runtime": runtime.split(".")[-1],
                    }
                )
    return booted


def detect_tools() -> Dict[str, Any]:
    return {
        "os": platform.system(),
        "xcrun_simctl": bool(shutil.which("xcrun")),
        "booted_ios_simulators": get_booted_simulators(),
        "macos_screencapture": bool(shutil.which("screencapture")),
        "headless_chrome": find_chrome(),
        "playwright_cli": bool(shutil.which("playwright")),
    }


def ensure_shots_dir(project_dir: Path) -> Path:
    shots = project_dir / ".peter" / "screenshots"
    shots.mkdir(parents=True, exist_ok=True)
    gitignore = project_dir / ".peter" / ".gitignore"
    if not gitignore.exists():
        gitignore.write_text("# Automatisch von Peter angelegt\n*\n", encoding="utf-8")
    return shots


def sim_shot(project_dir: Path, name: str, appearance: Optional[str] = None) -> Path:
    if not shutil.which("xcrun"):
        raise RuntimeError("xcrun / Xcode Command Line Tools nicht gefunden.")
    booted = get_booted_simulators()
    if not booted:
        raise RuntimeError("Kein gebooteter iOS-Simulator gefunden. Starte zuerst einen Simulator in Xcode oder per `xcrun simctl boot`.")
    if appearance in ("light", "dark"):
        subprocess.run(["xcrun", "simctl", "ui", "booted", "appearance", appearance], check=False)
    shots = ensure_shots_dir(project_dir)
    safe_name = name if name.endswith(".png") else f"{name}.png"
    out_path = shots / safe_name
    res = subprocess.run(["xcrun", "simctl", "io", "booted", "screenshot", str(out_path)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Simulator-Screenshot fehlgeschlagen: {res.stderr.strip()}")
    return out_path


def web_shot(project_dir: Path, url: str, name: str, mobile: bool = False) -> List[Path]:
    chrome = find_chrome()
    if not chrome:
        raise RuntimeError("Kein Chrome/Chromium für Headless-Web-Screenshots gefunden.")
    shots = ensure_shots_dir(project_dir)
    created: List[Path] = []

    viewports = [("desktop", "1440,900")]
    if mobile:
        viewports.append(("mobile", "390,844"))

    base = name.removesuffix(".png")
    for label, size in viewports:
        out_path = shots / f"{base}_{label}.png"
        cmd = [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--window-size={size}",
            f"--screenshot={out_path}",
            url,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0 or not out_path.exists():
            cmd[1] = "--headless"
            res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0 or not out_path.exists():
            raise RuntimeError(f"Web-Screenshot fehlgeschlagen ({label}): {res.stderr.strip()[:200]}")
        created.append(out_path)
    return created


def main() -> int:
    parser = argparse.ArgumentParser(prog="visual_capture", description="📸 Peter Daily Bugle Visual Capture Helper")
    parser.add_argument("--project", "-p", default=".", help="Projektpfad")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("detect", help="Erkennt verfügbare Simulator- und Browser-Test-Tools")
    sub.add_parser("sim-list", help="Listet gebootete iOS-Simulatoren auf")

    p_sim = sub.add_parser("sim-shot", help="Screenshot vom laufenden iOS-Simulator aufnehmen")
    p_sim.add_argument("name", help="Dateiname (ohne .png)")
    p_sim.add_argument("--appearance", choices=["light", "dark"], default=None, help="Vorher Light/Dark Mode setzen")

    p_web = sub.add_parser("web-shot", help="Screenshot einer laufenden Web-URL aufnehmen")
    p_web.add_argument("url", help="z. B. http://localhost:3000")
    p_web.add_argument("name", help="Dateiname-Präfix")
    p_web.add_argument("--mobile", action="store_true", help="Zusätzlich 390×844 Mobile-Viewport aufnehmen")

    args = parser.parse_args()
    project_dir = Path(args.project).resolve()

    try:
        if args.cmd == "detect":
            print(json.dumps(detect_tools(), indent=2, ensure_ascii=False))
            return 0
        if args.cmd == "sim-list":
            print(json.dumps(get_booted_simulators(), indent=2, ensure_ascii=False))
            return 0
        if args.cmd == "sim-shot":
            out = sim_shot(project_dir, args.name, appearance=args.appearance)
            print(f"📸 Simulator-Screenshot gespeichert: {out}")
            return 0
        if args.cmd == "web-shot":
            paths = web_shot(project_dir, args.url, args.name, mobile=args.mobile)
            for p in paths:
                print(f"📸 Web-Screenshot gespeichert: {p}")
            return 0
    except Exception as exc:
        print(f"📸 Fehler: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
