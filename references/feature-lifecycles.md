# Kontextbezogene Funktions-Tiefe: Ist jede Funktion für DIESE App zu Ende gedacht?

**Goldene Regel:** Prüfe niemals starr nach einer dummen Abhak-Schablone, aber lass auch keine halben Sachen durchgehen!
Miss jede Funktion immer am **konkreten Zweck dieser App oder dieses Spiels**:
- Fordere **nichts**, was zum gewählten Konzept gar nicht gehört *(z. B. kein Passwort-Reset bei einer reinen Offline-App oder reinem „Sign in with Apple“)*.
- Aber wenn eine Funktion eingebaut ist (oder für das Hauptziel zwingend gebraucht wird), muss sie **in allen für diese App nötigen Schritten komplett ausgebaut** sein. Ist eine Funktion inhaltlich zu mager, benenne konkret, was zum runden Ausbau noch fehlt.

---

## Teil A: Die universelle 6-Fragen-Prüfung (für JEDE beliebige Funktion)

Wende diese 6 Fragen auf jedes Feature im Projekt an – auch auf individuelle Spezialfunktionen, die in keiner Standardliste stehen:

1. **Substanz & Ausbaugrad:** Liefert die Funktion wirklich den versprochenen Nutzen, oder ist sie nur ein dünnes Gerüst? *(Beispiel: Ein „Statistik“-Tab mit nur einer einzigen Zahl ist zu dünn – entweder sinnvoll ausbauen oder weglassen.)*
2. **Einstieg & Vorbedingungen:** Weiß der Nutzer sofort, wie er startet? Werden fehlende Voraussetzungen (z. B. Berechtigung abgelehnt, kein Internet, leere Auswahl) sauber erklärt und abgefangen?
3. **Kompletter Lebenszyklus & Rückwege:** Was man anlegt, startet, verbindet oder aktiviert, muss man im passenden Rahmen auch **ansehen, ändern/pausieren, abbrechen, rückgängig machen oder wieder löschen/trennen** können.
4. **Rand- & Störfälle:** Was passiert bei `0` Einträgen, bei `500` Einträgen, bei sehr langem Text, bei Doppel-Klick, bei App-Wechsel mitten im Vorgang oder bei Verbindungsabbruch?
5. **Feedback & Nachvollziehbarkeit:** Sieht der Nutzer jederzeit, ob gerade etwas lädt, geklappt hat oder fehlgeschlagen ist (inkl. verständlichem Grund + nächstem Schritt)?
6. **Daten- & Sicherheits-Hygiene:** Gehen bei Absturz oder Zurück-Wischen ungesicherte Eingaben verloren? Liegen sensible Daten verschlüsselt am richtigen Ort?

---

## Teil B: Konkrete Referenz-Muster (kontextabhängig anwenden!)

### 1. Login, Registrierung & Konten *(je nach gewählter Auth-Art!)*
- **Bei E-Mail + Passwort:** Eingabevalidierung, sichtbare Passwort-Regeln *vor* dem Absenden, Passwort ein-/ausblenden, Session merken, *Passwort vergessen*, *Passwort zurücksetzen* (echter Flow!), *Passwort ändern* in den Einstellungen, sichere Token-Ablage (Keychain/HttpOnly statt Klartext-Storage), *Abmelden*, **Account + Daten komplett löschen**.
- **Bei Magic Link / Einmal-Code (OTP):** Cooldown + „Code erneut senden“, klare Fehlermeldung bei abgelaufenem Code, automatisches Einfügen aus E-Mail/SMS (`textContentType = .oneTimeCode`), E-Mail-Adresse ändern können, Abmelden, **Account löschen**.
- **Bei Social Login (Apple / Google):** Auf iOS zwingend *Sign in with Apple* dabei, Abbruch des System-Dialogs sauber ohne Fehlermeldung behandeln, Token-Widerruf beim **Account löschen** (Apple-Pflicht!).
- **Ohne Konto (Lokale App / Offline-Spiel):** Keinen Login aufzwingen! Stattdessen prüfen: Wie sind lokale Daten vor Verlust geschützt (iCloud-Backup / Export / Savegame)?

### 2. Editoren, Eingabe, Medien & Kreations-Tools (Text, Audio, Foto, Canvas)
- Schutz vor Datenverlust bei ungespeicherten Änderungen (Auto-Save oder Rückfrage vor dem Schließen).
- Rückgängig / Wiederherstellen (Undo/Redo) oder sicheres Verwerfen bei komplexeren Bearbeitungen.
- Berechtigungen (Kamera, Mikrofon, Fotos, Dateien) erst bei Bedarf anfragen + klarer Hinweis mit Einstellungs-Link, falls abgelehnt.
- Große Dateien blockieren nicht den Hauptthread (Fortschrittsanzeige + Abbrechen-Möglichkeit).

### 3. KI-, Analyse- & Generierungs-Funktionen
- Ehrlicher Ladezustand mit Abbrechen-Button und vernünftigem Timeout (kein ewiges Hängen).
- Leere, kaputte oder abgeschnittene Modell-Antworten sauber abfangen + Retry.
- Kein API-Key im Client-Code! Rate-Limits / Kontingent-Grenzen verständlich kommunizieren.

### 4. Timer, Hintergrund-Aufgaben, Push & Erinnerungen
- Läuft ein aktiver Timer über echte Zeitstempel weiter, wenn die App in den Hintergrund geht oder das Gerät gesperrt wird (statt über `Timer.scheduledTimer` einzufrieren)?
- Wenn Benachrichtigungen Teil des Nutzens sind: Was sieht der Nutzer, wenn er Push-Rechte abgelehnt hat?

### 5. Käufe, Abos & Freischaltungen (IAP / Paywall)
- Preis, Laufzeit und Kündigungshinweis klar vor dem Kauf; Datenschutz & Nutzungsbedingungen (EULA) direkt verlinkt.
- **„Käufe wiederherstellen“** sichtbar und funktionsfähig; Kauf-Abbruch durch den Nutzer erzeugt keine Fehlermeldung.
- Freigeschalteter Pro-Status bleibt auch offline erhalten.

### 6. Listen, Suche, Filter, Einstellungen & Export
- Keine toten Einstellungs-Zeilen oder „Coming soon“-Platzhalter.
- Bei Suche/Filter: „Keine Treffer“-Zustand mit einem Klick zum Zurücksetzen der Filter.
- Beim Löschen wichtiger Daten: Bestätigung oder sofortiges „Rückgängig“ (Undo).
