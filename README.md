<div align="center">

<img src="assets/banner.svg" alt="Peter // Release- und Update-Check" width="100%" />

<p>
  <strong>🇩🇪 Deutsch</strong> · <a href="README.en.md">🇬🇧 English</a>
</p>

</div>

---

## Worum es geht

Wer selbst Apps baut, kennt das Problem: Man hat mehrere Projekte bei 80 oder 90 Prozent auf der Platte liegen, veröffentlicht sie aber nicht. Entweder verzettelt man sich monatelang in Nebenfeatures, weil alles perfekt sein soll. Oder man merkt erst kurz vor knapp, dass beim Login die Account-Löschung fehlt, der Dark Mode halb kaputt ist oder die eigentliche Hauptfunktion noch zu dünn ist, um neben bestehenden Apps zu bestehen.

Dafür habe ich **Peter** gebaut (in Anlehnung an Peter Parker). Es ist ein Skill für **Antigravity, Claude Code, Codex und Grok** mit eigenem kleinen Terminal-Menü und einer lokalen Live-Webview.

<div align="center">
  <img src="assets/dashboard-preview.png" alt="Peter Live-Webview" width="100%" />
</div>

---

## Was Peter konkret prüft

Peter winkt nichts blind durch, bremst dich aber auch nicht mit endlosen Wunschlisten aus:

1. **Steckbrief & kurze Rückfragen:** Er erkennt automatisch, ob es eine **App oder ein Spiel** (sowie Erst-Release oder Update) ist, und liest Hauptziel, Funktionen, Zielgruppe und Stack aus dem Code. Wenn vor dem großen Scan noch etwas unklar ist, stellt er 2 bis 4 gezielte Fragen.
2. **Kompakter Einschätzungsbogen (6 Punkte):** Statt ewig langem Text bekommst du eine direkte Bewertung zu *Hauptziel / Core-Loop, eigenem Ansatz / Umfang, Feature-Tiefe, Design & Anti-Slop, Fokus vs. Ballast* und *echten Store-Chancen*.
3. **Kontextbezogene Funktions-Tiefe (nicht starr):** Peter prüft jede Funktion gemessen an dem, was genau deine Anwendung braucht. Hat sie z. B. einen Passwort-Login, müssen Regeln, Merken, Vergessen, Reset, Ändern, Verschlüsselung und Account-Löschung sitzen; bei einem Offline-Spiel fordert er keinen Login, prüft dafür aber Savegames, Auto-Pause bei Anruf/App-Wechsel und iOS-Stummschalter.
4. **Spiele-Check & Anti-Slop-Design:**
   - **Für Spiele (speziell iOS/Mobile):** Prüft Core-Loop, Spielgefühl (Haptik, Audio, Feedback), Dynamic-Island-/Safe-Area-Abstände und sagt ehrlich, wenn der Umfang noch auf Tech-Demo-Niveau ist (Apple Guideline 4.2 Risiko).
   - **Gegen kaputtes & AI-Slop-Design:** Erkennt Layout-Fehler, schlechten Kontrast, willkürliche Neon-Verläufe, verschachtelte Box-Wüsten oder zusammengewürfelte Spiel-Grafiken im Code und auf echten Simulator-/Browser-Screenshots.
5. **Ausbalanciert in beide Richtungen:**
   - Überflüssiger Nebenkram wandert auf spätere Updates (`v1.1+`) oder wird für v1.0 sauber ausgeblendet (`Einspinnen`).
   - Ist der Inhalt oder eine Kernfunktion aber noch zu dünn ausgebaut, sagt er das genauso deutlich. Und wenn es rund ist: **Fertig, nichts mehr dranbauen, ab in den Store.**
6. **Für neue Releases, Updates & zwei Sitzungen parallel:** Über `git tag` prüft Peter Updates inkl. Daten-Migration und Store-Release-Notes. Lässt du `peter web` offen, während eine zweite Sitzung `.peter/HANDOFF.md` abarbeitet, hakt `peter check B-01` erledigte Punkte live im Browser ab.

---

## Installation

### Direkt per Git-Link in die Skill-Bibliothek
In Code-Agents (Desktop oder Web) einfach die Repo-URL als Skill hinterlegen:
```text
https://github.com/jahartmann/peter
```
*(Über die Skills-CLI: `npx skills add jahartmann/peter`)*

### Lokal mit Terminal-Tool (`peter`)
```bash
git clone https://github.com/jahartmann/peter.git
cd peter && ./install.sh
```
Das richtet die Symlinks für **Antigravity / Codex** (`~/.agents/skills/peter`), **Claude Code** (`~/.claude/skills/peter`) und den Terminal-Befehl `peter` ein.
Für **Grok** oder reine Browser-Chats liegt die Einzeldatei unter [`dist/peter-portable-prompt.md`](dist/peter-portable-prompt.md).

---

## Bedienung (Chat & Terminal)

| Aktion | Eingabe |
| :--- | :--- |
| **Im KI-Chat starten** | `/peter` *(oder: `Peter, prüfe die App für den Release.`)* |
| **Interaktives Terminal-Menü** | `peter` |
| **Live-Webview im Browser öffnen** | `peter web` |
| **Aktuellen & alte Berichte im Terminal lesen** | `peter read` *(Verlauf: `peter read --history`)* |
| **Übergabe für Code-Agent kopieren** | `peter handoff --agent claude --copy` *(auch `codex`, `antigravity`, `grok`)* |
| **Erledigten Punkt abhaken** | `peter check B-01` |
| **Stand + PDF im Verlauf archivieren** | `peter snapshot --pdf` |
| **Mit Beispieldaten testen** | `peter demo && peter web` *(Spiel: `peter demo --game` · Update: `peter demo --update`)* |
| **Skill aktualisieren** | `peter update` |
| **Kleines Easter Egg** | `peter pizza` |

Alle lokalen Berichte, Exporte (`.md` für KI, `.pdf` für einen selbst) und der Verlauf landen im jeweiligen Projekt unter `.peter/` (inkl. eigenem `.gitignore`) und lassen sich mit `peter clean` jederzeit wieder entfernen.

<details>
<summary><strong>🕸️ Begriffe kurz erklärt (Was bedeuten Tingle, Bugle, Einspinnen & Co.?)</strong></summary>

<br />

Peter nutzt an ein paar Stellen Begriffe aus dem Spider-Man-Kosmos als feste Kurzbezeichnungen:

| Begriff | Was technisch dahintersteckt |
| :--- | :--- |
| **🕸️ Netz-Scan** | Erster Code-Durchlauf: liest Stack, Funktionen, Zielgruppe und Version aus dem Projekt aus. |
| **⚡ Peter-Tingle** | Schlägt an, wenn die App vom eigentlichen Hauptziel abdriftet, im Kern noch zu dünn ist oder ein klarer Store-Blocker vorliegt. |
| **📸 Bugle-Test** | Live-Prüfung mit echten Screenshots aus dem iOS-Simulator, macOS oder Browser (angelehnt an den *Daily Bugle*, der echte Fotos sehen will statt Behauptungen). |
| **✂️ Einspinnen** | Ein halbfertiges Nebenfeature für den aktuellen Release sauber ausblenden/deaktivieren, statt wochenlang daran weiterzubauen. |
| **🎨 Design-Slop** | Typischer KI-/Generator-Look (willkürliche Neon-Verläufe, 3-fach verschachtelte Boxen, Stilbruch zwischen Spielwelt und Menü) oder fehlerhaftes Layout. |
| **📉 Zu dünn** | Inhalt oder Funktion reicht für echte Nutzer bzw. Apple Guideline 4.2 noch nicht aus und muss vor dem Release ausgebaut werden. |
| **🚨 Mysterio-Illusion** | Etwas sieht im UI fertig aus, dahinter steckt aber nur ein `TODO`-Alert, Mock-Daten oder ein Test-Key. |
| **🕸️ Riss im Netz** | Toter Button, kaputte Route oder ein Endlos-Spinner ohne Fehlerbehandlung. |
| **🍕 Pizza Time** | 100 % Store-Freigabe: `0` Blocker und `0` offene Entscheidungen. |

</details>

---

<div align="center">
  <sub>Gebaut aus der Praxis · <a href="LICENSE">MIT Lizenz</a> · <a href="README.en.md">English Version</a></sub>
</div>
