# Remote Mouse & Keyboard Pro (UI Design 3 — Executive Two-Tone Split)

Zero-lag local Wi-Fi Remote Mouse & Keyboard system:
- **Android APK** (built automatically via **GitHub Actions** — no Android Studio required!)
- **Windows PC Companion Server** (`Python` WebSocket server with `TCP_NODELAY`, QR code pairing, and 4-digit PIN lock)

## Features
- **UI Design 3 (Executive Two-Tone Split)**: Dark slate top touchpad with dot-grid + side volume/scroll rocker + built-in bottom keyboard on one screen.
- **Zero-Lag Wi-Fi WebSocket**: Direct local LAN connection (port `8765`), no internet needed.
- **QR / IP Auto-Connect**: Scan QR code shown in browser/terminal or type IP manually.
- **4-Digit PIN Lock**: Random or custom 4-digit PIN authentication before any command is accepted.
- **Smooth Touchpad**: Move, tap-to-click, double-tap, Left/Right click, drag mode, and 2-finger smooth scroll + dedicated scroll strip.
- **Keyboard & Shortcuts**: Full QWERTY keyboard + quick shortcut pills (`Esc`, `Ctrl+C`, `Ctrl+V`, `Alt+Tab`, `Win`, `Enter`, `Backspace`, arrow keys).
- **Media & Volume Controls**: Dedicated side volume rocker (`+` / `-` / Mute) and media keys (`Prev`, `Play/Pause`, `Next`).

---

## Step 1: Windows PC Server Chalana
1. `pc-server` folder open karein.
2. **`START_SERVER.bat`** double-click karein (Python 3.10+ installed hona chahiye).
   - First run par virtual environment automatically ban kar required packages install ho jayenge.
3. Terminal mein **PC IP Address**, **4-digit PIN**, aur **QR Code** nazar aayega (aur browser mein bhi clean QR Connect card khul jayega).
4. **Windows Firewall**: Agar prompt aaye to **Allow access** (Private networks) par click karein.
5. *(Optional)* Standalone `.exe` banane ke liye **`BUILD_EXE.bat`** run karein — `pc-server/dist/RemoteMouseServer.exe` ready ho jayega.

---

## Step 2: Android APK GitHub Actions se Build Karna
1. GitHub par ek naya repository banayein (e.g. `remote-mouse-pro`).
2. Is `RemoteMousePro` folder ke saare files (`.github/`, `android-app/`, `pc-server/`, `README.md`) repo root par push/upload karein.
3. GitHub repo mein **Actions** tab open karein.
4. **Build Android APK** workflow automatically chal jayega (ya manually **Run workflow** click karein).
5. ~2 minutes baad workflow complete hone par **Artifacts** section se **`RemoteMousePro-APK`** download karein.
6. Zip unzip karke **`app-debug.apk`** apne Android phone mein install karein.

---

## Step 3: Phone ko PC se Connect Karna
1. Phone aur PC **same Wi-Fi network** par connect hon.
2. PC par **`START_SERVER.bat`** chalayein.
3. Phone par **Remote Mouse Pro** app open karein → **Scan QR** tap karein (ya PC IP + Port + 4-digit PIN manually enter karein).
4. Connected status green hote hi touchpad, keyboard, shortcuts, aur volume/media controls instantly kaam karenge!
