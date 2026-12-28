# I-DS — I.os Download Support

**Formerly Stratum Download Studio · Tool by InShaLIve.os**

[![Python 3.10+](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![GUI: PyQt6](https://img.shields.io/badge/GUI-PyQt6-green.svg)](https://riverbankcomputing.com/software/pyqt/)
[![yt--dlp](https://img.shields.io/badge/Media%20Engine-yt--dlp-red.svg)](https://github.com/yt-dlp/yt-dlp)
[![Browser Support](https://img.shields.io/badge/Extensions-Chrome%20%7C%20Firefox-orange.svg)](#-browser-extension-setup)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An advanced, open-source **desktop Internet Download Manager (IDM)** alternative built with Python and PyQt6. Features native Chrome & Firefox browser extensions, multi-segmented accelerated downloading, media stream sniffing, and integrated FFmpeg format transcoding.

## Release status

- **Public `main` is the v1.0.0 release snapshot**, published in October 2026 (development ran from July 2026; the release was squash-published to `main`).
- **I-DS beta development lives on [PR #1](https://github.com/inshalstratrum/I-DS/pull/1)** (`feature/i-ds-foundation`, "I-DS beta"): native Windows Qt file downloads, improved Chrome/Edge interception, and installer UX fixes. That PR is a **draft and unmerged**; it is not part of the v1.0.0 release and its features are not part of the stable release. The latest source checkpoint is `f31f6ff`; the recorded December 26 gate passed 353 Python and 52 JavaScript tests, with isolated installed-app QA. That private candidate is not a public installer; real-world acceptance and redistribution checks remain open.
- Detailed phase-by-phase history, audits, and handoff notes are in [`docs/`](docs/), including [`docs/CURRENT_STATE.md`](docs/CURRENT_STATE.md).

## Why this exists

Browser downloads and video saving remain awkward: browsers offer limited queueing, no segmented acceleration, and unreliable media capture on complex sites. The legacy Stratum release pairs a desktop download manager with native browser extensions and the yt-dlp engine, so a click in the browser hands off to an accelerated, resumable, locally controlled download with optional FFmpeg post-processing.

## My role

I defined the product requirements (accelerated segmented downloading, browser handoff, media extraction, conversion presets), designed the browser-to-desktop WebSocket handoff and the media detection/verification pipeline at the behaviour level, selected the stack (PyQt6, yt-dlp, FFmpeg), and directed implementation by AI coding agents. I reviewed outputs, ran and reviewed the test suites, and manage releases. The [`docs/`](docs/) folder preserves the phase handoffs and audit trail of that direction.

## 🌟 Key Capabilities

### 1. 🚀 Accelerated Multi-Connection Engine
* **Segmented Chunk Downloading**: Splits files into parallel chunks to saturate available bandwidth.
* **Resilient Pause & Resume**: Seamlessly resumes broken or interrupted downloads without losing data.
* **Automatic Retry & Reconnection**: Handles network dropouts gracefully with exponential backoff.

### 2. 🌐 Native Browser Integration
* **Chrome / Edge Extension** (`browser_extension/`): Manifest V3 extension capturing file downloads and web video streams directly from your browser.
* **Firefox Extension** (`firefox_extension/`): Native Firefox add-on with web media detection hooks.
* **Local WebSocket Bridge**: Instant, low-latency communication between browser tabs and the desktop application on `127.0.0.1`.

### 3. 🎥 Universal Video & Audio Extraction
* **Powered by yt-dlp**: Extracts high-resolution streams from thousands of websites (YouTube, Vimeo, TikTok, Facebook, Twitter/X, Instagram, and more).
* **Format & Quality Picker**: Select video resolutions (4K, 1440p, 1080p, 720p) or extract audio tracks directly.
* **Cookie & Session Authentication**: Optional, opt-in browser-profile handoff for logged-in media via yt-dlp `cookiesfrombrowser`; sessions are fresh per attempt and cookies are neither transferred by the extension nor exposed in logs.

### 4. 🎛️ Post-Download Media Converter
* Automatically transcodes completed downloads using FFmpeg:
  * **Video**: MP4 (H.264/AAC), MKV, WebM (VP9/Opus)
  * **Audio**: MP3, M4A, FLAC, WAV
* **Faststart Optimization**: Automatically injects MP4 `+faststart` moov flags for immediate web playback.
* **Verified outputs**: final FFprobe container, stream, and codec verification on converted files.

---

## 📂 Repository Structure

```
I-DS/
├── stratum_download_studio.py     # Main PyQt6 desktop application
├── stratum_dependency_policy.py   # Secure dependency isolation and yt-dlp bridge
├── StratumDownloadStudio.pyw      # Windowless launcher entrypoint
├── START STRATUM DOWNLOADER.cmd   # Windows 1-Click launcher
├── browser_extension/             # Chrome / Chromium Manifest V3 extension
├── firefox_extension/             # Mozilla Firefox extension
├── docs/                          # Architecture, audits, phase handoffs & FAQ
├── test_*.py                      # Automated test suite (security, converter, detection, yt-dlp)
├── requirements.txt               # Python dependencies
├── requirements-yt-dlp.lock       # Pinned yt-dlp dependency set
├── stratum-download-studio-logo.svg / .ico
├── .gitignore
├── LICENSE                        # MIT License
└── README.md
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
* **Windows 10 / 11**, macOS, or Linux
* **Python 3.10+**
* **FFmpeg**: Installed on system PATH (or placed in application folder) for video remuxing and conversions.

### 2. Installation
Clone the repository and install requirements:

```bash
git clone https://github.com/inshalstratrum/I-DS.git
cd I-DS
pip install -r requirements.txt
```

### 3. Launching Application
Double-click `START STRATUM DOWNLOADER.cmd`, or run:

```bash
python stratum_download_studio.py
```

---

## 🧩 Browser Extension Setup

### Google Chrome / Microsoft Edge / Brave
1. Open `chrome://extensions` in your browser.
2. Enable **Developer mode** (toggle in top right).
3. Click **Load unpacked** and select the `browser_extension/` folder from this repository.
4. Pin the legacy Stratum extension to your toolbar.

### Mozilla Firefox
1. Open `about:debugging#/runtime/this-firefox` in Firefox.
2. Click **Load Temporary Add-on...**.
3. Select `manifest.json` inside the `firefox_extension/` folder.

---

## 🧪 Running Automated Tests

Run the test suite to verify media detection, converter controls, security sandboxing, and yt-dlp integration:

```bash
python -m unittest test_media_detection.py
python -m unittest test_converter_controls.py
python -m unittest test_security.py
python -m unittest test_ytdlp_capabilities.py
python -m unittest test_ytdlp_dependency.py
```

## Tests and verified status

Recorded at the Phase 2A.7D.1 baseline (July 2026, see `docs/CURRENT_STATE.md`):

- Full pytest suite of **288 tests** passed in a one-time full run.
- **254** focused extension/security tests, **15** focused extension contracts, and **47** deterministic offline JS tests passed.
- A separate FAQ acceptance check passed.
- **Manual live-site retests were still required before release** (Facebook/Instagram/TikTok feeds and modals, delayed Shaka/Brightcove, NYTimes custom frames, NLM audio, an authorized login-required post, real MP4/WebM playback) and remain the user's responsibility.

These suites have **not been re-executed** as part of this documentation update, and website changes since the baseline can affect media extraction regardless of local tests.

## Maturity and known limitations

- **v1.0.0 desktop core is stable for its tested scope**; the beta work on PR #1 is explicitly unfinished (Firefox live integration untested there).
- **Website drift**: media extraction depends on site layouts and yt-dlp extractors; capabilities age as websites change (`docs/15_WEBSITE_COMPATIBILITY_MATRIX.md` records the audited scope).
- **Windows-first**: the one-click launcher targets Windows; other platforms run via `python`.
- **Developer-mode extensions**: browser extensions must be loaded unpacked (not store-signed).
- **Packaging not rerun**: the v1.0.0 release snapshot was published without a fresh packaging run (`docs/CURRENT_STATE.md`).
- **Legacy release testing:** the v1.0.0 tests run locally; independent Windows CI exists on the separate beta branch.

## Upstream projects & attribution

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) — the media extraction engine (MIT licence); used as a pinned dependency and credited here as upstream.
- [PyQt6](https://riverbankcomputing.com/software/pyqt/) — desktop GUI framework.
- [FFmpeg](https://ffmpeg.org) — transcoding and remuxing.
- Chrome [Manifest V3](https://developer.chrome.com/docs/extensions/mv3/intro/) and Firefox [WebExtensions](https://developer.mozilla.org/docs/Mozilla/Add-ons/WebExtensions) APIs — extension platforms.
- Python packages: `requests`, `websockets`, `curl-cffi`, `mutagen`, `pycryptodomex` (see `requirements.txt`).

---

## 📄 License

This software is released under the [MIT License](LICENSE).
