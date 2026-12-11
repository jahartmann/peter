# Design-, UX- & Anti-Slop-Prüfkatalog (Apps & Spiele)

**Wichtig für deine Bewertung:** Wink niemals ein schwaches, zusammengewürfeltes oder typisch KI-generiertes Interface als „clean und modern“ durch!
Prüfe Design immer auf **drei Ebenen**:
1. **Fehlerfreiheit** (nichts kaputt, abgeschnitten oder unlesbar)
2. **Kein AI-Slop / Bastel-Look** (bewusste Gestaltung statt Generator-Einheitsbrei)
3. **Plattform- & Genre-Passung** (fühlt sich auf iOS/macOS/Web bzw. als Spiel stimmig und erwachsen an)

---

## 1. Anti-Slop-Check: Typisches „AI-Slop“- & Amateur-Design erkennen

Schlage sofort an (`category: "design"`), wenn du im Code oder auf Screenshots diese Muster siehst:

- **Farb- & Verlaufs-Slop:** Willkürliche Lila-Pink-Cyan-Verläufe auf normalen Werkzeug-Apps, 5 bis 6 bunte Akzentfarben gleichzeitig, leuchtende Neon-Schatten ohne Funktion, bunte Pillen-Badges an jeder zweiten Zeile.
- **Karten-in-Karten-Schachtelung („Box-Slop“):** Dreifach verschachtelte Rahmen/Cards mit dicken Rändern und überall identischen Abständen, sodass das Auge keinen klaren Startpunkt und keine Hierarchie findet.
- **Emoji- & Icon-Salat:** Emojis als Ersatz für echte UI-Icons in Navigation/Buttons oder wild gemischte Icon-Stile (dünne Outline-Icons neben dicken gefüllten Icons).
- **Plattform-Fremdkörper (besonders auf iOS & macOS):**
  - Web-typische Hamburger-Menüs oder selbstgebaute Top-Bars auf iOS statt nativer `TabView` / `NavigationStack` / Sheets.
  - Kaputtes Zurück-Verhalten (eigener Zurück-Button, der die native iOS-Wischgeste vom linken Rand bricht).
  - Unnatürliche Typografie (winzige `< 11pt`-Schriften oder riesige Web-Hero-Überschriften mitten in einer App).
- **Asset- & UI-Slop bei Spielen:**
  - Stilbruch zwischen Spielwelt und Menüs (z. B. liebevolle Pixel- oder 3D-Welt, aber darüber nackte graue System-Buttons oder unleserliche Standardschrift ohne Kontur).
  - Zusammengewürfelte Grafiken mit völlig unterschiedlicher Auflösung, Perspektive oder Farbpalette.

---

## 2. Harte Design- & Layout-Fehler (Visuelle Defekte)

- **Kontrast & Lesbarkeit (Light & Dark Mode):**
  - Dunkle Schrift auf dunklem Grund oder blasse Schrift auf hellem/unruhigem Hintergrund.
  - Halbkaputter Dark Mode (einzelne weiße Flächen oder unsichtbare Icons). Wenn nur ein Modus für diesen Release geplant ist: Farbschema fest pinnen statt kaputten zweiten Modus auszuliefern!
- **Safe Areas, Dynamic Island & Tastatur:**
  - Buttons, Header oder Spiel-HUD (Score, Pause, Herzen) ragen in Dynamic Island, Notch, abgerundete Ecken oder den unteren Home-Indicator.
  - Geöffnete Bildschirmtastatur verdeckt das aktive Eingabefeld oder den „Speichern/Weiter“-Button, und die Tastatur lässt sich nicht wieder schließen.
- **Text-Umbruch & Überlauf:**
  - Abgeschnittene Button-Beschriftungen (`Speich...`), überlappende Elemente auf kleineren Displays (z. B. iPhone SE / schmales Fenster) oder bei längeren deutschen Wörtern.
- **Touch- & Klick-Ziele:** Interaktive Elemente kleiner als `44×44 pt` (iOS) bzw. zu dicht nebeneinander.

---

## 3. Vollständige Screen-Zustände & Text-Hygiene

- **Die 4 Pflicht-Zustände (bei Daten-Screens):**
  1. *Erststart / Leerzustand (Empty State):* Erklärt klar, was hier passiert + direkter Start-Button (keine nackte weiße/schwarze Leere!).
  2. *Ladezustand:* Ruhiges Feedback ohne wildes Layout-Springen.
  3. *Fehler / Offline:* Verständliche Meldung + „Erneut versuchen“ (kein stiller Abbruch, kein roher Fehlercode).
  4. *Erfolgs-Rückmeldung:* Kurzes visuelles/haptisches Signal bei wichtigen Aktionen.
- **Keine Platzhalter (`🚨 Mysterio-Illusion`):** Keine `TODO`, `Lorem ipsum`, `Test`, `Coming soon`-Buttons oder unabsichtlicher Deutsch-Englisch-Mischmasch in der Oberfläche.
