# Apple App Store & Mac App Store – Pflichten & Ablehnungsfallen

Nutze diese Liste für alle **iOS-, iPadOS- und macOS-Apps** (SwiftUI, UIKit, AppKit, Expo/React Native, Flutter, Capacitor, Electron/Tauri-Mac).

---

## 🔴 Häufigste Sofort-Ablehnungsgründe (Release-Blocker)

1. **Account-Löschung (Guideline 5.1.1(v)):**
   Bietet die App Konto-Erstellung an, **muss** der Nutzer seinen Account direkt in der App löschen können (nicht nur deaktivieren, nicht nur „Schreib eine E-Mail“).
2. **Sign in with Apple (Guideline 4.8):**
   Bietet die App einen Drittanbieter-Login (Google, Facebook, GitHub etc.) an, **muss** auch *Sign in with Apple* als gleichwertige Option vorhanden sein.
3. **Konto-Zwang ohne Grund (Guideline 5.1.1):**
   Funktionen, die keinen Account erfordern, müssen ohne Login nutzbar sein.
4. **In-App-Käufe & Restore (Guideline 3.1.1 / 3.1.2):**
   - Digitale Inhalte/Features dürfen auf iOS nicht über externe Zahlungslinks verkauft werden (außer genehmigte Ausnahmen).
   - **„Käufe wiederherstellen“ (Restore Purchases)** muss sichtbar vorhanden und funktional sein.
   - Abos müssen Preis, Abrechnungszeitraum, Auto-Renewal-Hinweis sowie Links zu Datenschutz & EULA direkt auf der Paywall zeigen.
5. **Fehlende oder unklare `Info.plist` Usage Descriptions:**
   Jede genutzte Berechtigung (`NSCameraUsageDescription`, `NSPhotoLibraryUsageDescription`, `NSMicrophoneUsageDescription`, `NSLocationWhenInUseUsageDescription`, `NSUserTrackingUsageDescription`, etc.) braucht eine **konkrete, für Nutzer verständliche Begründung** (kein generisches „App needs camera“).
6. **App-Icons & Launch Screen:**
   Kein Default-Xcode-Icon, kein Alpha-Kanal/Transparenz im iOS-App-Icon (`1024×1024`), sauberer Launch Screen ohne Flackern.
7. **Unfertige / Platzhalter-Inhalte (Guideline 2.1 – App Completeness):**
   Abstürze, kaputte Links, „Coming soon“-Screens, Demo-/Lorem-Ipsum-Texte oder fehlende Backend-Erreichbarkeit führen sofort zur Ablehnung.
8. **Privacy Manifest (`PrivacyInfo.xcprivacy`):**
   Erforderlich, wenn Required-Reason-APIs (z. B. `UserDefaults`, File Timestamps, Disk Space, System Boot Time) genutzt werden.

## 🍎 macOS-Spezifika
- **App Sandbox & Entitlements:** Für den Mac App Store zwingend `com.apple.security.app-sandbox = true` mit minimalen Rechten (Network Client, User Selected Files etc.).
- **Direktvertrieb außerhalb des Mac App Store:** Code-Signing mit Developer ID + **Apple Notarization** + Hardened Runtime.
- **Native Erwartungen:** Menüleiste (Über, Einstellungen `⌘,`, Beenden `⌘Q`), Fenster lässt sich schließen und per Dock-Klick wieder öffnen, saubere Mindest-Fenstergröße.

## 📋 Store-Einreichungs-Check (vor Upload)
- Demo-Account für das Apple Review-Team vorbereitet (falls Login nötig)?
- Datenschutzerklärung-URL live erreichbar (HTTPS, kein 404)?
- Support-URL live erreichbar?
- Alle Debug-Flags, lokale `localhost`-URLs und Test-Menüs im Release-Build deaktiviert?
