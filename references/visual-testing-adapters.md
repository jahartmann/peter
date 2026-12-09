# 📸 Daily Bugle Live-Check – Visuelle Test-Adapter je Agent & Plattform

> *„J. Jonah Jameson akzeptiert keine Behauptungen – nur echte Bilder!“*

Ziel: Wann immer die App lokal startbar ist, soll Peter sie **selbst starten, zentrale Screens erfassen und visuell prüfen**, statt nur Quellcode zu lesen.

---

## Schritt 1: Verfügbare Test-Werkzeuge erkennen
Führe zuerst aus (falls Shell verfügbar):
```bash
python3 <SKILL_DIR>/scripts/visual_capture.py detect
```
Das zeigt sofort an, ob `xcrun simctl` (Xcode iOS Simulator), gebootete Simulatoren, `screencapture` (macOS) oder `chrome`/`chromium` (Web-Screenshots) bereitstehen.

---

## Adapter A: iOS-App (Xcode / SwiftUI / Expo / Flutter auf macOS)
1. Prüfe laufende Simulatoren: `python3 <SKILL_DIR>/scripts/visual_capture.py sim-list`
2. Falls ein Simulator läuft (oder gebootet werden kann) und das Projekt baubar ist:
   - Baue & starte die App im Simulator (`xcodebuild` + `xcrun simctl install booted ...` + `xcrun simctl launch booted <bundle-id>` bzw. `npx expo run:ios` / `flutter run`).
3. Erfasse zentrale Screens direkt nach `.peter/screenshots/`:
   ```bash
   python3 <SKILL_DIR>/scripts/visual_capture.py sim-shot 01_start_light --appearance light
   python3 <SKILL_DIR>/scripts/visual_capture.py sim-shot 02_start_dark --appearance dark
   ```
4. **Visuell auswerten:** Öffne die PNGs mit deinem Bild-Lese-Tool (`read_file` / Image Viewer) und prüfe sie gegen `references/design-ux-checklist.md`.
5. Trage die Screenshots ins `screenshots`-Array von `.peter/report.json` ein und setze `meta.audit_mode = "live_verified"`.

## Adapter B: macOS Native App
1. Baue & starte die App im Debug-Modus (`swift build` / `xcodebuild`).
2. Mache einen Fenster-Screenshot oder bitte den Nutzer bei macOS-Screen-Recording-Sperre kurz um Freigabe/Screenshot.
3. Prüfe Fenstergröße, Menüleiste, Light/Dark Mode und Empty States.

## Adapter C: Web-App / SaaS / Electron-Renderer
1. Starte den lokalen Dev-Server (z. B. `npm run dev` auf `http://localhost:3000` oder `5173`).
2. Nutze das **beste verfügbare Browser-Werkzeug deines Agents**:
   - **Antigravity:** Delegiere an den `browser`-Subagenten zum Durchklicken der Kern-Flows + Screenshots.
   - **Claude Code / Cursor:** Nutze Playwright / Chrome DevTools MCP / Computer Use.
   - **Codex / Terminal-only:** Nutze `visual_capture.py web-shot`:
     ```bash
     python3 <SKILL_DIR>/scripts/visual_capture.py web-shot http://localhost:3000 01_home --mobile
     ```
3. Klicke/prüfe mindestens: **Erststart/Empty State, Hauptaktion, Fehlerfall (z. B. leeres Formular), Mobile-Ansicht (390 px)**.

## Adapter D: Cloud-Chat / kein Laufzeit-Zugriff (z. B. Grok Web, fehlende Credentials)
- **Niemals vortäuschen!** Setze `meta.audit_mode = "code_only"`.
- Zeige im Banner `[🧪 CODE-CHECK]` statt `[📸 LIVE-GEPRÜFT]`.
- Bitte den Nutzer optional um 2–3 Screenshots (Startscreen, Hauptflow, Dark Mode), falls er zusätzlich das Design-Audit schärfen möchte.
