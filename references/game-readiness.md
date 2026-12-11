# 🎮 Spiele-Prüfkatalog (iOS, macOS, Mobile & Desktop)

Nutze diesen Katalog in **Phase 2 & 3**, sobald das Projekt ein **Spiel** (oder eine spielerische App mit Game-Loop) ist.
Ein Spiel scheitert selten an fehlenden Formularen, sondern an **zu dünnem Inhalt, totem Spielgefühl, kaputten Unterbrechungen auf iOS oder zusammengewürfeltem Slop-Look**.

---

## 1. Substanz & Apple Guideline 4.2 / 4.3 („Reicht das überhaupt als Spiel?“)
Sei hier komplett ehrlich. Apple lehnt zu dünne Mini-Games und generische Klone regelmäßig nach **Guideline 4.2 (Minimum Functionality)** und **4.3 (Spam / Copycat)** ab:
- **Trägt der Core-Loop länger als 3 Minuten?** Gibt es spürbare Progression, steigenden Anspruch, verschiedene Level/Wellen/Gegner/Aufgabentypen oder einen motivierenden Highscore-/Run-Loop? Wenn nach 2 Runden alles gesehen ist, sag klar: *Aktuell noch eine Tech-Demo, kein fertiges Spiel.*
- **Eigener Dreh bei bekannten Genres:** Ein Puzzle-, Arcade-, Runner- oder Kartenspiel ist völlig legitim, braucht aber mindestens eine eigene Mechanik, clevere Level-Ideen oder einen stimmigen eigenen Stil. Ein nackter Flappy-/2048-/ Pong-Nachbau ohne eigenen Kniff fällt im Review und bei Spielern durch.
- **Klarer Einstieg ohne Textwand:** Lernt man die Steuerung in den ersten 15 Sekunden direkt im Spiel (Learning by Doing), statt 4 Seiten Tutorial-Text lesen zu müssen?

## 2. Spielgefühl („Game Feel“ / „Juice“) & Steuerung
Ein Spiel kann technisch bugfrei sein und sich trotzdem schlecht anfühlen:
- **Unmittelbares Feedback:** Hat jede wichtige Aktion spürbare Rückmeldung (Treffer-Effekt, kurze Animation, Soundeffekt, auf iOS passende Haptik via `UIImpactFeedbackGenerator` / CoreHaptics)? Ohne Feedback wirkt Gameplay starr und leblos.
- **Steuerung & Hitboxen:** Reagiert die Eingabe verzögerungsfrei? Sind Buttons und Touch-Zonen großzügig genug (auch für schnelle Daumenbewegungen) und verzeihen minimale Randtreffer (Coyote Time / faire Kollisionsboxen)?
- **Kein Konflikt mit iOS-Systemgesten:** Bei Spielen am unteren Bildschirmrand muss `preferredScreenEdgesDeferringSystemGestures` gesetzt sein, damit ein schneller Wisch nicht versehentlich die App schließt.
- **Schneller Neustart:** Nach „Game Over“ muss man in maximal 1 Klick ohne langes Warten direkt den nächsten Versuch starten können.

## 3. Visuelle Stimmigkeit & Anti-Slop bei Spielen
- **Einheitlicher Grafikstil statt Asset-Salat:** Passen Spielfiguren, Hintergrund, Effekte und UI-Menüs stilistisch zusammen? *(Typischer Spiele-Slop: Pixel-Art-Sprites vor hochauflösendem KI-Hintergrundbild und darüber nackte Standard-SwiftUI-/HTML-Buttons.)*
- **HUD & Lesbarkeit im Gefecht:** Sind Score, Leben/Timer und Pause-Button vor *jedem* Spielhintergrund sofort lesbar (Kontrast, Outline/Schatten, passende Spiel-Typografie statt nackter 12pt-Systemschrift)?
- **Safe Areas & Dynamic Island:** Liegen Pause-Button, Lebensanzeige oder Währung auf dem iPhone **sicher außerhalb** von Dynamic Island, Notch, abgerundeten Display-Ecken und Home Indicator?
- **Orientierung fixiert:** Ist Portrait oder Landscape bewusst festgelegt, statt beim Drehen des Handys das Spielfeld zu zerreißen?

## 4. iOS- & Mobile-Lebenszyklus (Häufigste Praxis-Bugs)
- **Auto-Pause bei Unterbrechung (Pflicht!):** Kommt ein Anruf rein, zieht der Nutzer das Control Center / Notification Center herunter oder wechselt kurz die App (`scenePhase != .active` / `willResignActive`), **muss** ein Echtzeit-Spiel sofort sauber pausieren!
- **Audio-Anstand auf iOS:**
  - Respektiert das Spiel den **physischen iOS-Stummschalter**?
  - Würgt das Spiel laufende Podcasts/Spotify des Nutzers beim Start **nicht** ungefragt ab (`AVAudioSession.Category.ambient` nutzen, solange der Nutzer eigene Musik hört)?
  - Gibt es getrennte, leicht erreichbare Schalter für **Musik** und **Soundeffekte** (und Haptik)?
- **Performance, Akku & Hitze:** Läuft die Framerate (60/120 fps) stabil ohne Ruckler beim ersten Sound-/Partikel-Spawn (Preloading)? Im Pause-Menü oder auf statischen Screens darf die Engine nicht unnötig mit 120 fps den Akku leerbrennen.
- **Spielstand & Fortschritt:** Wird der Fortschritt/Highscore sofort nach jeder Runde lokal (und optional via iCloud / Game Center) gesichert, sodass ein App-Kill nichts verliert?
