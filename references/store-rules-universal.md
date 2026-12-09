# Universelle Release- & Store-Regeln (Google Play, Web/SaaS, Desktop, CLI)

Nutze den jeweils passenden Abschnitt für das bestätigte Ziel der App.

---

## 🤖 Google Play Store (Android)
- **Target SDK:** Entspricht den aktuellen Google-Play-Anforderungen.
- **Data Safety & Privacy Policy:** Live-Datenschutzerklärung vorhanden; gesammelte Daten/SDKs (Analytics, Crashlytics, Ads) transparent dokumentiert.
- **Account-Löschung:** Wenn Konto-Erstellung existiert, muss Löschung in der App **und** über eine Web-URL möglich sein.
- **Hardware-Back-Button:** Funktioniert auf jedem Screen logisch (schließt Modals/Sheets, verlässt die App nicht unerwartet mitten im Flow).
- **Berechtigungen:** Runtime-Permissions erst im Kontext anfragen; sensible Permissions (SMS, Call Log, Background Location, All Files Access) nur mit echter Kernbegründung.
- **Release-Build:** Signiertes Android App Bundle (`.aab`), ProGuard/R8 getestet (keine kaputte Serialisierung im Release-Build!).

## 🌐 Web-App / SaaS / PWA
- **Sicherheit & Secrets:** Keine privaten API-Keys im Client-Bundle (`NEXT_PUBLIC_*` / `VITE_*` prüfen!), `.env` nicht im Git, HTTPS erzwungen, CORS & Auth-Checks serverseitig (nicht nur UI ausblenden!).
- **Rechtliches (insb. DACH/EU):** Impressum, Datenschutzerklärung, ggf. Cookie-/Consent-Handling, Kontakt/Support.
- **Fehler- & Randfälle:** Eigene `404`- und `500`-Seiten, keine weißen Absturz-Screens (Error Boundary), Formulare gegen Doppel-Klick und leere Eingaben geschützt.
- **Basis-Polish:** Favicon, `<title>` & Meta-Description/OpenGraph-Tags, mobile Ansicht (375 px Breite ohne horizontales Scrollen), saubere Production-Build-Prüfung (`npm run build` ohne Fehler).

## 🖥️ Desktop (Electron / Tauri / Windows / Linux)
- **Signing & Installer:** Code-Signing / Notarization geplant, sauberer Installer/DMG/AppImage.
- **Fenster- & Offline-Verhalten:** Fensterzustand sauber, keine offenen DevTools im Release-Build, lokale Daten im OS-Standard-AppData-Pfad (nicht im Installationsordner!).

## 📦 CLI / Open-Source / Package Release
- Klare `README.md` mit Installation & Minimal-Beispiel, `LICENSE`-Datei, funktionierendes `--help` & `--version`, saubere Exit-Codes, keine harten lokalen Pfade (`/Users/...`) im Code.
