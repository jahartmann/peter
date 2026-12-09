# 🔄 App-Update-Prüfkatalog (vX.Y → vX.Z)

Nutze diese Referenz in **Phase 3**, sobald Peter im **App-Update-Modus** (`release_type: "update"`) läuft.
Ziel: Bestehende Nutzer dürfen durch das Update **weder Daten noch gewohnte Workflows verlieren**, und der Store-Upload darf nicht an Formalien scheitern.

---

## 1. Daten- & Schema-Migration (Der #1 Update-Killer)
Prüfe alle geänderten Datenmodelle im Diff (`git diff <base-tag>..HEAD`):
- **SwiftData / CoreData / SQLite / Realm:** Wurden Pflichtfelder ohne Default-Wert hinzugefügt, Felder umbenannt oder Typen geändert? Gibt es einen sauberen `SchemaMigrationPlan` / Lightweight-Migration / `ALTER TABLE`?
- **UserDefaults / AppStorage / localStorage / JSON-Dateien:** Was passiert, wenn die neue App-Version alte gespeicherte Werte (oder fehlende Keys) liest? Stürzt JSON-Decoding ab (`decodeIfPresent` / Default-Werte vorhanden)?
- **Keychain / Sessions:** Bleiben eingeloggte Nutzer nach dem Update eingeloggt, oder müssen sie sich sauber neu anmelden ohne Crash?

## 2. Rückwärtskompatibilität & Breaking Changes
- Funktionieren bestehende Nutzerdateien, gespeicherte Projekte, Backups, Deep-Links, Siri Shortcuts oder Widgets weiterhin?
- Falls eine Backend-API geändert wurde: Bleiben ältere App-Versionen (die noch im Umlauf sind) funktionsfähig, oder ist ein sanfter Force-Update-Hinweis nötig?

## 3. Regressions-Check auf bestehende Kernfunktionen
- Teste nicht nur das neue Feature, sondern auch den **unveränderten Hauptflow** (im Simulator/Browser oder über bestehende Tests), um Seiteneffekte auszuschließen.
- Prüfe Navigation/Tabs: Verschiebt das Update gewohnte Buttons oder bricht bestehende Tastatur-Shortcuts (macOS)?

## 4. Store-Update-Formalien (Apple / Google / Web)
- **Version & Build hochgezählt?**
  - *iOS/macOS:* `MARKETING_VERSION` (z. B. `1.4.0`) und/oder `CURRENT_PROJECT_VERSION` (Build-Nummer zwingend höher als letzter Upload!).
  - *Android:* `versionCode` zwingend erhöht + `versionName` aktualisiert.
  - *Web / Desktop:* `package.json` / Changelog / Auto-Updater-Manifest konsistent.
- **Neue Berechtigungen oder SDKs?** Falls das Update neue Sensoren/APIs (Kamera, Push, Analytics) nutzt → `Info.plist` Usage Descriptions, `PrivacyInfo.xcprivacy` und App-Store-Privacy-Labels prüfen!
- **Feature-Flags für halbfertige Update-Teile:** Unfertige Ideen für `v1.5` sauber hinter einem Flag deaktivieren („einspinnen“), statt das Update zu blockieren.

## 5. Bestandskunden-UX & Store-Release-Notes
- **Kein erneutes Zwangs-Onboarding:** Bestandskunden landen direkt in ihren Daten, nicht wieder im Erststart-Tutorial.
- **Dezentes „Was ist neu“ (optional):** Nur bei größeren Änderungen kurz und wegklickbar.
- **Store-Release-Notes (`release_notes_draft`):** Erstelle einen kurzen, menschlichen Entwurf für „Neu in Version X.Y“ (3–5 knackige Bulletpoints aus den echten Änderungen – kein Entwickler-Kauderwelsch wie „Refactored ViewModel“).
