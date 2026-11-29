# ⚡ M7L TERMUX

**A Termux-based Android terminal with a full app interface: 400+ built-in tools, network radar, Tor / VPN privacy, a private Tor browser and a smart package installer. Arabic and English.**

![Version](https://img.shields.io/badge/version-3.7.16-00E5A0?style=for-the-badge)
![Android](https://img.shields.io/badge/Android-7.0%2B-3DDC84?style=for-the-badge&logo=android&logoColor=white)
![Tools](https://img.shields.io/badge/tools-406-FF2E63?style=for-the-badge)
![Root](https://img.shields.io/badge/root-optional-7C6CF5?style=for-the-badge)
![Based on](https://img.shields.io/badge/based%20on-Termux-000000?style=for-the-badge&logo=gnometerminal&logoColor=white)
![M7L TEAM](https://img.shields.io/badge/by-M7L%20TEAM-00E5FF?style=for-the-badge)

### 📥 [Download APK](../../releases/latest)

<img src="screenshots/01-home.jpg" width="23%"> <img src="screenshots/02-tools.jpg" width="23%"> <img src="screenshots/05-net-defense.jpg" width="23%"> <img src="screenshots/06-privacy.jpg" width="23%">

🧰 **[Full tools list (406)](TOOLS.md)**

---

## 📖 About

M7L TERMUX is a Termux-based app built by **M7L TEAM**. It keeps the real Linux terminal and adds a full app interface on top, so you can use hundreds of tools without typing commands. You can still open the normal terminal at any time.

| | |
|---|---|
| **App name** | M7L TERMUX |
| **Package** | `com.termux` |
| **Version** | 3.7.16 (386) |
| **Base project** | [Termux](https://github.com/termux/termux-app) |
| **Languages** | English • Arabic |
| **Root** | Not required. Some network features work better with root. |

---

## ✨ Features

### 🏠 Main menu
Every part of the app is one tap away: Terminal settings, Tools, Network management, Open terminal, Privacy (Tor / VPN), Tor Browser and Settings.

### 🧰 Tools: 406 tools in 61 groups
<img src="screenshots/02-tools.jpg" width="23%"> <img src="screenshots/03-network-tools.jpg" width="23%"> <img src="screenshots/04-osint.jpg" width="23%">

- **6 sections:** Wi-Fi & network (101), OSINT & lookups (102), Downloads (20), Media (77), Everyday tools (55), More tools (51).
- **96 tools have their own native screen.** The rest run in a built-in console with forms, so you never have to type a command.
- Search all tools from one search box.
- Libraries are installed automatically the first time you run a tool.
- **Video & music downloader** for YouTube, TikTok, Instagram, X, Facebook, Snapchat and 1000+ sites (yt-dlp):
  - Best quality, choose quality, MP3 or other audio formats, playlists, parts of a video, subtitles, thumbnails and batch downloads.
  - Instagram works without a login.
  - Files are sorted into `Download/M7L TERMUX/` → `video` • `music` • `images` • `apk` • `file`.
- **Your own tools:** put a folder in `app/src/main/assets/FOLDER/<SECTION>/<ToolName>/` containing a `main.py` or a `.sh` script. It appears in the app as its own section.

➡️ See every tool in **[TOOLS.md](TOOLS.md)**.

### 📡 M7L NET DEFENSE: network management
<img src="screenshots/05-net-defense.jpg" width="23%">

- **Radar:** a live scan of your Wi-Fi that finds every device, with its maker, host name and the time it was first seen.
- **Devices:** trust or untrust devices, name them, scan their open ports, and block or unblock them on the router.
- **Intruder alarm:** you get a notification when a new device joins.
- **Router:** ad blocking for the whole house through DNS. You can teach the app your router's pages (any brand) for Wi-Fi, blocking and settings.
- **Speed and protection:** an internet speed gauge and a security score.
- **Privacy on screen:** IP addresses are masked as `192.168.•••.•••` until you tap the 👁 eye.
- Works without root in limited mode. With root you get full control.

### 🔒 Privacy: Tor / VPN
<img src="screenshots/06-privacy.jpg" width="23%">

- Hide your IP with one tap.
- Choose what to protect: only the **Terminal**, or the **Whole phone** (VPN).
- Choose the exit country: Auto, USA, Germany, Netherlands and more.

### 🧅 M7L Tor Browser
<img src="screenshots/07-tor-browser.jpg" width="23%">

- Private browsing through the Tor network, with support for `.onion` sites.
- WebRTC is blocked, third-party cookies are off, and everything is wiped on exit.
- Shortcuts to Check Tor, DuckDuckGo (.onion), BBC (.onion), Wikipedia and My IP.

### 🖥️ Terminal & terminal settings
<img src="screenshots/08-terminal-settings.jpg" width="23%"> <img src="screenshots/09-terminal.jpg" width="23%">

- **Install a tool:** type a name only. The app picks `pkg` or `pip` and shows a progress panel.
- **One-tap buttons:** Update, Upgrade, Update + Upgrade + Fix, Storage access, Installed tools, Clean cache.
- **Download basic tools:** Python, git, curl, nmap, ffmpeg, Node.js, PHP, Ruby, clang, Tor and more in one tap. The installer waits if another install is running instead of failing.
- **M7L terminal:** a styled tab bar, a custom prompt, missing commands installed automatically, and correct Arabic text in Python output.

### ⚙️ Settings
<img src="screenshots/10-settings.jpg" width="23%">

- Language: **English / Arabic**.
- Terminal mode: **Normal / Root**. Root mode needs Magisk or KernelSU.
- My accounts: links to the M7L TEAM channels.

### ➕ More
- **Building source:** turn source code into an APK, ELF or PKG on the phone.
- **Reverse image search:** similar images, links and details.
- **Optional sign-in** for downloads that need an account, such as private posts. The login stays on the phone only.

---

## 🚀 How to use
1. Install the APK and open **M7L TERMUX**. Wait for the first setup of the Linux environment.
2. Open **Terminal Settings → Download basic tools** (once).
3. Open **Tools**, pick a section, and run any tool.

## 📋 Requirements
- Android 7.0+ (the `apt-android-7` packages need Android 7 or newer).
- About 500 MB of free space for the basic tools.
- **Note:** the package name is `com.termux`, so remove the original Termux before installing.

---

## 🛠️ Build from source

| | |
|---|---|
| **Package** | `com.termux` |
| **minSdk / targetSdk / compileSdk** | 21 / 28 / 36 |
| **Bootstrap variant** | `apt-android-7` |
| **Java** | 17 (Android Studio JBR) |

The Termux bootstrap packages (`bootstrap-*.zip`) are **not** in the repository. Gradle downloads them automatically on the first build and checks their checksums.

```bash
git clone https://github.com/m7ldev/M7L-TERMUX.git
cd M7L-TERMUX
./gradlew assembleDebug
# APKs: app/build/outputs/apk/debug/termux-app_apt-android-7-debug_<abi>.apk
```

Or open the folder in **Android Studio** and use **Build → Assemble Project**.

| Folder | What it holds |
|---|---|
| `app/src/main/java/com/termux/app/M7L*` | M7L screens (home, tools, network, privacy, browser …) |
| `app/src/main/assets/tool/` | The 406 built-in tools + `catalog_native.json` |
| `app/src/main/assets/FOLDER/` | Your own tools (sections → tool folders → `.py` / `.sh`) |
| `app/src/main/assets/myterm/` | Terminal helpers: installer, bashrc, Arabic fix, auto-install |
| `m7l-generator/`, `tools-generator/` | Generators that build the tool scripts |

---

## 🙏 Source & credits

| Project | License |
|---|---|
| [Termux app](https://github.com/termux/termux-app) (terminal, emulator, shared libraries) | GPLv3 / Apache 2.0, see [LICENSE.md](LICENSE.md) |
| [Termux packages](https://github.com/termux/termux-packages) (bootstrap) | Per-package licenses |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp), [Tor](https://www.torproject.org), [nmap](https://nmap.org), [FFmpeg](https://ffmpeg.org) | Their own licenses, installed at run time |

The original Termux README is kept at [docs/TERMUX-UPSTREAM-README.md](docs/TERMUX-UPSTREAM-README.md).

---

### 👨‍💻 M7L TEAM

Developed and designed by **M7L TEAM**.

[![YouTube](https://img.shields.io/badge/YouTube-@androidplus4494-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://youtube.com/@androidplus4494)
[![Instagram](https://img.shields.io/badge/Instagram-m7l.misoz-E4405F?style=for-the-badge&logo=instagram&logoColor=white)](https://www.instagram.com/m7l.misoz)
[![Telegram](https://img.shields.io/badge/Telegram-m7lmisoz-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/m7lmisoz)
[![X](https://img.shields.io/badge/X-m7lmisoz-000000?style=for-the-badge&logo=x&logoColor=white)](https://x.com/m7lmisoz)
[![PayPal](https://img.shields.io/badge/PayPal-hakrm7l-003087?style=for-the-badge&logo=paypal&logoColor=white)](https://www.paypal.com/paypalme/hakrm7l)

---

## ⚖️ Rights

**© 2026 M7L TEAM — M7L TERMUX.** The M7L interface, tools and design are by M7L TEAM.
The Termux core keeps its own license ([LICENSE.md](LICENSE.md)). Under GPLv3, this source stays open.

Use the network and OSINT tools only on your own devices and networks, or with permission.

⭐ If you like the project, give it a star!
