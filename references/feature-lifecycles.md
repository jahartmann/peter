# Feature-Lebenszyklen: Wann ist ein Feature wirklich „zu Ende gedacht“?

Nutze diese Referenz in **Phase 3**, um jedes *vorhandene* Feature der App auf echte Vollständigkeit zu prüfen.
**Wichtig:** Prüfe immer nur Features, die in der App tatsächlich existieren – verlange niemals neue Features!

---

## 1. Authentifizierung & Accounts
Falls die App Login / Registrierung / Benutzerkonten hat:
- **Registrierung:** E-Mail-/Eingabevalidierung, klare Passwort-Richtlinie (sichtbar *vor* dem Absenden), doppelte Registrierung sauber abgefangen, Zustimmung zu AGB/Datenschutz.
- **Anmeldung:** Fehlermeldungen verständlich (ohne Account-Enumeration-Leaks), „Angemeldet bleiben“ / Session-Persistenz, sicheres Speichern von Tokens (Keychain/Keystore/HttpOnly-Cookie – **nicht** `UserDefaults`/`localStorage` für Klartext-Passwörter).
- **Passwort-Lebenszyklus (nur bei Passwort-Auth):** Passwort anzeigen/verbergen-Toggle, *Passwort vergessen*, *Passwort zurücksetzen* (echter Flow, kein Stub!), *Passwort ändern* in den Einstellungen.
- **Social Login:** Wenn Drittanbieter-Login (Google, GitHub, Meta) auf iOS existiert → **Sign in with Apple** vorhanden? (Sonst Apple-Blocker!)
- **Abmeldung & Austritt:** *Abmelden* löscht lokale Session/Caches sauber; **Account löschen** (inkl. Bestätigungsdialog + echter Datenlöschung – Pflicht im Apple App Store!).

## 2. CRUD & Nutzerdaten (Erstellen, Ansehen, Bearbeiten, Löschen)
- **Erstellen:** Validierung, Schutz vor Doppel-Submit (Button disabled während Request), sinnvolle Defaults.
- **Ansehen:** Leerzustand (Empty State beim allerersten Start), lange Texte/Namen brechen sauber um, Sortierung/Pagination oder stabiles Scrollen bei vielen Einträgen.
- **Bearbeiten:** Abbrechen-Button mit Schutz vor versehentlichem Datenverlust („Ungesicherte Änderungen verwerfen?“).
- **Löschen:** Sicherheitsabfrage oder Rückgängig-Snackbar (Undo); abhängige Referenzen sauber bereinigt.
- **Persistenz:** Überleben Daten einen App-Neustart / Crash?

## 3. Onboarding & Erststart
- Versteht ein neuer Nutzer in 10 Sekunden, was die App tut?
- Keine Pflicht-Registrierung vor dem ersten Nutzen, falls die App auch lokal/als Gast funktioniert (Apple Guideline 5.1.1!).
- Berechtigungen (Kamera, Push, Standort, Mikrofon) werden **erst im Kontext** angefragt, nicht als Wand direkt beim App-Start.
- Wenn der Nutzer eine Berechtigung ablehnt: Freundlicher Fallback + direkter Link in die Systemeinstellungen.

## 4. Zahlungen, Abos & Paywall (IAP / Stripe)
- Klare Preis-, Laufzeit- und Kündigungsangaben *vor* dem Kauf.
- **„Käufe wiederherstellen“ (Restore Purchases)** sichtbar & funktionsfähig (Apple-Pflicht!).
- Ladezustand beim Kauf, Abbruch durch den Nutzer wird **nicht** als hässlicher Fehler angezeigt.
- Sandbox-/Test-Keys nicht fälschlich in Produktion aktiv (und umgekehrt).
- Link zu Nutzungsbedingungen (EULA) und Datenschutz direkt auf der Paywall.

## 5. Suche, Filter & Navigation
- Kein Treffer → hilfreicher „Keine Ergebnisse“-Zustand + Filter-Reset-Button.
- Tastatur lässt sich sauber schließen; Zurück-Navigation (Swipe-Back auf iOS, Hardware-Back auf Android, Browser-Back im Web) funktioniert ohne Endlosschleifen.
- Deep-Links / unbekannte URLs (404-Seite im Web) sauber abgefangen.

## 6. Einstellungen, Profil & Rechtliches
- Alle sichtbaren Menüpunkte tun wirklich etwas (keine leeren „Coming soon“-Buttons!).
- Datenschutz, Impressum/Kontakt, Support-Möglichkeit (z. B. E-Mail/Feedback) und App-Version sichtbar.
- Daten-Export / Backup, falls die App wertvolle Nutzerinhalte speichert.

## 7. Netzwerk, Sync & Offline-Verhalten
- Was passiert im Flugmodus / ohne Internet? Kein unendlicher Spinner, kein Absturz, sondern klarer Hinweis + Retry-Button.
- Timeouts gesetzt; Fehler zeigen verständliche Sprache statt roher Stacktraces oder `HTTP 500`.
