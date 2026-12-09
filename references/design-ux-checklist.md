# Design- & UX-Vollständigkeits-Checkliste

Nutze diese Liste in **Phase 3**, um Code **und** (falls vorhanden) echte Screenshots aus dem Simulator/Browser zu bewerten.

---

## 1. Die 4 Pflicht-Zustände jedes Screens
Jeder zentrale Screen muss alle vier Zustände sauber abdecken:
1. **Empty State (Leerzustand):** Was sieht ein Erstnutzer bei 0 Einträgen? *(Kein leerer weißer Screen – klare Erklärung + direkter Call-to-Action.)*
2. **Loading State:** Spürbares Feedback (Skeleton / Spinner) ohne Layout-Springen.
3. **Error / Offline State:** Klare, menschliche Fehlermeldung + „Erneut versuchen“-Aktion.
4. **Success / Feedback:** Kurze Bestätigung bei wichtigen Aktionen (Gespeichert, Gelöscht, Kopiert).

## 2. Visuelle Konsistenz & Kontrast
- **Light & Dark Mode:** Falls beide unterstützt werden → keine dunkle Schrift auf dunklem Grund, keine harten weißen Boxen im Dark Mode, lesbare Icons & Borders. *(Falls nur ein Modus für v1.0 gedacht ist: Modus explizit fixieren statt halbkaputten Dark Mode auszuliefern!)*
- **Hierarchie:** Pro Screen genau **eine** klare Hauptaktion (Primary CTA); sekundäre Aktionen optisch zurückgenommen.
- **Abstände & Safe Areas:** Kein Inhalt unter der Notch / Dynamic Island / Home Indicator (iOS) oder abgeschnitten am Fensterrand (macOS/Web).
- **Responsive / Fenstergrößen:** Funktioniert auf kleinem iPhone (SE/mini) genauso wie auf großen Screens bzw. beim schmalen macOS-Fenster.

## 3. Interaktion & Bedienbarkeit
- **Touch-/Klick-Ziele:** Mindestens `44×44 pt` auf iOS / `48×48 dp` auf Android für interaktive Elemente.
- **Tastatur-Handling:** Eingabefelder werden nicht von der Bildschirmtastatur verdeckt; `Return`/`Done`-Taste führt logisch weiter.
- **Tote Elemente (`🕸️ Riss im Netz`):** Keine klickbaren Icons/Buttons ohne Handler, keine leeren Tabs.

## 4. Text-, Sprach- & Platzhalter-Hygiene (`🚨 Mysterio-Illusion`)
- Keine `TODO`, `FIXME`, `Lorem ipsum`, `Test 123`, `Coming Soon` oder Entwickler-Scherze in sichtbaren UI-Strings.
- Keine unabsichtliche Sprachmischung (z. B. 80 % Deutsch, aber einzelne Alerts oder Buttons auf Englisch).
- Konsistente Anrede (durchgehend „Du“ oder „Sie“, nicht gemischt).
- Datum, Zahlen und Währungen sauber formatiert.
