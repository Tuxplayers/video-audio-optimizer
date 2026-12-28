#!/usr/bin/env python3
# ============================================================
# PROJEKT:     TUXPLAYER Video Audio Optimizer Pro
# AUTOR:       Heiko Schäfer
# ARTIST:      TUXPLAYER
# VERSION:     4.2.2
# BESCHREIBUNG: Profi Video/Audio Optimierer mit CustomTkinter-GUI,
#               Wasserzeichen, Plattform-Presets, Schnitt-Codecs
#               (ProRes/DNxHR), DaVinci-Resolve-Check, Hash-Verifikation,
#               Rotation, Audio-Extraktion und Dolphin-Integration
# STATUS:      Active
# DEPENDENCIES: ffmpeg, ffprobe, python3-tk, python3-pil, customtkinter
# KONTAKT:     contact@tuxhs.de
# WEBSITE:     https://tuxhs.de
# GITHUB:      https://github.com/Tuxplayers/video-audio-optimizer
# GIT-USER:    Tuxplayers
# LIZENZ:      Proprietary – TUXPLAYER Commercial License
# CHANGELOG:
#   v4.2.2 - Komplette GUI auf CustomTkinter umgestellt: abgerundete
#            CTkButtons/CTkEntrys, CTkTabview statt ttk.Notebook,
#            CTkOptionMenu, CTkSlider, CTkTextbox, CTkProgressBar;
#            TUXPLAYER-Dark-Theme beibehalten
#            Neues Preset "Linux Allround: MP4 (H.264 / High-Compatibility)"
#            Auto-Erkennung: h264/hevc unter Linux -> gelbe Warnung und
#            automatische Umstellung auf DNxHR HQ
#   v3.1.0 - Schnitt-Codecs fuer DaVinci Resolve: ProRes 422
#            (Proxy/LT/Standard/HQ) und ProRes 4444 / 4444 XQ,
#            DNxHR LB/SQ/HQ/HQX/444 und DNxHD Legacy, alle in MOV
#            mit PCM-Audio 48 kHz; neue Lossless-Gruppe (FFV1,
#            UT Video, QuickTime RLE); Rewrap- und Audio-Fix-Presets;
#            Preset-Kategorien im UI; neuer Tab "Resolve-Check" mit
#            ffprobe-Analyse, Problem-Diagnose und Preset-Empfehlung;
#            VFR->CFR-Zwang; echter Fortschritt in Prozent;
#            Abbruch beendet nur den eigenen FFmpeg-Prozess;
#            FFmpeg-Aufruf ohne Shell (keine Quoting-Probleme)
#   v3.0.2 - Syntax-Fix & Code-Vervollständigung
#   v3.0.1 - Kreisendes LOGO Verändert und Grösergemacht
#   v3.0.0 - Kompletter Rewrite: Wasserzeichen-Vorschau, Hash-Auswahl,
#            Plattform-Presets (YT/TikTok/Insta/Web/Mobil),
#            dynamisches Logo, Audio-Extraktion, Rotation,
#            Qualitäts-Gewichtung, Dolphin Service Menu Support
#   v2.x   - Ältere Version mit Basis-Funktionen
# ============================================================

import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess
import threading
import os
import sys
import hashlib
import json
import math
import re
import shutil
from pathlib import Path
from datetime import datetime

# ── CustomTkinter (Pflicht fuer die GUI) ───────────────────
try:
    import customtkinter as ctk
except ImportError:
    _msg = ("CustomTkinter ist nicht installiert.\n\n"
            "Installation:\n"
            "  pip install --user --break-system-packages customtkinter\n"
            "oder:\n"
            "  sudo pacman -S python-customtkinter   (falls im Repo)\n")
    print("FEHLER: " + _msg, file=sys.stderr)
    try:
        _r = tk.Tk(); _r.withdraw()
        messagebox.showerror("CustomTkinter fehlt", _msg)
    except Exception:
        pass
    sys.exit(1)

# ── PIL optional (Wasserzeichen-Vorschau) ──────────────────
try:
    from PIL import Image, ImageTk, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

# ══════════════════════════════════════════════════════════
# KONSTANTEN
# ══════════════════════════════════════════════════════════
APP_NAME    = "Video Audio Optimizer Pro"

def _header_version(default="4.0.0"):
    """Liest die Versionsnummer aus dem Rhodium-Header dieser Datei.

    gitsave ruft tuxhead.py auf, und das zaehlt beim Commit nur die
    Kopfzeile hoch. Stand die Nummer zusaetzlich fest im Code, lief sie
    ab dem ersten Commit auseinander und das Fenster zeigte eine alte
    Version an. Deshalb ist der Header hier die einzige Quelle.
    """
    try:
        with open(os.path.abspath(__file__), "r", encoding="utf-8") as fh:
            for line in fh:
                if not line.startswith("#"):
                    break
                m = re.match(r"#\s*VERSION\s*:\s*(\d+\.\d+\.\d+)", line)
                if m:
                    return m.group(1)
    except Exception:
        pass
    return default

VERSION     = _header_version("4.0.0")
AUTHOR      = "Heiko Schäfer | TUXPLAYER"
WEBSITE     = "https://tuxhs.de"

IS_LINUX    = sys.platform.startswith("linux")

# Farb-Schema (TUXPLAYER Dark Theme)
BG          = "#0d0d0d"
BG2         = "#1a1a1a"
BG3         = "#242424"
BG4         = "#2e2e2e"
FG          = "#e0e0e0"
GREEN       = "#00ff00"
GREEN_DIM   = "#00cc00"
YELLOW      = "#ffcc00"
RED         = "#ff4444"
BLUE        = "#00aaff"
BORDER      = "#333333"
FONT_MONO   = ("Monospace", 11)
FONT_MAIN   = ("Sans", 11)
FONT_BOLD   = ("Sans", 11, "bold")
FONT_TITLE  = ("Sans", 18, "bold")
FONT_SMALL  = ("Sans", 9)

# Abrundungen
RAD_BTN     = 8
RAD_ENTRY   = 6
RAD_BOX     = 10

# Tab-Namen (CTkTabview adressiert Tabs ueber ihren Namen)
TAB_MAIN    = "⚙ Eingabe & Ausgabe"
TAB_RESOLVE = "🎞 Resolve-Check"
TAB_WM      = "💧 Wasserzeichen"
TAB_TRIM    = "✂️ Trimmen / Schnitt"
TAB_HASH    = "🔐 Hash"
TAB_LOG     = "📋 Protokoll"

# Preset-Kategorien (Reihenfolge = Reihenfolge im Auswahlfeld)
GRP_RESOLVE  = "🎬 Schnittprogramm (DaVinci Resolve)"
GRP_PLATFORM = "📡 Plattform / Social Media"
GRP_LOSSLESS = "🗄 Lossless / Archiv"

# Preset, auf das bei Resolve-Problemen automatisch umgestellt wird
PRESET_DNXHR_HQ = "DNxHR HQ (MOV) ★ Resolve"
PRESET_ALLROUND = "Linux Allround: MP4 (H.264 / High-Compatibility)"

# Container-Erweiterung je Preset steht in "format"
#
# Zusatz-Schluessel pro Preset:
#   group      – Kategorie im UI
#   vopts      – zusätzliche FFmpeg-Optionen fuer den Video-Encoder
#   aopts      – zusätzliche FFmpeg-Optionen fuer den Audio-Encoder
#   fopts      – zusätzliche Container-/Muxer-Optionen
#   use_preset – ob "-preset" (x264/x265) gesetzt werden darf
#   editing    – True = Schnitt-Codec, Resolve-tauglich
PRESETS = {

    # ── DaVinci Resolve: Apple ProRes (MOV) ─────────────────
    "ProRes 422 Proxy (MOV)": {
        "group": GRP_RESOLVE, "editing": True,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "0", "abitrate": "0", "format": "mov",
        "vcodec": "prores_ks", "acodec": "pcm_s16le", "preset": "",
        "use_preset": False,
        "vopts": ["-profile:v", "0", "-pix_fmt", "yuv422p10le",
                  "-vendor", "apl0"],
        "aopts": ["-ar", "48000"],
        "desc": "Resolve-Proxy – kleinste ProRes-Stufe, sehr schneller Schnitt"
    },
    "ProRes 422 LT (MOV)": {
        "group": GRP_RESOLVE, "editing": True,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "0", "abitrate": "0", "format": "mov",
        "vcodec": "prores_ks", "acodec": "pcm_s16le", "preset": "",
        "use_preset": False,
        "vopts": ["-profile:v", "1", "-pix_fmt", "yuv422p10le",
                  "-vendor", "apl0"],
        "aopts": ["-ar", "48000"],
        "desc": "ProRes 422 LT – sparsam, gut fuer lange Projekte"
    },
    "ProRes 422 Standard (MOV)": {
        "group": GRP_RESOLVE, "editing": True,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "0", "abitrate": "0", "format": "mov",
        "vcodec": "prores_ks", "acodec": "pcm_s16le", "preset": "",
        "use_preset": False,
        "vopts": ["-profile:v", "2", "-pix_fmt", "yuv422p10le",
                  "-vendor", "apl0"],
        "aopts": ["-ar", "48000"],
        "desc": "ProRes 422 – Standard-Schnittformat, 10 Bit 4:2:2"
    },
    "ProRes 422 HQ (MOV) ★ Resolve": {
        "group": GRP_RESOLVE, "editing": True,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "0", "abitrate": "0", "format": "mov",
        "vcodec": "prores_ks", "acodec": "pcm_s24le", "preset": "",
        "use_preset": False,
        "vopts": ["-profile:v", "3", "-pix_fmt", "yuv422p10le",
                  "-vendor", "apl0"],
        "aopts": ["-ar", "48000"],
        "desc": "EMPFEHLUNG fuer Resolve – ProRes 422 HQ, 10 Bit, PCM 24 Bit"
    },
    "ProRes 4444 (MOV, Alpha)": {
        "group": GRP_RESOLVE, "editing": True,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "0", "abitrate": "0", "format": "mov",
        "vcodec": "prores_ks", "acodec": "pcm_s24le", "preset": "",
        "use_preset": False,
        "vopts": ["-profile:v", "4", "-pix_fmt", "yuva444p10le",
                  "-vendor", "apl0", "-alpha_bits", "16"],
        "aopts": ["-ar", "48000"],
        "desc": "ProRes 4444 – 4:4:4 mit Alpha-Kanal (Grafik, Keying)"
    },
    "ProRes 4444 XQ (MOV, max)": {
        "group": GRP_RESOLVE, "editing": True,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "0", "abitrate": "0", "format": "mov",
        "vcodec": "prores_ks", "acodec": "pcm_s24le", "preset": "",
        "use_preset": False,
        "vopts": ["-profile:v", "5", "-pix_fmt", "yuva444p10le",
                  "-vendor", "apl0", "-alpha_bits", "16"],
        "aopts": ["-ar", "48000"],
        "desc": "ProRes 4444 XQ – maximale Qualitaet, sehr grosse Dateien"
    },

    # ── DaVinci Resolve: Avid DNxHR / DNxHD (MOV) ───────────
    "DNxHR LB (MOV, Proxy)": {
        "group": GRP_RESOLVE, "editing": True,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "0", "abitrate": "0", "format": "mov",
        "vcodec": "dnxhd", "acodec": "pcm_s16le", "preset": "",
        "use_preset": False,
        "vopts": ["-profile:v", "dnxhr_lb", "-pix_fmt", "yuv422p"],
        "aopts": ["-ar", "48000"],
        "desc": "DNxHR Low Bandwidth – Proxy-Schnitt, kleine Dateien"
    },
    "DNxHR SQ (MOV, Standard)": {
        "group": GRP_RESOLVE, "editing": True,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "0", "abitrate": "0", "format": "mov",
        "vcodec": "dnxhd", "acodec": "pcm_s16le", "preset": "",
        "use_preset": False,
        "vopts": ["-profile:v", "dnxhr_sq", "-pix_fmt", "yuv422p"],
        "aopts": ["-ar", "48000"],
        "desc": "DNxHR Standard Quality – guter Kompromiss"
    },
    PRESET_DNXHR_HQ: {
        "group": GRP_RESOLVE, "editing": True,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "0", "abitrate": "0", "format": "mov",
        "vcodec": "dnxhd", "acodec": "pcm_s24le", "preset": "",
        "use_preset": False,
        "vopts": ["-profile:v", "dnxhr_hq", "-pix_fmt", "yuv422p"],
        "aopts": ["-ar", "48000"],
        "desc": "EMPFEHLUNG fuer Resolve – DNxHR HQ 8 Bit 4:2:2, PCM 24 Bit"
    },
    "DNxHR HQX (MOV, 10 Bit)": {
        "group": GRP_RESOLVE, "editing": True,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "0", "abitrate": "0", "format": "mov",
        "vcodec": "dnxhd", "acodec": "pcm_s24le", "preset": "",
        "use_preset": False,
        "vopts": ["-profile:v", "dnxhr_hqx", "-pix_fmt", "yuv422p10le"],
        "aopts": ["-ar", "48000"],
        "desc": "DNxHR HQX – 10 Bit 4:2:2, fuer HDR/Color-Grading"
    },
    "DNxHR 444 (MOV, 10 Bit)": {
        "group": GRP_RESOLVE, "editing": True,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "0", "abitrate": "0", "format": "mov",
        "vcodec": "dnxhd", "acodec": "pcm_s24le", "preset": "",
        "use_preset": False,
        "vopts": ["-profile:v", "dnxhr_444", "-pix_fmt", "yuv444p10le"],
        "aopts": ["-ar", "48000"],
        "desc": "DNxHR 444 – 10 Bit 4:4:4, maximale Farbtiefe"
    },
    "DNxHD 1080p25 185 Mbit (Legacy)": {
        "group": GRP_RESOLVE, "editing": True,
        "resolution": "1920x1080", "aspect": "16:9", "fps": "25",
        "vbitrate": "185M", "abitrate": "0", "format": "mov",
        "vcodec": "dnxhd", "acodec": "pcm_s24le", "preset": "",
        "use_preset": False,
        "vopts": ["-pix_fmt", "yuv422p"],
        "aopts": ["-ar", "48000"],
        "desc": "Altes DNxHD – nur 1920x1080 @ 25 fps, feste Bitrate"
    },
    "DNxHD 1080p25 120 Mbit (Legacy)": {
        "group": GRP_RESOLVE, "editing": True,
        "resolution": "1920x1080", "aspect": "16:9", "fps": "25",
        "vbitrate": "120M", "abitrate": "0", "format": "mov",
        "vcodec": "dnxhd", "acodec": "pcm_s16le", "preset": "",
        "use_preset": False,
        "vopts": ["-pix_fmt", "yuv422p"],
        "aopts": ["-ar", "48000"],
        "desc": "Altes DNxHD – 1920x1080 @ 25 fps, 120 Mbit"
    },

    # ── Resolve-Helfer ──────────────────────────────────────
    "MOV H.264 + PCM (Resolve Studio)": {
        "group": GRP_RESOLVE, "editing": True,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "20000k", "abitrate": "0", "format": "mov",
        "vcodec": "libx264", "acodec": "pcm_s16le", "preset": "slow",
        "use_preset": True,
        "vopts": ["-pix_fmt", "yuv420p"],
        "aopts": ["-ar", "48000"],
        "desc": "Kleine Datei, Audio als PCM – nur mit H.264-Decoder (Studio)"
    },
    "Audio-Fix: Video kopieren + PCM-Audio": {
        "group": GRP_RESOLVE, "editing": True,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "0", "abitrate": "0", "format": "mov",
        "vcodec": "copy", "acodec": "pcm_s16le", "preset": "",
        "use_preset": False,
        "vopts": [], "aopts": ["-ar", "48000"],
        "desc": "Blitzschnell: Bild unveraendert, nur AAC/MP3-Ton zu PCM"
    },
    "Rewrap nach MOV (Stream-Copy)": {
        "group": GRP_RESOLVE, "editing": True,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "0", "abitrate": "0", "format": "mov",
        "vcodec": "copy", "acodec": "copy", "preset": "",
        "use_preset": False,
        "vopts": [], "aopts": [],
        "desc": "Nur Container tauschen (MKV/MP4 -> MOV), kein Neukodieren"
    },

    # ── Plattform / Social Media ────────────────────────────
    PRESET_ALLROUND: {
        "group": GRP_PLATFORM,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "0", "abitrate": "192k", "format": "mp4",
        "vcodec": "libx264", "acodec": "aac", "preset": "medium",
        "use_preset": True,
        "vopts": ["-crf", "20", "-pix_fmt", "yuv420p",
                  "-profile:v", "high", "-level", "4.1"],
        "aopts": ["-ar", "48000"], "fopts": ["-movflags", "+faststart"],
        "desc": "Universal-Preset: laeuft in jedem Linux-Player und -Tool "
                "(VLC, mpv, Kdenlive, Browser, TV, Handy) – nur die "
                "Resolve-Gratisversion kann H.264 nicht lesen"
    },
    "YouTube 16:9 HD (1080p)": {
        "group": GRP_PLATFORM,
        "resolution": "1920x1080", "aspect": "16:9", "fps": "30",
        "vbitrate": "8000k", "abitrate": "192k", "format": "mp4",
        "vcodec": "libx264", "acodec": "aac", "preset": "slow",
        "use_preset": True,
        "vopts": ["-pix_fmt", "yuv420p"], "aopts": [],
        "fopts": ["-movflags", "+faststart"],
        "desc": "Standard YouTube Upload – H.264, AAC, 1080p"
    },
    "YouTube 4K (2160p)": {
        "group": GRP_PLATFORM,
        "resolution": "3840x2160", "aspect": "16:9", "fps": "60",
        "vbitrate": "40000k", "abitrate": "320k", "format": "mp4",
        "vcodec": "libx264", "acodec": "aac", "preset": "slow",
        "use_preset": True,
        "vopts": ["-pix_fmt", "yuv420p"], "aopts": [],
        "fopts": ["-movflags", "+faststart"],
        "desc": "YouTube 4K – maximale Qualität"
    },
    "TikTok 9:16 Mobil (1080p)": {
        "group": GRP_PLATFORM,
        "resolution": "1080x1920", "aspect": "9:16", "fps": "30",
        "vbitrate": "6000k", "abitrate": "128k", "format": "mp4",
        "vcodec": "libx264", "acodec": "aac", "preset": "medium",
        "use_preset": True,
        "vopts": ["-pix_fmt", "yuv420p"], "aopts": [],
        "fopts": ["-movflags", "+faststart"],
        "desc": "TikTok/Reels/Shorts – Hochformat 9:16"
    },
    "Instagram Reels 9:16": {
        "group": GRP_PLATFORM,
        "resolution": "1080x1920", "aspect": "9:16", "fps": "30",
        "vbitrate": "5500k", "abitrate": "128k", "format": "mp4",
        "vcodec": "libx264", "acodec": "aac", "preset": "medium",
        "use_preset": True,
        "vopts": ["-pix_fmt", "yuv420p"], "aopts": [],
        "fopts": ["-movflags", "+faststart"],
        "desc": "Instagram Reels – Hochformat optimiert"
    },
    "Instagram Post 1:1": {
        "group": GRP_PLATFORM,
        "resolution": "1080x1080", "aspect": "1:1", "fps": "30",
        "vbitrate": "4000k", "abitrate": "128k", "format": "mp4",
        "vcodec": "libx264", "acodec": "aac", "preset": "medium",
        "use_preset": True,
        "vopts": ["-pix_fmt", "yuv420p"], "aopts": [],
        "fopts": ["-movflags", "+faststart"],
        "desc": "Instagram Quadrat-Format"
    },
    "Web Optimiert (720p)": {
        "group": GRP_PLATFORM,
        "resolution": "1280x720", "aspect": "16:9", "fps": "25",
        "vbitrate": "3000k", "abitrate": "128k", "format": "webm",
        "vcodec": "libvpx-vp9", "acodec": "libopus", "preset": "medium",
        "use_preset": False,
        "vopts": ["-pix_fmt", "yuv420p", "-row-mt", "1"], "aopts": [],
        "desc": "Webseite – kleines WebM, schnell ladend"
    },
    "Mobil (H.265 Kompakt)": {
        "group": GRP_PLATFORM,
        "resolution": "1280x720", "aspect": "16:9", "fps": "30",
        "vbitrate": "2000k", "abitrate": "96k", "format": "mp4",
        "vcodec": "libx265", "acodec": "aac", "preset": "medium",
        "use_preset": True,
        "vopts": ["-pix_fmt", "yuv420p", "-tag:v", "hvc1"], "aopts": [],
        "fopts": ["-movflags", "+faststart"],
        "desc": "Smartphone-optimiert – H.265 Effizienz"
    },

    # ── Lossless / Archiv ───────────────────────────────────
    "FFV1 Lossless (MKV)": {
        "group": GRP_LOSSLESS,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "0", "abitrate": "0", "format": "mkv",
        "vcodec": "ffv1", "acodec": "pcm_s24le", "preset": "",
        "use_preset": False,
        "vopts": ["-level", "3", "-g", "1", "-slices", "16", "-slicecrc", "1"],
        "aopts": [],
        "desc": "Verlustfrei, archivtauglich (FFV1 ist ein Archiv-Standard)"
    },
    "UT Video Lossless (MOV)": {
        "group": GRP_LOSSLESS,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "0", "abitrate": "0", "format": "mov",
        "vcodec": "utvideo", "acodec": "pcm_s16le", "preset": "",
        "use_preset": False,
        "vopts": ["-pix_fmt", "yuv422p"], "aopts": ["-ar", "48000"],
        "desc": "Verlustfrei und schnell – wird von Resolve gelesen"
    },
    "QuickTime RLE / Animation (MOV)": {
        "group": GRP_LOSSLESS,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "0", "abitrate": "0", "format": "mov",
        "vcodec": "qtrle", "acodec": "pcm_s16le", "preset": "",
        "use_preset": False,
        "vopts": ["-pix_fmt", "rgb24"], "aopts": ["-ar", "48000"],
        "desc": "Animation-Codec – fuer Grafiken/Screencasts, verlustfrei"
    },
    "Archiv (MKV Stream-Copy)": {
        "group": GRP_LOSSLESS,
        "resolution": "original", "aspect": "original", "fps": "original",
        "vbitrate": "0", "abitrate": "0", "format": "mkv",
        "vcodec": "copy", "acodec": "copy", "preset": "",
        "use_preset": False,
        "vopts": [], "aopts": [],
        "desc": "Stream-Copy ohne Neukodierung – Archiv"
    },
    "Benutzerdefiniert": {
        "group": GRP_PLATFORM,
        "resolution": "", "aspect": "", "fps": "",
        "vbitrate": "", "abitrate": "", "format": "mp4",
        "vcodec": "libx264", "acodec": "aac", "preset": "medium",
        "use_preset": True,
        "vopts": ["-pix_fmt", "yuv420p"], "aopts": [],
        "desc": "Eigene Einstellungen"
    },
}

# Kategorie -> Preset-Namen (Reihenfolge wie oben definiert)
PRESET_GROUPS = {}
for _name, _p in PRESETS.items():
    PRESET_GROUPS.setdefault(_p.get("group", GRP_PLATFORM), []).append(_name)

AUDIO_PRESETS = {
    "MP3 320k (Standard)":   {"format": "mp3",  "codec": "libmp3lame", "bitrate": "320k"},
    "MP3 192k (Web)":        {"format": "mp3",  "codec": "libmp3lame", "bitrate": "192k"},
    "FLAC (Lossless)":       {"format": "flac", "codec": "flac",        "bitrate": "0"},
    "OGG Vorbis 256k":       {"format": "ogg",  "codec": "libvorbis",   "bitrate": "256k"},
    "WAV PCM 24-bit":        {"format": "wav",  "codec": "pcm_s24le",   "bitrate": "0"},
    "WAV PCM 16-bit (Resolve)": {"format": "wav", "codec": "pcm_s16le", "bitrate": "0"},
    "AAC 256k (iTunes/YT)":  {"format": "m4a",  "codec": "aac",         "bitrate": "256k"},
    "OPUS 192k (Web/Discord)":{"format": "opus", "codec": "libopus",     "bitrate": "192k"},
}

ROTATION_OPTIONS = {
    "Keine":               "",
    "90° im UZS":          "transpose=1",
    "90° gegen UZS":       "transpose=2",
    "180°":                "vflip,hflip",
    "Horizontal spiegeln": "hflip",
    "Vertikal spiegeln":   "vflip",
}

WM_POSITIONS = {
    "Unten rechts":  "main_w-overlay_w-20:main_h-overlay_h-20",
    "Unten links":   "20:main_h-overlay_h-20",
    "Oben rechts":   "main_w-overlay_w-20:20",
    "Oben links":    "20:20",
    "Mitte":         "(main_w-overlay_w)/2:(main_h-overlay_h)/2",
}

HASH_ALGOS = ["SHA-256", "SHA-512", "MD5", "SHA-1", "BLAKE2b"]

VIDEO_FILETYPES = [
    ("Video / Audio", "*.mp4 *.MP4 *.mkv *.MKV *.mov *.MOV *.avi *.AVI "
                      "*.webm *.WEBM *.m4v *.mts *.MTS *.m2ts *.M2TS *.ts "
                      "*.mxf *.MXF *.flv *.wmv *.3gp *.vob *.mpg *.mpeg "
                      "*.ogv *.mp3 *.wav *.flac *.m4a *.aac *.ogg *.opus"),
    ("Alle Dateien", "*"),
]

# Codecs, die DaVinci Resolve (Linux, auch die freie Version) direkt liest
RESOLVE_OK_VIDEO = {
    "prores", "dnxhd", "mjpeg", "ffv1", "utvideo", "qtrle", "rawvideo",
    "v210", "cineform", "cfhd", "dpx", "png", "tiff", "exr",
}
# Codecs, bei denen Resolve (besonders die freie Linux-Version) streikt
RESOLVE_BAD_VIDEO = {
    "h264": "H.264 – die freie Resolve-Version unter Linux hat keinen H.264-Decoder",
    "hevc": "H.265/HEVC – von der freien Resolve-Version nicht unterstuetzt",
    "vp8":  "VP8 – von Resolve nicht unterstuetzt",
    "vp9":  "VP9 – von Resolve nicht unterstuetzt",
    "av1":  "AV1 – von Resolve nicht unterstuetzt",
    "mpeg4": "MPEG-4 Part 2 (DivX/Xvid) – von Resolve nicht unterstuetzt",
    "msmpeg4v3": "MS-MPEG4v3 – von Resolve nicht unterstuetzt",
    "wmv1": "WMV – von Resolve nicht unterstuetzt",
    "wmv2": "WMV – von Resolve nicht unterstuetzt",
    "wmv3": "WMV9 – von Resolve nicht unterstuetzt",
    "vc1":  "VC-1 – von Resolve nicht unterstuetzt",
    "theora": "Theora – von Resolve nicht unterstuetzt",
    "flv1": "Flash Video – von Resolve nicht unterstuetzt",
}
RESOLVE_OK_AUDIO  = {"pcm_s16le", "pcm_s24le", "pcm_s32le", "pcm_f32le",
                     "pcm_s16be", "pcm_s24be"}
RESOLVE_BAD_AUDIO = {
    "aac":    "AAC – die freie Resolve-Version unter Linux kann AAC nicht dekodieren",
    "mp3":    "MP3 – von Resolve nicht unterstuetzt",
    "opus":   "Opus – von Resolve nicht unterstuetzt",
    "vorbis": "Vorbis – von Resolve nicht unterstuetzt",
    "ac3":    "AC-3 – von Resolve nur eingeschraenkt unterstuetzt",
    "eac3":   "E-AC-3 – von Resolve nur eingeschraenkt unterstuetzt",
    "wmav2":  "WMA – von Resolve nicht unterstuetzt",
    "flac":   "FLAC – in Videodateien von Resolve nicht zuverlaessig lesbar",
    "alac":   "ALAC – von Resolve nur eingeschraenkt unterstuetzt",
}
RESOLVE_OK_CONTAINER = {"mov", "mxf", "mp4", "m4v", "dnxhd", "quicktime"}

# Codecs, die unter Linux die Resolve-Gratisversion blockieren
RESOLVE_BLOCKING_CODECS = ("h264", "hevc")
RESOLVE_BLOCK_WARNING = ("Warnung: Dieser Codec blockiert in DaVinci Resolve "
                         "(Gratis). DNxHR HQ empfohlen!")

# ══════════════════════════════════════════════════════════
# HILFSFUNKTIONEN
# ══════════════════════════════════════════════════════════

def run_cmd(cmd):
    """Führt Shell-Befehl aus, gibt (returncode, stdout, stderr) zurück."""
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return r.returncode, r.stdout, r.stderr
    except Exception as e:
        return -1, "", str(e)

def run_args(args):
    """Führt Befehl als Argument-Liste aus (kein Shell-Quoting nötig)."""
    try:
        r = subprocess.run(args, capture_output=True, text=True)
        return r.returncode, r.stdout, r.stderr
    except Exception as e:
        return -1, "", str(e)

def ffmpeg_available():
    return shutil.which("ffmpeg") is not None

def ffmpeg_has_encoder(name):
    """Prüft, ob der FFmpeg-Build einen Encoder mitbringt."""
    rc, out, _ = run_args(["ffmpeg", "-hide_banner", "-loglevel", "error",
                           "-h", f"encoder={name}"])
    return rc == 0 and "is not recognized" not in out

def get_file_info(path):
    """Holt Video-Metadaten via ffprobe."""
    rc, out, _ = run_args(["ffprobe", "-v", "quiet", "-print_format", "json",
                           "-show_format", "-show_streams", path])
    if rc == 0:
        try:
            return json.loads(out)
        except Exception:
            pass
    return {}

def probe_video_codec(path):
    """Liest nur den Video-Codec der ersten Videospur (schnell, via ffprobe)."""
    rc, out, _ = run_args(["ffprobe", "-v", "error",
                           "-select_streams", "v:0",
                           "-show_entries", "stream=codec_name",
                           "-of", "default=noprint_wrappers=1:nokey=1", path])
    return out.strip().splitlines()[0].lower() if (rc == 0 and out.strip()) else ""

def quote_cmd(args):
    """Nur fuer die Protokoll-Anzeige: Argumente lesbar zusammensetzen."""
    out = []
    for a in args:
        out.append(f'"{a}"' if (" " in a or not a) else a)
    return " ".join(out)

def parse_fps(val):
    """'30000/1001' oder '25' -> float."""
    try:
        if "/" in str(val):
            n, d = str(val).split("/")
            d = float(d)
            return float(n) / d if d else 0.0
        return float(val)
    except Exception:
        return 0.0

def compute_hash(filepath, algo):
    """Berechnet Hash einer Datei (streaming)."""
    algo_map = {
        "SHA-256": hashlib.sha256,
        "SHA-512": hashlib.sha512,
        "MD5":     hashlib.md5,
        "SHA-1":   hashlib.sha1,
        "BLAKE2b": lambda: hashlib.blake2b(),
    }
    h = algo_map.get(algo, hashlib.sha256)()
    try:
        with open(filepath, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        return h.hexdigest()
    except Exception as e:
        return f"FEHLER: {e}"

def format_size(bytes_val):
    for unit in ["B","KB","MB","GB"]:
        if bytes_val < 1024:
            return f"{bytes_val:.1f} {unit}"
        bytes_val /= 1024
    return f"{bytes_val:.1f} TB"

# ══════════════════════════════════════════════════════════
# RESOLVE-ANALYSE
# ══════════════════════════════════════════════════════════

def analyze_for_resolve(info):
    """Prüft eine Datei auf DaVinci-Resolve-Tauglichkeit.

    Rückgabe: (findings, recommended_preset, hard_blocker)
      findings – Liste aus (severity, text) mit severity ok|warn|error
      recommended_preset – Preset-Name oder None
      hard_blocker – True, wenn Resolve die Datei sicher nicht importiert
    """
    findings = []
    if not info:
        return ([("error", "ffprobe konnte die Datei nicht lesen – "
                           "beschaedigt oder kein Medienformat?")],
                None, True)

    fmt     = info.get("format", {})
    streams = info.get("streams", [])
    vs = next((s for s in streams if s.get("codec_type") == "video"), None)
    as_ = next((s for s in streams if s.get("codec_type") == "audio"), None)

    container = (fmt.get("format_name", "") or "").lower()
    cont_ok   = any(c in RESOLVE_OK_CONTAINER for c in container.split(","))

    video_bad = False
    audio_bad = False
    needs_10bit = False
    needs_alpha = False

    # ── Container ───────────────────────────────────────────
    if cont_ok:
        findings.append(("ok", f"Container: {container} – von Resolve gelesen"))
    else:
        findings.append(("warn",
            f"Container: {container} – Resolve mag MOV/MXF; "
            "MKV/WebM/AVI werden oft gar nicht erst angezeigt"))

    # ── Video ───────────────────────────────────────────────
    if vs is None:
        findings.append(("warn", "Keine Video-Spur gefunden"))
    else:
        vcodec = (vs.get("codec_name") or "?").lower()
        pix    = vs.get("pix_fmt") or "?"
        w      = int(vs.get("width") or 0)
        h      = int(vs.get("height") or 0)

        if vcodec in RESOLVE_BAD_VIDEO:
            video_bad = True
            findings.append(("error", f"Video-Codec: {RESOLVE_BAD_VIDEO[vcodec]}"))
        elif vcodec in RESOLVE_OK_VIDEO:
            findings.append(("ok", f"Video-Codec: {vcodec} – Resolve-tauglich"))
        else:
            video_bad = True
            findings.append(("warn",
                f"Video-Codec: {vcodec} – unbekannt fuer Resolve, "
                "sicherheitshalber umwandeln"))

        findings.append(("ok" if (w % 2 == 0 and h % 2 == 0) else "warn",
                         f"Auflösung: {w}x{h}" +
                         ("" if (w % 2 == 0 and h % 2 == 0)
                          else " – ungerade Kantenlänge, Resolve kann meckern")))

        if w and h and (w < 256 or h < 120):
            findings.append(("warn",
                "Sehr kleine Auflösung – DNxHR braucht mind. 256x120, "
                "dann besser ProRes nehmen"))

        if "10" in pix or "12" in pix or "p16" in pix:
            needs_10bit = True
        if pix.startswith("yuva") or pix.startswith("rgba") or "argb" in pix:
            needs_alpha = True
        findings.append(("ok", f"Pixelformat: {pix}" +
                         (" (10 Bit oder mehr)" if needs_10bit else "") +
                         (" (mit Alpha-Kanal)" if needs_alpha else "")))

        # Variable Framerate
        r_fps   = parse_fps(vs.get("r_frame_rate", 0))
        avg_fps = parse_fps(vs.get("avg_frame_rate", 0))
        if r_fps and avg_fps and abs(r_fps - avg_fps) > 0.3:
            findings.append(("warn",
                f"Variable Framerate erkannt (r={r_fps:.3f}, avg={avg_fps:.3f}) – "
                "typisch bei Handy- und Screencast-Aufnahmen; in Resolve "
                "laeuft der Ton dann aus dem Bild. Option "
                "'Konstante Framerate erzwingen' anhaken!"))
        elif avg_fps:
            findings.append(("ok", f"Framerate: {avg_fps:.3f} fps (konstant)"))

        # Rotations-Metadaten
        rot = None
        for sd in vs.get("side_data_list", []) or []:
            if "rotation" in sd:
                rot = sd.get("rotation")
        if rot:
            findings.append(("warn",
                f"Rotations-Metadaten: {rot}° – Resolve ignoriert das Flag. "
                "Drehung hier fest einbacken (Bereich Rotation)."))

    # ── Audio ───────────────────────────────────────────────
    if as_ is None:
        findings.append(("warn", "Keine Audio-Spur gefunden"))
    else:
        acodec = (as_.get("codec_name") or "?").lower()
        rate   = as_.get("sample_rate") or "?"
        ch     = as_.get("channels") or "?"
        if acodec in RESOLVE_BAD_AUDIO:
            audio_bad = True
            findings.append(("error", f"Audio-Codec: {RESOLVE_BAD_AUDIO[acodec]}"))
        elif acodec in RESOLVE_OK_AUDIO:
            findings.append(("ok", f"Audio-Codec: {acodec} (PCM) – Resolve-tauglich"))
        else:
            audio_bad = True
            findings.append(("warn",
                f"Audio-Codec: {acodec} – unsicher, besser nach PCM wandeln"))
        findings.append(("ok" if str(rate) == "48000" else "warn",
            f"Samplerate: {rate} Hz, {ch} Kanal/Kanäle" +
            ("" if str(rate) == "48000" else " – Resolve arbeitet am liebsten mit 48000 Hz")))

    # ── Empfehlung ──────────────────────────────────────────
    recommended = None
    if video_bad:
        if needs_alpha:
            recommended = "ProRes 4444 (MOV, Alpha)"
        elif needs_10bit:
            recommended = "DNxHR HQX (MOV, 10 Bit)"
        else:
            recommended = PRESET_DNXHR_HQ
    elif audio_bad or not cont_ok:
        recommended = "Audio-Fix: Video kopieren + PCM-Audio"

    if not video_bad and not audio_bad and cont_ok:
        findings.append(("ok",
            "✅ Diese Datei sollte Resolve ohne Umwandlung importieren."))

    return findings, recommended, (video_bad or audio_bad)

# ══════════════════════════════════════════════════════════
# HAUPT-APPLIKATION
# ══════════════════════════════════════════════════════════

class VideoOptimizerPro:
    def __init__(self, root):
        self.root = root
        self.root.title(f"🎬 {APP_NAME} v{VERSION}")
        self.root.configure(fg_color=BG)
        self.root.geometry("1180x920")
        self.root.minsize(960, 720)

        # State
        self.input_file   = tk.StringVar()
        self.output_dir   = tk.StringVar(value=str(Path.home() / "Videos" / "TUXPLAYER_Export"))
        self.mode         = tk.StringVar(value="video")   # video | audio | extract
        self.preset_group = tk.StringVar(value=GRP_PLATFORM)
        self.preset_name  = tk.StringVar(value=PRESET_ALLROUND)
        self.audio_preset = tk.StringVar(value="MP3 320k (Standard)")
        self.rotation     = tk.StringVar(value="Keine")
        self.wm_file      = tk.StringVar()
        self.wm_position  = tk.StringVar(value="Unten rechts")
        self.wm_opacity   = tk.DoubleVar(value=0.75)
        self.wm_scale     = tk.DoubleVar(value=0.15)
        self.hash_algo    = tk.StringVar(value="SHA-256")
        self.do_hash      = tk.BooleanVar(value=True)
        self.do_wm        = tk.BooleanVar(value=False)
        self.force_cfr    = tk.BooleanVar(value=False)
        self.do_trim      = tk.BooleanVar(value=False)
        self.trim_copy    = tk.BooleanVar(value=False)
        self.trim_start   = tk.DoubleVar(value=0.0)
        self.trim_end     = tk.DoubleVar(value=0.0)
        self._trim_job    = None
        self._trim_img    = None
        self._mpv_proc    = None
        self._mpv_sock    = "/tmp/tux_opt_mpv.sock"
        self._mpv_playing = False
        self.trim_segments = []
        self.quality_mode = tk.StringVar(value="balanced")  # fast | balanced | best
        self.custom_res   = tk.StringVar(value="1920x1080")
        self.custom_fps   = tk.StringVar(value="30")
        self.custom_vbr   = tk.StringVar(value="8000k")
        self.custom_abr   = tk.StringVar(value="192k")
        self.logo_angle   = 0
        self._logo_anim   = None
        self._processing  = False
        self._proc        = None
        self._cancelled   = False
        self._duration    = 0.0
        self._src_fps     = 0.0
        self._last_info   = {}
        self._recommended = None
        self._prog_det    = True

        self._build_ui()
        self._animate_logo()

        if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
            self.input_file.set(sys.argv[1])
            self._on_input_change()

    # ── UI HELPER ───────────────────────────────────────────

    def _frame(self, parent, **kw):
        kw.setdefault("fg_color", "transparent")
        return ctk.CTkFrame(parent, **kw)

    def _section(self, parent, text):
        lbl = ctk.CTkLabel(parent, text=text, text_color=GREEN,
                           font=FONT_BOLD, anchor="w")
        lbl.pack(fill="x", padx=14, pady=(6, 1))
        return lbl

    def _label(self, parent, text, color=FG, font=FONT_MAIN, **kw):
        kw.setdefault("anchor", "w")
        # Ohne justify zentriert Tk die Folgezeilen umbrochener Texte.
        kw.setdefault("justify", "left")
        return ctk.CTkLabel(parent, text=text, text_color=color,
                            font=font, **kw)

    def _btn(self, parent, text, cmd, color=BG3, fg=FG, side="right",
             font=FONT_MAIN, width=None, height=28, hover=None, **pack_kw):
        if width is None:
            width = max(96, 11 * len(text))
        b = ctk.CTkButton(parent, text=text, command=cmd,
                          fg_color=color, text_color=fg,
                          hover_color=hover or (GREEN_DIM if color == GREEN else BG4),
                          border_width=0, corner_radius=RAD_BTN,
                          font=font, width=width, height=height,
                          cursor="hand2")
        pack_kw.setdefault("padx", 5)
        pack_kw.setdefault("pady", 4)
        b.pack(side=side, **pack_kw)
        return b

    def _entry(self, parent, var, **kw):
        kw.setdefault("font", FONT_MONO)
        kw.setdefault("height", 34)
        kw.setdefault("text_color", FG)
        return ctk.CTkEntry(parent, textvariable=var, fg_color=BG3,
                            border_color=BORDER, border_width=1,
                            corner_radius=RAD_ENTRY, **kw)

    def _menu(self, parent, var, values, command=None, width=400):
        return ctk.CTkOptionMenu(parent, variable=var, values=values,
                                 command=command, width=width, height=28,
                                 corner_radius=RAD_ENTRY,
                                 fg_color=BG3, button_color=GREEN_DIM,
                                 button_hover_color=GREEN,
                                 text_color=FG, font=FONT_MAIN,
                                 dropdown_fg_color=BG2,
                                 dropdown_hover_color=BG4,
                                 dropdown_text_color=FG,
                                 dropdown_font=FONT_MAIN, anchor="w")

    def _radio(self, parent, text, var, value, color=FG,
               font=FONT_MAIN, command=None):
        return ctk.CTkRadioButton(parent, text=text, variable=var, value=value,
                                  command=command, font=font, text_color=color,
                                  fg_color=GREEN, hover_color=GREEN_DIM,
                                  border_color=BORDER, radiobutton_width=18,
                                  radiobutton_height=16)

    def _check(self, parent, text, var, color=GREEN,
               font=FONT_BOLD, command=None):
        return ctk.CTkCheckBox(parent, text=text, variable=var, command=command,
                               font=font, text_color=color,
                               fg_color=GREEN, hover_color=GREEN_DIM,
                               checkmark_color=BG, border_color=BORDER,
                               corner_radius=4, checkbox_width=20,
                               checkbox_height=18)

    def _textbox(self, parent, height=200, **kw):
        tb = ctk.CTkTextbox(parent, height=height, fg_color=BG3,
                            text_color=FG, font=FONT_MONO,
                            corner_radius=RAD_BOX, border_width=1,
                            border_color=BORDER,
                            scrollbar_button_color=BG4,
                            scrollbar_button_hover_color=GREEN_DIM, **kw)
        return tb

    # ── UI BUILD ────────────────────────────────────────────

    def _build_ui(self):
        # ── Kopfzeile ───────────────────────────────────────
        title_bar = ctk.CTkFrame(self.root, fg_color=BG2, corner_radius=RAD_BOX)
        title_bar.pack(fill="x", padx=12, pady=(4, 2))

        self.logo_canvas = ctk.CTkCanvas(title_bar, width=104, height=104,
                                         bg=BG2, highlightthickness=0)
        self.logo_canvas.pack(side="left", padx=(24, 28), pady=2)
        self._draw_logo(0)

        title_col = self._frame(title_bar)
        title_col.pack(side="left", pady=2)
        self._label(title_col, APP_NAME, GREEN, FONT_TITLE).pack(anchor="w")
        self._label(title_col, f"v{VERSION}  •  {AUTHOR}  •  {WEBSITE}",
                    "#777777", FONT_SMALL).pack(anchor="w")

        header_actions = self._frame(title_bar)
        header_actions.pack(side="right", padx=18, pady=12)
        self._btn(header_actions, "▶  Verarbeitung starten", self._start_processing,
                  color=GREEN, fg=BG, side="left",
                  font=("Sans", 12, "bold"), width=215, height=38, padx=(0, 8))
        self._btn(header_actions, "⬛  Abbrechen", self._cancel,
                  color=RED, fg="#ffffff", side="left", hover="#cc3333",
                  width=130, height=38, padx=(0, 8))
        self._btn(header_actions, "🗂  Ausgabe öffnen", self._open_output_dir,
                  side="left", width=155, height=38)

        # ── Statuszeile (zuerst, damit sie unten bleibt) ────
        status_bar = ctk.CTkFrame(self.root, fg_color=BG2, height=34,
                                  corner_radius=RAD_BOX)
        status_bar.pack(fill="x", side="bottom", padx=12, pady=(4, 10))

        self.progress = ctk.CTkProgressBar(status_bar, width=240, height=14,
                                           corner_radius=RAD_BTN,
                                           mode="determinate",
                                           fg_color=BG3, progress_color=GREEN)
        self.progress.pack(side="right", padx=14, pady=10)
        self.progress.set(0)

        self.status_var = tk.StringVar(
            value="Bereit. Datei auswählen und Einstellungen konfigurieren.")
        ctk.CTkLabel(status_bar, textvariable=self.status_var, text_color=GREEN,
                     font=FONT_MONO, anchor="w").pack(side="left", padx=14)

        # ── Tabview ─────────────────────────────────────────
        self.tabs = ctk.CTkTabview(self.root, corner_radius=RAD_BOX,
                                   fg_color=BG2, border_width=0,
                                   segmented_button_fg_color=BG,
                                   segmented_button_selected_color=GREEN_DIM,
                                   segmented_button_selected_hover_color=GREEN,
                                   segmented_button_unselected_color=BG3,
                                   segmented_button_unselected_hover_color=BG4,
                                   segmented_button_font=FONT_BOLD,
                                   text_color=FG, anchor="w")
        self.tabs.pack(fill="both", expand=True, padx=12, pady=4)

        for name in (TAB_MAIN, TAB_RESOLVE, TAB_WM, TAB_TRIM, TAB_HASH, TAB_LOG):
            self.tabs.add(name)

        self._build_tab_main(self.tabs.tab(TAB_MAIN))
        self._build_tab_resolve(self.tabs.tab(TAB_RESOLVE))
        self._build_tab_watermark(self.tabs.tab(TAB_WM))
        self._build_tab_trim(self.tabs.tab(TAB_TRIM))
        self._build_tab_hash(self.tabs.tab(TAB_HASH))
        self._build_tab_log(self.tabs.tab(TAB_LOG))
        self.tabs.set(TAB_MAIN)

    # ── TAB 1: Eingabe & Ausgabe ───────────────────────────

    def _build_tab_main(self, parent):
        scroll_frame = ctk.CTkFrame(parent, fg_color=BG,
                                    corner_radius=RAD_BOX)
        scroll_frame.pack(fill="both", expand=True, padx=4, pady=4)

        self._section(scroll_frame, "📂 Eingabe-Datei")
        row = self._frame(scroll_frame)
        row.pack(fill="x", padx=14, pady=2)
        self._entry(row, self.input_file).pack(side="left", fill="x",
                                               expand=True, padx=(0, 6))
        self._btn(row, "Durchsuchen…", self._browse_input, side="left")
        self._btn(row, "ℹ Info", self._show_file_info, side="left", width=90)

        self.info_label = self._label(scroll_frame, "", BLUE, FONT_SMALL,
                                      wraplength=1000)
        self.info_label.pack(fill="x", padx=14, pady=0)

        self.resolve_hint = self._label(scroll_frame, "", YELLOW, FONT_BOLD,
                                        wraplength=1000)
        self.resolve_hint.pack(fill="x", padx=14, pady=0)

        self._section(scroll_frame, "📁 Ausgabe-Ordner")
        row2 = self._frame(scroll_frame)
        row2.pack(fill="x", padx=14, pady=2)
        self._entry(row2, self.output_dir).pack(side="left", fill="x",
                                                expand=True, padx=(0, 6))
        self._btn(row2, "Wählen…", self._browse_output, side="left")

        self._section(scroll_frame, "🎚 Export-Modus")
        mode_frame = self._frame(scroll_frame)
        mode_frame.pack(fill="x", padx=14, pady=2)
        for text, val, color in [
            ("🎬 Video optimieren",   "video",   GREEN),
            ("🎵 Nur Audio",          "audio",   YELLOW),
            ("🔊 Audio extrahieren",  "extract", BLUE),
        ]:
            self._radio(mode_frame, text, self.mode, val, color, FONT_BOLD,
                        self._on_mode_change).pack(side="left", padx=18)

        self._section(scroll_frame, "📡 Kategorie / Format-Preset")
        self.preset_frame = self._frame(scroll_frame)
        self.preset_frame.pack(fill="x", padx=14, pady=2)
        self._build_preset_panel()

        self._section(scroll_frame, "⚖ Qualitäts-Gewichtung & Framerate")
        q_frame = self._frame(scroll_frame)
        q_frame.pack(fill="x", padx=14, pady=(2, 6))
        for label, val, col in [
            ("⚡ Schnell (Draft)",  "fast",     YELLOW),
            ("⚖ Ausgewogen",       "balanced", GREEN),
            ("💎 Beste Qualität",   "best",     BLUE),
        ]:
            self._radio(q_frame, label, self.quality_mode, val, col,
                        FONT_BOLD).pack(side="left", padx=(14, 16))
        self._check(q_frame, "🎯 Konstante Framerate erzwingen (VFR → CFR)",
                    self.force_cfr, GREEN, FONT_MAIN).pack(side="left", padx=(24, 0))



    def _build_preset_panel(self):
        for w in self.preset_frame.winfo_children():
            w.destroy()

        mode = self.mode.get()

        if mode == "video":
            col1 = self._frame(self.preset_frame)
            col1.pack(side="left", fill="x", expand=True)

            self._label(col1, "Kategorie:").pack(anchor="w")
            self.group_menu = self._menu(col1, self.preset_group,
                                         list(PRESET_GROUPS.keys()),
                                         command=lambda v: self._on_group_change())
            self.group_menu.pack(anchor="w", pady=3)

            self._label(col1, "Preset:").pack(anchor="w", pady=(8, 0))
            self.preset_menu = self._menu(col1, self.preset_name,
                                          self._group_presets(),
                                          command=lambda v: self._on_preset_change())
            self.preset_menu.pack(anchor="w", pady=3)

            self.preset_desc = self._label(col1, "", BLUE, FONT_SMALL,
                                           wraplength=430)
            self.preset_desc.pack(anchor="w", pady=(4, 0))
            self._on_preset_change()

            self.custom_frame = ctk.CTkFrame(self.preset_frame, fg_color=BG2,
                                             corner_radius=RAD_BOX)
            self.custom_frame.pack(side="left", padx=(16, 0), fill="both", expand=True)

            custom_left = self._frame(self.custom_frame)
            custom_left.pack(side="left", fill="y", padx=(4, 12), pady=4)
            self._label(custom_left, "Benutzerdefinierte Werte:",
                        YELLOW, FONT_BOLD).pack(anchor="w", padx=8, pady=(4, 4))
            for label, var in [
                ("Auflösung:", self.custom_res),
                ("FPS:",       self.custom_fps),
                ("V-Bitrate:", self.custom_vbr),
                ("A-Bitrate:", self.custom_abr),
            ]:
                r = self._frame(custom_left)
                r.pack(fill="x", padx=8, pady=2)
                self._label(r, label, FG, FONT_MAIN, width=88).pack(side="left")
                self._entry(r, var, width=130, height=28,
                            text_color=GREEN).pack(side="left")

            custom_right = self._frame(self.custom_frame)
            custom_right.pack(side="left", fill="both", expand=True, padx=(8, 10), pady=4)
            self._label(custom_right, "🔄 Rotation:",
                        YELLOW, FONT_BOLD).pack(anchor="w", padx=4, pady=(4, 4))
            for label in ROTATION_OPTIONS:
                self._radio(custom_right, label, self.rotation, label).pack(
                    anchor="w", padx=6, pady=2)
            self._label(self.custom_frame,
                        "(nur aktiv beim Preset „Benutzerdefiniert“)",
                        "#777777", FONT_SMALL).pack(anchor="w", padx=10,
                                                    pady=(2, 10))

        else:
            self._label(self.preset_frame, "Audio-Format:").pack(side="left",
                                                                 padx=(4, 8))
            self._menu(self.preset_frame, self.audio_preset,
                       list(AUDIO_PRESETS.keys()), width=320).pack(side="left")

    def _group_presets(self):
        return PRESET_GROUPS.get(self.preset_group.get(), list(PRESETS.keys()))

    # ── TAB: Resolve-Check ──────────────────────────────────

    def _build_tab_resolve(self, parent):
        wrap = self._frame(parent)
        wrap.pack(fill="both", expand=True)

        self._section(wrap, "🎞 DaVinci-Resolve-Check – warum meckert Resolve?")

        self._label(wrap,
                    "Resolve (besonders die freie Version unter Linux) importiert "
                    "H.264/H.265-Videos und AAC/MP3-Ton nicht. Die Datei wird dann "
                    "gar nicht erst angezeigt oder landet stumm bzw. schwarz im "
                    "Media Pool. Lösung: in einen Schnitt-Codec wandeln – ProRes "
                    "oder DNxHR im MOV-Container mit PCM-Ton.",
                    "#999999", FONT_SMALL, wraplength=1020).pack(fill="x",
                                                                 padx=14,
                                                                 pady=(0, 8))

        btn_row = self._frame(wrap)
        btn_row.pack(fill="x", padx=14, pady=6)
        self._btn(btn_row, "🔍 Eingabe-Datei prüfen", self._run_resolve_check,
                  side="left", color=BLUE, fg="#ffffff", hover="#0088cc",
                  width=230, height=40)
        self._btn(btn_row, "✅ Empfehlung übernehmen", self._apply_recommendation,
                  side="left", color=GREEN, fg=BG, width=240, height=40)
        self._btn(btn_row, "🧪 Encoder-Verfügbarkeit testen", self._check_encoders,
                  side="left", width=270, height=40)

        self.resolve_text = self._textbox(wrap, height=380, wrap="word")
        self.resolve_text.pack(fill="both", expand=True, padx=14, pady=10)
        self.resolve_text.tag_config("ok",     foreground=GREEN)
        self.resolve_text.tag_config("warn",   foreground=YELLOW)
        self.resolve_text.tag_config("error",  foreground=RED)
        self.resolve_text.tag_config("header", foreground=BLUE)
        self.resolve_text.insert("1.0",
            "Noch keine Prüfung gelaufen.\n\n"
            "Datei im Bereich „Eingabe & Ausgabe“ wählen und hier "
            "„Eingabe-Datei prüfen“ drücken.\n")

    def _rlog(self, text, tag="ok"):
        self.resolve_text.insert("end", text + "\n", tag)
        self.resolve_text.see("end")

    def _run_resolve_check(self):
        p = self.input_file.get()
        if not p or not os.path.isfile(p):
            messagebox.showwarning("Keine Datei",
                                   "Bitte erst eine Eingabe-Datei auswählen.")
            return
        self.resolve_text.delete("1.0", "end")
        self._rlog("╔══ RESOLVE-CHECK ═══════════════════════════════════", "header")
        self._rlog(f"║ Datei: {Path(p).name}", "header")
        self._rlog("╚════════════════════════════════════════════════════\n", "header")

        info = self._last_info or get_file_info(p)
        self._last_info = info
        findings, rec, blocker = analyze_for_resolve(info)

        icons = {"ok": "  ✅ ", "warn": "  ⚠  ", "error": "  ❌ "}
        for sev, txt in findings:
            self._rlog(icons.get(sev, "  • ") + txt, sev)

        self._recommended = rec
        self._rlog("")
        if rec:
            self._rlog("── EMPFEHLUNG ───────────────────────────────────────", "header")
            self._rlog(f"  Preset: {rec}", "ok")
            self._rlog(f"  Grund:  {PRESETS.get(rec, {}).get('desc', '')}", "ok")
            self._rlog("  Mit „Empfehlung übernehmen“ wird das Preset gesetzt.", "ok")
            if blocker:
                self._rlog("\n  Diese Datei importiert Resolve ohne Umwandlung "
                           "NICHT.", "error")
        else:
            self._rlog("── Keine Umwandlung nötig ───────────────────────────", "header")
            self._rlog("  Die Datei ist bereits Resolve-tauglich.", "ok")

        self.tabs.set(TAB_RESOLVE)

    def _apply_recommendation(self):
        rec = self._recommended
        if not rec:
            messagebox.showinfo("Keine Empfehlung",
                "Erst „Eingabe-Datei prüfen“ ausführen – oder die Datei "
                "ist bereits Resolve-tauglich.")
            return
        self._switch_to_preset(rec)
        # Bei variabler Framerate gleich mitfixen
        vs = next((s for s in self._last_info.get("streams", [])
                   if s.get("codec_type") == "video"), None)
        if vs:
            r_fps   = parse_fps(vs.get("r_frame_rate", 0))
            avg_fps = parse_fps(vs.get("avg_frame_rate", 0))
            if r_fps and avg_fps and abs(r_fps - avg_fps) > 0.3:
                self.force_cfr.set(True)
        self._rlog(f"\n→ Preset übernommen: {rec}", "ok")
        self.status_var.set(f"Preset gesetzt: {rec}")
        self.tabs.set(TAB_MAIN)

    def _switch_to_preset(self, name):
        """Setzt Modus, Kategorie und Preset konsistent um."""
        p = PRESETS.get(name)
        if not p:
            return
        self.mode.set("video")
        self.preset_group.set(p.get("group", GRP_RESOLVE))
        self._build_preset_panel()
        self.preset_name.set(name)
        if hasattr(self, "preset_menu"):
            self.preset_menu.configure(values=self._group_presets())
        self._on_preset_change()

    def _check_encoders(self):
        self.resolve_text.delete("1.0", "end")
        self._rlog("── ENCODER-VERFÜGBARKEIT (FFmpeg) ───────────────────", "header")
        needed = {
            "prores_ks": "ProRes (Resolve/FCP)",
            "dnxhd":     "DNxHR / DNxHD (Resolve/Avid)",
            "libx264":   "H.264 (MP4/Plattformen)",
            "libx265":   "H.265 (Mobil)",
            "libvpx-vp9":"VP9 (WebM)",
            "ffv1":      "FFV1 Lossless",
            "utvideo":   "UT Video Lossless",
            "qtrle":     "QuickTime RLE",
            "pcm_s16le": "PCM 16 Bit (Resolve-Audio)",
            "pcm_s24le": "PCM 24 Bit (Resolve-Audio)",
            "aac":       "AAC",
            "libmp3lame":"MP3",
        }
        missing = []
        for enc, label in needed.items():
            ok = ffmpeg_has_encoder(enc)
            self._rlog(f"  {'✅' if ok else '❌'} {enc:<12} – {label}",
                       "ok" if ok else "error")
            if not ok:
                missing.append(enc)
        self._rlog("")
        if missing:
            self._rlog(f"  Fehlende Encoder: {', '.join(missing)}", "warn")
            self._rlog("  Abhilfe: vollstaendiges ffmpeg installieren, z. B.", "warn")
            self._rlog("    sudo pacman -S ffmpeg      (Arch/CachyOS)", "warn")
            self._rlog("    sudo apt install ffmpeg    (Debian/Ubuntu)", "warn")
        else:
            self._rlog("  Alle benötigten Encoder sind vorhanden.", "ok")

    # ── TAB: Wasserzeichen ──────────────────────────────────

    # ── TAB: Trimmen / Schnitt ──────────────────────────────

    def _build_tab_trim(self, parent):
        wrap = self._frame(parent)
        wrap.pack(fill="both", expand=True, padx=4, pady=4)

        self._section(wrap, "✂️ Video-Schnitt & Bereichs-Auswahl (In / Out)")

        top_row = self._frame(wrap)
        top_row.pack(fill="x", padx=14, pady=(2, 4))
        self._check(top_row, "✂️ Schnitt beim Export anwenden (nur gewählten Bereich exportieren)",
                    self.do_trim, GREEN, FONT_BOLD).pack(side="left", padx=(0, 24))
        self._check(top_row, "⚡ Verlustfreier Blitz-Schnitt (-c copy, ohne Neukodierung)",
                    self.trim_copy, YELLOW, FONT_MAIN).pack(side="left")

        # Vorschau-Box + Steuerleiste
        self.trim_prev_box = ctk.CTkFrame(wrap, fg_color="#000000", corner_radius=RAD_BOX, height=225)
        self.trim_prev_box.pack(fill="x", padx=14, pady=4)
        self.trim_prev_box.pack_propagate(False)

        pbar = ctk.CTkFrame(wrap, fg_color=BG2, corner_radius=RAD_BOX)
        pbar.pack(fill="x", padx=14, pady=2)
        self.trim_play_btn = self._btn(pbar, "▶ Abspielen", self._toggle_trim_play,
            color=GREEN, fg=BG, side="left", font=FONT_BOLD, width=130, height=28, padx=(8, 4), pady=4)
        self._btn(pbar, "⏪ -1s", lambda: self._seek_rel(-1.0), side="left", width=60, height=28, padx=2, pady=4)
        self._btn(pbar, "+1s ⏩", lambda: self._seek_rel(1.0), side="left", width=60, height=28, padx=(2, 10), pady=4)
        self._btn(pbar, "📍 Start hier setzen", lambda: self._mark_pos(True),
            color="#1f4d2e", fg=GREEN, hover="#2a663d", side="left", font=FONT_BOLD, width=165, height=28, padx=4, pady=4)
        self._btn(pbar, "📍 Ende hier setzen", lambda: self._mark_pos(False),
            color="#1a3b5c", fg=BLUE, hover="#234f7a", side="left", font=FONT_BOLD, width=165, height=28, padx=4, pady=4)
        self.trim_cur_lbl = self._label(pbar, "00:00:00.0", FG, FONT_MONO, width=95)
        self.trim_cur_lbl.pack(side="right", padx=10)

        self.trim_preview_lbl = ctk.CTkLabel(
            self.trim_prev_box,
            text="🎬 Video laden und Start- oder End-Regler bewegen für Live-Bildvorschau",
            text_color="#777777", font=FONT_MAIN
        )
        self.trim_preview_lbl.pack(expand=True, fill="both", padx=8, pady=8)

        # Slider-Bereich
        ctrl_box = ctk.CTkFrame(wrap, fg_color=BG2, corner_radius=RAD_BOX)
        ctrl_box.pack(fill="x", padx=14, pady=4)

        # Startpunkt (In)
        r_in = self._frame(ctrl_box)
        r_in.pack(fill="x", padx=12, pady=(8, 4))
        self._label(r_in, "▶ Start (In):", GREEN, FONT_BOLD, width=105).pack(side="left")
        self.trim_start_slider = ctk.CTkSlider(
            r_in, from_=0.0, to=100.0, variable=self.trim_start,
            button_color=GREEN, button_hover_color=GREEN_DIM, progress_color=GREEN,
            command=self._on_trim_start_slide
        )
        self.trim_start_slider.pack(side="left", fill="x", expand=True, padx=10)
        self.trim_in_lbl = self._label(r_in, "00:00:00.0", GREEN, FONT_MONO, width=95)
        self.trim_in_lbl.pack(side="left")

        # Endpunkt (Out)
        r_out = self._frame(ctrl_box)
        r_out.pack(fill="x", padx=12, pady=(4, 8))
        self._label(r_out, "⏹ Ende (Out):", BLUE, FONT_BOLD, width=105).pack(side="left")
        self.trim_end_slider = ctk.CTkSlider(
            r_out, from_=0.0, to=100.0, variable=self.trim_end,
            button_color=BLUE, button_hover_color="#0088cc", progress_color=BLUE,
            command=self._on_trim_end_slide
        )
        self.trim_end_slider.pack(side="left", fill="x", expand=True, padx=10)
        self.trim_out_lbl = self._label(r_out, "00:00:00.0", BLUE, FONT_MONO, width=95)
        self.trim_out_lbl.pack(side="left")

        # Info & Mehrteil-Schnittliste
        info_row = self._frame(wrap)
        info_row.pack(fill="x", padx=14, pady=(4, 2))
        self.trim_dur_lbl = self._label(
            info_row, "Ausgewählte Schnitt-Dauer: 00:00:00.0 (0.0 Sek.)",
            YELLOW, FONT_BOLD
        )
        self.trim_dur_lbl.pack(side="left")
        self._btn(info_row, "🗑 Alle löschen", self._clear_segments,
                  side="right", width=110, height=28, padx=(4, 0))
        self._btn(info_row, "↩ Rückgängig", self._remove_last_segment,
                  side="right", width=115, height=28, padx=4)
        self._btn(info_row, "✂️ Bereich rausschneiden", self._cut_out_range,
                  color="#5c1a1a", fg="#ff8888", hover="#7a2323",
                  side="right", font=FONT_BOLD, width=190, height=28, padx=4)
        self._btn(info_row, "➕ Teil behalten", self._add_segment,
                  color="#1f4d2e", fg=GREEN, hover="#2a663d",
                  side="right", font=FONT_BOLD, width=155, height=28, padx=4)

        self.trim_list_box = ctk.CTkTextbox(
            wrap, height=58, fg_color=BG2, text_color=GREEN,
            font=FONT_MONO, corner_radius=RAD_BOX
        )
        self.trim_list_box.pack(fill="x", padx=14, pady=(2, 2))
        self.trim_list_box.insert("1.0", "📋 Schnittliste leer – es wird der obige In/Out-Bereich exportiert.")
        self.trim_list_box.configure(state="disabled")

    def _mpv_ipc(self, cmd):
        import socket
        if not os.path.exists(self._mpv_sock):
            return None
        try:
            s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            s.settimeout(0.2)
            s.connect(self._mpv_sock)
            s.sendall((json.dumps({"command": cmd}) + "\n").encode())
            res = s.recv(1024).decode("utf-8", errors="ignore")
            s.close()
            for line in res.splitlines():
                d = json.loads(line)
                if "data" in d:
                    return d["data"]
        except Exception:
            pass
        return None

    def _stop_mpv(self):
        if self._mpv_proc:
            try:
                self._mpv_proc.terminate()
            except Exception:
                pass
            self._mpv_proc = None
        self._mpv_playing = False
        if hasattr(self, "trim_play_btn"):
            self.trim_play_btn.configure(text="▶ Abspielen", fg_color=GREEN, text_color=BG)
        if hasattr(self, "trim_preview_lbl"):
            self.trim_preview_lbl.pack(expand=True, fill="both", padx=8, pady=8)

    def _toggle_trim_play(self):
        in_p = self.input_file.get()
        if not in_p or not os.path.isfile(in_p):
            return
        if self._mpv_proc and self._mpv_proc.poll() is None:
            self._mpv_ipc(["cycle", "pause"])
            self._mpv_playing = not self._mpv_playing
            lbl = "⏸ Pause" if self._mpv_playing else "▶ Abspielen"
            col = YELLOW if self._mpv_playing else GREEN
            self.trim_play_btn.configure(text=lbl, fg_color=col, text_color=BG)
            return
        self._stop_mpv()
        if os.path.exists(self._mpv_sock):
            os.remove(self._mpv_sock)
        self.trim_prev_box.update_idletasks()
        wid = self.trim_prev_box.winfo_id()
        self._mpv_proc = subprocess.Popen(
            ["mpv", "--vo=null", "--vid=no", f"--start={self.trim_start.get():.3f}",
             "--keep-open=yes", f"--input-ipc-server={self._mpv_sock}", in_p],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        self._mpv_playing = True
        self.trim_play_btn.configure(text="⏸ Pause", fg_color=YELLOW, text_color=BG)
        self._poll_mpv()

    def _poll_mpv(self):
        if not self._mpv_proc or self._mpv_proc.poll() is not None:
            self._stop_mpv()
            return
        pos = self._mpv_ipc(["get_property", "time-pos"])
        if isinstance(pos, (int, float)):
            self.trim_cur_lbl.configure(text=self._fmt_tc(pos))
            if self._mpv_playing and abs(pos - getattr(self, "_last_f", -1.0)) >= 0.4:
                self._last_f = pos
                self._render_trim_preview(pos)
            if self._mpv_playing and abs(pos - getattr(self, "_last_f", -1.0)) >= 0.35:
                self._last_f = pos
                self._render_trim_preview(pos)
        self.root.after(150, self._poll_mpv)

    def _seek_rel(self, sec):
        if self._mpv_proc and self._mpv_proc.poll() is None:
            self._mpv_ipc(["seek", sec, "relative"])

    def _mark_pos(self, is_start):
        pos = self._mpv_ipc(["get_property", "time-pos"])
        if not isinstance(pos, (int, float)):
            pos = self.trim_start.get() if is_start else self.trim_end.get()
        if is_start:
            self.trim_start.set(pos)
            self._on_trim_start_slide(pos)
        else:
            self.trim_end.set(pos)
            self._on_trim_end_slide(pos)

    def _cut_out_range(self):
        if self._duration <= 0:
            return
        cs = round(max(0.0, self.trim_start.get()), 2)
        ce = round(min(self._duration, self.trim_end.get()), 2)
        if ce - cs < 0.05:
            messagebox.showinfo("Zu kurz", "Bitte den Bereich markieren, der entfernt werden soll.")
            return
        # Falls Liste noch leer ist, mit dem gesamten Video starten
        base = list(self.trim_segments) if self.trim_segments else [(0.0, round(self._duration, 2))]
        new_segs = []
        for s, e in base:
            if ce <= s or cs >= e:
                new_segs.append((s, e))
            else:
                if cs - s >= 0.05:
                    new_segs.append((s, cs))
                if e - ce >= 0.05:
                    new_segs.append((ce, e))
        self.trim_segments = new_segs
        self.do_trim.set(True)
        self._refresh_seg_label()

    def _add_segment(self):
        if self._duration <= 0:
            return
        s = round(max(0.0, self.trim_start.get()), 2)
        e = round(min(self._duration, self.trim_end.get()), 2)
        if e - s < 0.05:
            messagebox.showinfo("Zu kurz", "Bitte einen Bereich von mindestens 0.05 Sekunden wählen.")
            return
        if self.trim_segments and self.trim_segments[-1] == (s, e):
            messagebox.showinfo("Bereits in Liste", "Genau dieser Abschnitt wurde gerade schon hinzugefügt.")
            return
        self.trim_segments.append((s, e))
        self.do_trim.set(True)
        self._refresh_seg_label()
        # Start automatisch hinter diesen Teil setzen, damit man direkt weitersuchen kann
        next_s = min(self._duration, e + 0.1)
        self.trim_start.set(next_s)
        if self.trim_end.get() <= next_s:
            self.trim_end.set(self._duration)
        self._update_trim_labels(next_s, render_frame=True)

    def _remove_last_segment(self):
        if self.trim_segments:
            self.trim_segments.pop()
            self._refresh_seg_label()

    def _clear_segments(self):
        self.trim_segments.clear()
        self._refresh_seg_label()

    def _refresh_seg_label(self):
        if not hasattr(self, "trim_list_box"):
            return
        self.trim_list_box.configure(state="normal")
        self.trim_list_box.delete("1.0", "end")
        if not self.trim_segments:
            self.trim_list_box.configure(text_color="#888888")
            self.trim_list_box.insert("1.0", "📋 Schnittliste leer – es wird der obige In/Out-Bereich exportiert.")
        else:
            self.trim_list_box.configure(text_color=GREEN)
            total = sum(e - s for s, e in self.trim_segments)
            lines = [f"📋 Aktive Schnittliste ({len(self.trim_segments)} Teile | Gesamtdauer: {self._fmt_tc(total)} / {total:.1f}s):"]
            for i, (s, e) in enumerate(self.trim_segments):
                lines.append(f"   • Teil {i+1}:  {self._fmt_tc(s)}  →  {self._fmt_tc(e)}   ({e - s:.1f} Sek.)")
            self.trim_list_box.insert("1.0", "\n".join(lines))
        self.trim_list_box.configure(state="disabled")

    def _fmt_tc(self, sec):
        sec = max(0.0, float(sec))
        h = int(sec // 3600)
        m = int((sec % 3600) // 60)
        s = sec % 60
        return f"{h:02d}:{m:02d}:{s:04.1f}"

    def _on_trim_start_slide(self, val):
        v = float(val)
        if v >= self.trim_end.get():
            self.trim_end.set(min(self._duration, v + 0.1))
        self.do_trim.set(True)
        self._update_trim_labels(v)

    def _on_trim_end_slide(self, val):
        v = float(val)
        if v <= self.trim_start.get():
            self.trim_start.set(max(0.0, v - 0.1))
        self.do_trim.set(True)
        self._update_trim_labels(v)

    def _reset_trim(self):
        self._clear_segments()
        self._stop_mpv()
        self.trim_start.set(0.0)
        self.trim_end.set(self._duration)
        self.do_trim.set(False)
        self._update_trim_labels(0.0)

    def _update_trim_labels(self, preview_sec):
        s = self.trim_start.get()
        e = self.trim_end.get()
        d = max(0.0, e - s)
        self.trim_in_lbl.configure(text=self._fmt_tc(s))
        self.trim_out_lbl.configure(text=self._fmt_tc(e))
        self.trim_dur_lbl.configure(
            text=f"Ausgewählte Schnitt-Dauer: {self._fmt_tc(d)}  ({d:.1f} Sek.)"
        )
        if self._trim_job:
            self.root.after_cancel(self._trim_job)
        self._trim_job = self.root.after(180, lambda: self._render_trim_preview(preview_sec))

    def _render_trim_preview(self, sec):
        in_p = self.input_file.get()
        if not in_p or not os.path.isfile(in_p):
            return
        tmp_img = "/tmp/tux_trim_preview.png"
        def worker():
            try:
                subprocess.run(
                    ["ffmpeg", "-y", "-ss", f"{sec:.3f}", "-i", in_p,
                     "-frames:v", "1", "-vf", "scale=460:-1", tmp_img],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5
                )
                if os.path.isfile(tmp_img):
                    from PIL import Image
                    pil_im = Image.open(tmp_img)
                    w, h = pil_im.size
                    ctk_im = ctk.CTkImage(light_image=pil_im, dark_image=pil_im, size=(w, h))
                    self.root.after(0, lambda: self._apply_trim_preview(ctk_im))
            except Exception:
                pass
        threading.Thread(target=worker, daemon=True).start()

    def _apply_trim_preview(self, ctk_im):
        self._trim_img = ctk_im
        self.trim_preview_lbl.configure(image=ctk_im, text="")

    def _build_tab_watermark(self, parent):
        wrap = self._frame(parent)
        wrap.pack(fill="both", expand=True)

        self._section(wrap, "💧 Wasserzeichen-Einstellungen")

        self._check(wrap, "Wasserzeichen aktivieren", self.do_wm,
                    GREEN, FONT_BOLD, self._on_wm_toggle).pack(anchor="w",
                                                               padx=14, pady=4)

        self.wm_frame_inner = ctk.CTkFrame(wrap, fg_color=BG2,
                                           corner_radius=RAD_BOX)
        self.wm_frame_inner.pack(fill="x", padx=14, pady=6)

        self._label(self.wm_frame_inner,
                    "Logo/Wasserzeichen-Datei (PNG mit Alpha):").pack(
                        anchor="w", padx=12, pady=(10, 2))
        r2 = self._frame(self.wm_frame_inner)
        r2.pack(fill="x", padx=12, pady=2)
        self._entry(r2, self.wm_file).pack(side="left", fill="x",
                                           expand=True, padx=(0, 6))
        self._btn(r2, "Wählen…", self._browse_wm, side="left")
        self._btn(r2, "👁 Vorschau", self._show_wm_preview, side="left")

        ctrl = self._frame(self.wm_frame_inner)
        ctrl.pack(fill="x", padx=12, pady=(8, 12))

        self._label(ctrl, "Position:").grid(row=0, column=0, sticky="w",
                                            padx=6, pady=6)
        self._menu(ctrl, self.wm_position, list(WM_POSITIONS.keys()),
                   width=220).grid(row=0, column=1, sticky="w", padx=6)

        self._label(ctrl, "Deckkraft:").grid(row=1, column=0, sticky="w",
                                             padx=6, pady=6)
        ctk.CTkSlider(ctrl, from_=0, to=1, number_of_steps=20,
                      variable=self.wm_opacity, width=240,
                      command=lambda v: self._update_wm_labels(),
                      fg_color=BG3, progress_color=GREEN_DIM,
                      button_color=GREEN, button_hover_color=GREEN_DIM
                      ).grid(row=1, column=1, sticky="w", padx=6)
        self.wm_op_lbl = self._label(ctrl, "", GREEN, FONT_MONO)
        self.wm_op_lbl.grid(row=1, column=2, sticky="w", padx=8)

        self._label(ctrl, "Größe (% Breite):").grid(row=2, column=0, sticky="w",
                                                    padx=6, pady=6)
        ctk.CTkSlider(ctrl, from_=0.05, to=0.50, number_of_steps=45,
                      variable=self.wm_scale, width=240,
                      command=lambda v: self._update_wm_labels(),
                      fg_color=BG3, progress_color=GREEN_DIM,
                      button_color=GREEN, button_hover_color=GREEN_DIM
                      ).grid(row=2, column=1, sticky="w", padx=6)
        self.wm_sc_lbl = self._label(ctrl, "", GREEN, FONT_MONO)
        self.wm_sc_lbl.grid(row=2, column=2, sticky="w", padx=8)

        self._section(wrap, "👁 Live-Vorschau (Wasserzeichen-Platzierung)")
        prev_box = ctk.CTkFrame(wrap, fg_color=BG2, corner_radius=RAD_BOX)
        prev_box.pack(pady=8)
        self.preview_canvas = ctk.CTkCanvas(prev_box, width=640, height=360,
                                            bg="#111111", highlightthickness=1,
                                            highlightbackground=BORDER)
        self.preview_canvas.pack(padx=10, pady=10)
        self._draw_preview_placeholder()
        self._update_wm_labels()
        self._on_wm_toggle()

    def _update_wm_labels(self):
        if hasattr(self, "wm_op_lbl"):
            self.wm_op_lbl.configure(text=f"{int(self.wm_opacity.get()*100):3d} %")
        if hasattr(self, "wm_sc_lbl"):
            self.wm_sc_lbl.configure(text=f"{int(self.wm_scale.get()*100):3d} %")

    # ── TAB: Hash ───────────────────────────────────────────

    def _build_tab_hash(self, parent):
        wrap = ctk.CTkScrollableFrame(parent, fg_color=BG,
                                      corner_radius=RAD_BOX,
                                      scrollbar_button_color=BG4,
                                      scrollbar_button_hover_color=GREEN_DIM)
        wrap.pack(fill="both", expand=True, padx=4, pady=4)

        self._section(wrap, "🔐 Hash-Verifikation für Verteilung")

        self._check(wrap, "Hash automatisch nach Export berechnen",
                    self.do_hash).pack(anchor="w", padx=14, pady=6)

        self._label(wrap, "Hash-Algorithmus:").pack(anchor="w", padx=14,
                                                    pady=(6, 2))

        algo_frame = ctk.CTkFrame(wrap, fg_color=BG2, corner_radius=RAD_BOX)
        algo_frame.pack(fill="x", padx=14, pady=4)
        for algo in HASH_ALGOS:
            desc = {
                "SHA-256":  "✅ Empfohlen – YouTube, Git, Standard",
                "SHA-512":  "💪 Maximale Sicherheit – Archiv",
                "MD5":      "⚡ Schnell – nur für Duplikat-Check",
                "SHA-1":    "⚠ Veraltet – nur für Kompatibilität",
                "BLAKE2b":  "🚀 Modern & schnell – beste Wahl für große Dateien",
            }.get(algo, "")
            row = self._frame(algo_frame)
            row.pack(fill="x", padx=10, pady=3)
            self._radio(row, f"{algo:10s}", self.hash_algo, algo,
                        GREEN, FONT_MONO).pack(side="left")
            self._label(row, desc, "#999999", FONT_SMALL).pack(side="left",
                                                               padx=10)

        self._section(wrap, "🔍 Datei-Hash manuell berechnen")
        hrow = self._frame(wrap)
        hrow.pack(fill="x", padx=14, pady=2)
        self.hash_file_var = tk.StringVar()
        self._entry(hrow, self.hash_file_var).pack(side="left", fill="x",
                                                   expand=True, padx=(0, 6))
        self._btn(hrow, "Datei…", lambda: self.hash_file_var.set(
            filedialog.askopenfilename()), side="left", width=110)
        self._btn(hrow, "Hash berechnen", self._calc_manual_hash, side="left",
                  color=BLUE, fg="#ffffff", hover="#0088cc")

        self.hash_result = self._textbox(wrap, height=140, wrap="word")
        self.hash_result.configure(text_color=GREEN)
        self.hash_result.pack(fill="x", padx=14, pady=10)

        self._section(wrap, "📤 Plattform-Empfehlungen für Verifikation")
        tips = [
            "YouTube:  SHA-256 in Video-Beschreibung als Fingerabdruck empfohlen",
            "GitHub:   SHA-256 in CHECKSUMS.txt – Standard für Releases",
            "TikTok:   Kein offizieller Hash – eigene Archiv-Kopie SHA-512",
            "Musik:    MD5 für schnelle Duplikat-Erkennung in DAW-Projekten",
            "Archiv:   BLAKE2b oder SHA-512 für langzeitige Verifikation",
        ]
        for tip in tips:
            self._label(wrap, f"  • {tip}", "#777777", FONT_SMALL).pack(
                fill="x", padx=30)

    # ── TAB: Protokoll ──────────────────────────────────────

    def _build_tab_log(self, parent):
        wrap = self._frame(parent)
        wrap.pack(fill="both", expand=True)

        self._section(wrap, "📋 Verarbeitungs-Protokoll")
        btn_row = self._frame(wrap)
        btn_row.pack(fill="x", padx=14, pady=8)
        self._btn(btn_row, "🗑 Protokoll leeren", self._clear_log, side="left")
        self._btn(btn_row, "💾 Protokoll speichern", self._save_log, side="left")

        self.log = self._textbox(wrap, height=420, wrap="word")
        self.log.pack(fill="both", expand=True, padx=14, pady=(4, 14))
        self.log.tag_config("info",   foreground=FG)
        self.log.tag_config("ok",     foreground=GREEN)
        self.log.tag_config("warn",   foreground=YELLOW)
        self.log.tag_config("error",  foreground=RED)
        self.log.tag_config("header", foreground=GREEN)
        self.log.tag_config("hash",   foreground=BLUE)

    # ── LOGO ANIMATION ──────────────────────────────────────

    def _draw_logo(self, angle):
        c = self.logo_canvas
        c.delete("all")
        cx, cy, r = 52, 52, 40

        for i in range(12):
            a = math.radians(angle + i * 30)
            x = cx + r * math.cos(a)
            y = cy + r * math.sin(a)
            size = 3.5 if i % 3 == 0 else 2
            col = GREEN if i % 3 == 0 else GREEN_DIM
            c.create_oval(x-size, y-size, x+size, y+size, fill=col, outline="")

        c.create_oval(cx-26, cy-26, cx+26, cy+26, outline=BLUE, width=2)
        c.create_text(cx, cy, text="TX", fill=GREEN, font=("Monospace", 14, "bold"))

    def _animate_logo(self):
        self.logo_angle = (self.logo_angle + 3) % 360
        self._draw_logo(self.logo_angle)
        self._logo_anim = self.root.after(60, self._animate_logo)

    # ── WASSERZEICHEN VORSCHAU ──────────────────────────────

    def _draw_preview_placeholder(self):
        c = self.preview_canvas
        c.delete("all")
        c.create_rectangle(0, 0, 640, 360, fill="#111111", outline="")
        for y in range(0, 360, 40):
            c.create_line(0, y, 640, y, fill="#1a1a1a")
        for x in range(0, 640, 80):
            c.create_line(x, 0, x, 360, fill="#1a1a1a")
        c.create_text(320, 180, text="🎬 Video-Vorschau\n(Wasserzeichen-Platzierung)",
                      fill="#3a3a3a", font=("Sans", 14), justify="center")

    def _show_wm_preview(self):
        if not PIL_AVAILABLE:
            messagebox.showwarning("PIL fehlt",
                "Pillow nicht installiert:\npip install pillow --break-system-packages")
            return
        wm_path = self.wm_file.get()
        if not wm_path or not os.path.isfile(wm_path):
            messagebox.showwarning("Kein Wasserzeichen",
                "Bitte erst eine Wasserzeichen-Datei auswählen.")
            return

        try:
            bg_img = Image.new("RGB", (640, 360), color="#111111")
            wm_img = Image.open(wm_path).convert("RGBA")

            target_w = int(640 * self.wm_scale.get())
            ratio    = target_w / wm_img.width
            target_h = int(wm_img.height * ratio)
            wm_img   = wm_img.resize((target_w, target_h), Image.LANCZOS)

            if self.wm_opacity.get() < 1.0:
                r2,g2,b2,a2 = wm_img.split()
                a2 = a2.point(lambda p: int(p * self.wm_opacity.get()))
                wm_img.putalpha(a2)

            pos_key = self.wm_position.get()
            margin  = 20
            pos_map = {
                "Unten rechts": (640 - target_w - margin, 360 - target_h - margin),
                "Unten links":  (margin, 360 - target_h - margin),
                "Oben rechts":  (640 - target_w - margin, margin),
                "Oben links":   (margin, margin),
                "Mitte":        ((640 - target_w)//2, (360 - target_h)//2),
            }
            px, py = pos_map.get(pos_key, (margin, margin))

            bg_rgba = bg_img.convert("RGBA")
            bg_rgba.paste(wm_img, (px, py), mask=wm_img)
            final = bg_rgba.convert("RGB")

            self._preview_img = ImageTk.PhotoImage(final)
            self.preview_canvas.create_image(0, 0, anchor="nw",
                                             image=self._preview_img)
            self.preview_canvas.create_text(10, 345, anchor="sw",
                text=f"Position: {pos_key}  |  Größe: {int(self.wm_scale.get()*100)}%"
                     f"  |  Deckkraft: {int(self.wm_opacity.get()*100)}%",
                fill=GREEN, font=FONT_SMALL)
        except Exception as e:
            messagebox.showerror("Vorschau-Fehler", str(e))

    # ── VERARBEITUNG ────────────────────────────────────────

    def _current_preset(self):
        return PRESETS.get(self.preset_name.get(), PRESETS[PRESET_ALLROUND])

    def _prepare_concat_source(self, src_path):
        self.status_var.set("Füge Schnitt-Teile zusammen...")
        self.root.update_idletasks()
        ext = Path(src_path).suffix or ".mp4"
        list_txt = "/tmp/tux_concat_list.txt"
        merged_tmp = f"/tmp/tux_merged_input{ext}"
        try:
            with open(list_txt, "w", encoding="utf-8") as lf:
                for idx, (s, e) in enumerate(self.trim_segments):
                    seg_file = f"/tmp/tux_seg_{idx}{ext}"
                    if getattr(self, "trim_copy", None) and self.trim_copy.get():
                        cmd = ["ffmpeg", "-y", "-ss", f"{s:.3f}", "-i", src_path,
                               "-t", f"{max(0.1, e - s):.3f}", "-c", "copy", seg_file]
                    else:
                        cmd = ["ffmpeg", "-y", "-ss", f"{s:.3f}", "-i", src_path,
                               "-t", f"{max(0.1, e - s):.3f}", "-c:v", "libx264", "-crf", "16",
                               "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k", seg_file]
                    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
                    lf.write(f"file '{seg_file}'\n")
            subprocess.run(
                ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_txt,
                 "-c", "copy", merged_tmp],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
            )
            return merged_tmp
        except Exception as err:
            messagebox.showerror("Schnitt-Fehler", f"Teile konnten nicht verbunden werden:\n{err}")
            return None

    def _build_ffmpeg_args(self, in_path, out_path):
        """Baut den FFmpeg-Aufruf als Argument-Liste (ohne Shell)."""
        mode = self.mode.get()
        trim_active = getattr(self, "do_trim", None) and self.do_trim.get() and self._duration > 0
        t_start = max(0.0, self.trim_start.get()) if trim_active else 0.0
        t_end   = min(self._duration, self.trim_end.get()) if trim_active else self._duration
        t_dur   = max(0.1, t_end - t_start)

        if trim_active and getattr(self, "trim_copy", None) and self.trim_copy.get():
            return ["ffmpeg", "-y", "-hide_banner", "-nostats", "-progress", "pipe:1",
                    "-ss", f"{t_start:.3f}", "-i", in_path, "-t", f"{t_dur:.3f}",
                    "-c", "copy", out_path]

        args = ["ffmpeg", "-y", "-hide_banner", "-nostats", "-progress", "pipe:1"]
        if trim_active:
            args += ["-ss", f"{t_start:.3f}"]
        args += ["-i", in_path]
        if trim_active:
            args += ["-t", f"{t_dur:.3f}"]

        # ── Audio-Modi ──────────────────────────────────────
        if mode in ("audio", "extract"):
            ap = AUDIO_PRESETS.get(self.audio_preset.get(),
                                   list(AUDIO_PRESETS.values())[0])
            args += ["-vn", "-c:a", ap["codec"]]
            if ap["bitrate"] != "0":
                args += ["-b:a", ap["bitrate"]]
            args += [out_path]
            return args

        # ── Video ───────────────────────────────────────────
        pname  = self.preset_name.get()
        preset = self._current_preset()

        vcodec   = preset["vcodec"]
        acodec   = preset["acodec"]
        vbitrate = preset["vbitrate"]
        abitrate = preset["abitrate"]
        fps      = preset["fps"]
        res      = preset["resolution"]
        vopts    = list(preset.get("vopts", []))
        aopts    = list(preset.get("aopts", []))
        fopts    = list(preset.get("fopts", []))

        if pname == "Benutzerdefiniert":
            res      = self.custom_res.get()
            fps      = self.custom_fps.get()
            vbitrate = self.custom_vbr.get()
            abitrate = self.custom_abr.get()

        copy_video = (vcodec == "copy")
        copy_audio = (acodec == "copy")

        # Filter (Rotation + Wasserzeichen) – mit Stream-Copy unmöglich
        rot = ROTATION_OPTIONS.get(self.rotation.get(), "")
        wm_path = self.wm_file.get()
        wm_want = self.do_wm.get() and wm_path and os.path.isfile(wm_path)

        if copy_video and (rot or wm_want):
            self._log_msg("⚠ Preset nutzt Stream-Copy – Rotation und "
                          "Wasserzeichen werden dabei übersprungen.", "warn")
            rot, wm_want = "", False

        vf_filters = [rot] if rot else []

        if wm_want:
            args += ["-i", wm_path]
            pos     = WM_POSITIONS.get(self.wm_position.get(), "20:20")
            scale_w = f"iw*{self.wm_scale.get():.2f}:-1"
            opacity = self.wm_opacity.get()
            chain = (f"[1:v]scale={scale_w},format=rgba,"
                     f"colorchannelmixer=aa={opacity:.2f}[wm];"
                     f"[0:v][wm]overlay={pos}")
            if vf_filters:
                chain += "," + ",".join(vf_filters)
            args += ["-filter_complex", chain]
        elif vf_filters:
            args += ["-vf", ",".join(vf_filters)]

        # Video-Codec
        args += ["-c:v", vcodec]
        if not copy_video:
            if vbitrate and vbitrate != "0":
                args += ["-b:v", vbitrate]
            if res and res not in ("original", ""):
                args += ["-s", res]
            if fps and fps not in ("original", ""):
                args += ["-r", fps]
            elif self.force_cfr.get() and self._src_fps:
                args += ["-r", f"{self._src_fps:.6f}"]
            if self.force_cfr.get():
                args += ["-fps_mode", "cfr"]
            # "-preset" nur bei Encodern, die es kennen
            if preset.get("use_preset", False):
                quality_map = {"fast": "ultrafast", "balanced": "medium",
                               "best": "slow"}
                ff_pre = preset.get("preset") or quality_map.get(
                    self.quality_mode.get(), "medium")
                args += ["-preset", ff_pre]
            args += vopts

        # Audio-Codec
        args += ["-c:a", acodec]
        if not copy_audio:
            no_bitrate = acodec.startswith("pcm_") or acodec in ("flac", "alac")
            if abitrate and abitrate != "0" and not no_bitrate:
                args += ["-b:a", abitrate]
            args += aopts

        args += fopts
        args += [out_path]
        return args

    def _start_processing(self):
        if self._processing:
            messagebox.showinfo("Läuft bereits",
                                "Es läuft schon eine Verarbeitung.")
            return

        in_p = self.input_file.get()
        out_d = self.output_dir.get()

        if not in_p or not os.path.isfile(in_p):
            messagebox.showerror("Fehler", "Bitte eine gültige Eingabe-Datei auswählen.")
            return

        if not ffmpeg_available():
            messagebox.showerror("FFmpeg fehlt", "FFmpeg wurde im System nicht gefunden.")
            return

        try:
            os.makedirs(out_d, exist_ok=True)
        except Exception as e:
            messagebox.showerror("Ausgabe-Ordner", f"Ordner nicht anlegbar:\n{e}")
            return

        mode = self.mode.get()
        stem = Path(in_p).stem

        if mode in ("audio", "extract"):
            ap = AUDIO_PRESETS.get(self.audio_preset.get(), list(AUDIO_PRESETS.values())[0])
            ext = ap["format"]
            suffix = "audio"
        else:
            preset = self._current_preset()
            ext = preset.get("format", "mp4")
            suffix = "resolve" if preset.get("editing") else "optimized"
            # Encoder vorhanden?
            vcodec = preset["vcodec"]
            if vcodec != "copy" and not ffmpeg_has_encoder(vcodec):
                messagebox.showerror("Encoder fehlt",
                    f"Dein FFmpeg kennt den Encoder „{vcodec}“ nicht.\n"
                    "Im Bereich „Resolve-Check“ zeigt „Encoder-Verfügbarkeit "
                    "testen“ alle Details.")
                return

        out_p = os.path.join(out_d, f"{stem}_{suffix}.{ext}")
        if os.path.abspath(out_p) == os.path.abspath(in_p):
            out_p = os.path.join(out_d, f"{stem}_{suffix}_neu.{ext}")

        if hasattr(self, "_stop_mpv"):
            self._stop_mpv()
        if getattr(self, "do_trim", None) and self.do_trim.get() and getattr(self, "trim_segments", []):
            in_p = self._prepare_concat_source(in_p)
            if not in_p:
                return
            self.do_trim.set(False)
            args = self._build_ffmpeg_args(in_p, out_p)
            self.do_trim.set(True)
        else:
            args = self._build_ffmpeg_args(in_p, out_p)

        self._processing = True
        self._cancelled  = False
        self._prog_det   = self._duration > 0
        if self._prog_det:
            self.progress.configure(mode="determinate")
            self.progress.set(0)
        else:
            self.progress.configure(mode="indeterminate")
            self.progress.start()
        self.status_var.set("Verarbeitung läuft...")
        self._log_msg(f"\n[{datetime.now().strftime('%H:%M:%S')}] STARTE EXPORT", "header")
        if mode == "video":
            self._log_msg(f"Preset: {self.preset_name.get()}", "info")
        self._log_msg(f"Befehl: {quote_cmd(args)}\n", "info")

        threading.Thread(target=self._run_ffmpeg_thread,
                         args=(args, out_p), daemon=True).start()

    def _run_ffmpeg_thread(self, args, out_p):
        err_lines = []
        try:
            self._proc = subprocess.Popen(args, stdout=subprocess.PIPE,
                                          stderr=subprocess.PIPE, text=True,
                                          bufsize=1)
        except Exception as e:
            self.root.after(0, lambda: self._on_processing_done(-1, out_p, str(e)))
            return

        def drain_err():
            try:
                for line in self._proc.stderr:
                    err_lines.append(line)
                    if len(err_lines) > 400:
                        del err_lines[:100]
            except Exception:
                pass

        t_err = threading.Thread(target=drain_err, daemon=True)
        t_err.start()

        try:
            for line in self._proc.stdout:
                line = line.strip()
                if line.startswith("out_time_us=") and self._duration > 0:
                    try:
                        secs = int(line.split("=", 1)[1]) / 1_000_000
                        pct = max(0.0, min(100.0, secs / self._duration * 100))
                        self.root.after(0, self._set_progress, pct)
                    except Exception:
                        pass
                elif line.startswith("speed="):
                    spd = line.split("=", 1)[1]
                    self.root.after(0, lambda s=spd: self.status_var.set(
                        f"Verarbeitung läuft... ({s})"))
        except Exception:
            pass

        rc = self._proc.wait()
        t_err.join(timeout=2)
        self.root.after(0, lambda: self._on_processing_done(
            rc, out_p, "".join(err_lines)))

    def _set_progress(self, pct):
        try:
            if self._prog_det:
                self.progress.set(pct / 100.0)
                base = self.status_var.get().split(" (")[0]
                self.status_var.set(f"{base}  {pct:5.1f} %")
        except Exception:
            pass

    def _on_processing_done(self, rc, out_p, err):
        self._processing = False
        self._proc = None
        try:
            if not self._prog_det:
                self.progress.stop()
            self.progress.configure(mode="determinate")
            self.progress.set(0)
        except Exception:
            pass

        if self._cancelled:
            self.status_var.set("Verarbeitung abgebrochen.")
            self._log_msg("⬛ ABGEBROCHEN – Teildatei bleibt liegen.", "warn")
            return

        if rc == 0 and os.path.isfile(out_p) and os.path.getsize(out_p) > 0:
            size = format_size(os.path.getsize(out_p))
            self.status_var.set("Fertigstellung erfolgreich!")
            self._log_msg(f"✅ ERFOLG: Datei erstellt ({size})", "ok")
            self._log_msg(f"Pfad: {out_p}", "info")

            if self.do_hash.get():
                algo = self.hash_algo.get()
                self.status_var.set(f"Berechne {algo}...")
                h_val = compute_hash(out_p, algo)
                self._log_msg(f"🔐 HASH ({algo}): {h_val}", "hash")

            self.status_var.set("Bereit.")
            self._show_success_dialog(out_p, size)
        else:
            self.status_var.set("Fehler bei Verarbeitung.")
            self._log_msg("❌ FEHLER bei Verarbeitung!", "error")
            self._log_msg(err or "(keine FFmpeg-Ausgabe)", "error")
            tail = "\n".join([l for l in (err or "").splitlines() if l.strip()][-8:])
            messagebox.showerror("Fehler",
                f"FFmpeg Fehler:\n\n{tail[:900]}\n\n"
                "Vollständige Ausgabe im Bereich „Protokoll“.")

    def _show_success_dialog(self, out_p, size=""):
        """Eigenes Erfolgs-Fenster mit kopierbarem Pfad.

        Die Standard-Messagebox zeigt den Pfad nur als toten Text: nicht
        markierbar, nicht kopierbar. Wer die Datei danach in Resolve, ins
        Terminal oder in einen Upload ziehen wollte, musste den Pfad
        abtippen. Hier steht er in einem schreibgeschuetzten Feld, ist
        beim Oeffnen bereits markiert (Strg+C) und laesst sich zusaetzlich
        per Knopf in die Zwischenablage legen.
        """
        win = ctk.CTkToplevel(self.root, fg_color=BG)
        win.title("✅ Erfolg")
        win.resizable(False, False)
        win.transient(self.root)

        box = ctk.CTkFrame(win, fg_color=BG2, corner_radius=RAD_BOX)
        box.pack(fill="both", expand=True, padx=14, pady=14)

        ctk.CTkLabel(box, text="Datei erfolgreich optimiert:",
                     text_color=GREEN, font=FONT_BOLD, anchor="w",
                     justify="left").pack(fill="x", padx=18, pady=(18, 2))

        if size:
            ctk.CTkLabel(box, text=f"Größe: {size}", text_color="#777777",
                         font=FONT_SMALL, anchor="w",
                         justify="left").pack(fill="x", padx=18, pady=(0, 10))

        path_var = tk.StringVar(value=out_p)
        entry = ctk.CTkEntry(win, textvariable=path_var, width=620, height=38,
                             font=FONT_MONO, fg_color=BG3, text_color=FG,
                             border_color=BORDER, border_width=1,
                             corner_radius=RAD_ENTRY)
        entry.pack(in_=box, padx=18, pady=(0, 6))
        # Erst Text setzen, dann sperren – readonly laesst Markieren und
        # Strg+C zu, verhindert aber Tippen.
        entry.configure(state="readonly")

        ctk.CTkLabel(box, text="Der Pfad ist markiert – Strg+C kopiert ihn.",
                     text_color="#777777", font=FONT_SMALL, anchor="w",
                     justify="left").pack(fill="x", padx=18, pady=(0, 12))

        btn_row = ctk.CTkFrame(box, fg_color="transparent")
        btn_row.pack(fill="x", padx=18, pady=(0, 18))

        def close():
            try:
                win.grab_release()
            except Exception:
                pass
            win.destroy()

        def reset_label():
            if win.winfo_exists():
                copy_btn.configure(text="📋 Pfad kopieren")

        def do_copy():
            try:
                self.root.clipboard_clear()
                self.root.clipboard_append(out_p)
                # Ohne update() ist der Inhalt weg, sobald das Fenster zu ist.
                self.root.update()
                copy_btn.configure(text="✔ Kopiert!")
                self.status_var.set("Pfad in die Zwischenablage kopiert.")
                win.after(1500, reset_label)
            except Exception as e:
                copy_btn.configure(text="⚠ Fehler")
                self._log_msg(f"⚠ Zwischenablage nicht erreichbar: {e}", "warn")

        copy_btn = ctk.CTkButton(btn_row, text="📋 Pfad kopieren",
                                 command=do_copy, width=190, height=38,
                                 corner_radius=RAD_BTN, font=FONT_MAIN,
                                 fg_color=BG3, text_color=FG,
                                 hover_color=BG4, border_width=0)
        copy_btn.pack(side="left")

        ctk.CTkButton(btn_row, text="OK", command=close, width=130, height=38,
                      corner_radius=RAD_BTN, font=FONT_BOLD,
                      fg_color=GREEN, text_color=BG,
                      hover_color=GREEN_DIM, border_width=0).pack(side="right")

        win.protocol("WM_DELETE_WINDOW", close)
        win.bind("<Escape>", lambda e: close())
        win.bind("<Return>", lambda e: close())

        # Mittig ueber dem Hauptfenster platzieren
        win.update_idletasks()
        w, h = win.winfo_width(), win.winfo_height()
        x = self.root.winfo_rootx() + max(0, (self.root.winfo_width() - w) // 2)
        y = self.root.winfo_rooty() + max(0, (self.root.winfo_height() - h) // 3)
        win.geometry(f"+{x}+{y}")

        def arm():
            """Fokus, Markierung und Modal-Sperre setzen.

            grab_set scheitert, solange das Fenster noch nicht sichtbar
            ist – deshalb verzoegert und mit Fallback.
            """
            if not win.winfo_exists():
                return
            try:
                win.lift()
                win.focus_force()
                entry.focus_set()
                entry.select_range(0, "end")
                entry.icursor("end")
                # icursor allein scrollt nicht mit: bei langen Pfaden stand
                # sonst der Anfang im Feld und der Dateiname war abgeschnitten.
                entry.xview_moveto(1.0)
            except Exception:
                pass
            try:
                win.grab_set()
            except Exception:
                win.after(150, lambda: win.winfo_exists() and win.grab_set())

        win.after(120, arm)
        return win

    # ── LOG & HANDLER ───────────────────────────────────────

    def _log_msg(self, text, tag="info"):
        self.log.insert("end", text + "\n", tag)
        self.log.see("end")

    def _clear_log(self):
        self.log.delete("1.0", "end")

    def _save_log(self):
        p = filedialog.asksaveasfilename(defaultextension=".txt",
                                         filetypes=[("Text", "*.txt")])
        if p:
            with open(p, "w") as f:
                f.write(self.log.get("1.0", "end"))

    def _browse_input(self):
        try:
            res = subprocess.run(
                ["kdialog", "--getopenfilename", os.path.expanduser("~"), "Video/Audio (*.mp4 *.mkv *.mov *.avi *.webm *.mp3 *.wav *.flac *.ogg *.m4a)"],
                capture_output=True, text=True
            )
            p = res.stdout.strip() if res.returncode == 0 else ""
        except FileNotFoundError:
            p = filedialog.askopenfilename(filetypes=VIDEO_FILETYPES)
        if p:
            self.input_file.set(p)
            self._on_input_change()

    def _browse_output(self):
        d = filedialog.askdirectory()
        if d:
            self.output_dir.set(d)

    def _browse_wm(self):
        p = filedialog.askopenfilename(filetypes=[("Bilder", "*.png *.jpg *.jpeg")])
        if p:
            self.wm_file.set(p)

    def _on_input_change(self):
        p = self.input_file.get()
        if not os.path.isfile(p):
            return
        info = get_file_info(p)
        self._last_info = info
        fmt = info.get("format", {})
        size = format_size(int(fmt.get("size", 0) or 0))
        try:
            dur = float(fmt.get("duration", 0) or 0)
        except Exception:
            dur = 0.0
        self._duration = dur
        if hasattr(self, "trim_start_slider"):
            max_d = max(0.1, dur)
            self.trim_start_slider.configure(to=max_d)
            self.trim_end_slider.configure(to=max_d)
            self.trim_start.set(0.0)
            self.trim_end.set(dur)
            self._update_trim_labels(0.0)
        mins, secs = divmod(dur, 60)

        vs = next((s for s in info.get("streams", [])
                   if s.get("codec_type") == "video"), None)
        as_ = next((s for s in info.get("streams", [])
                    if s.get("codec_type") == "audio"), None)
        self._src_fps = parse_fps(vs.get("avg_frame_rate", 0)) if vs else 0.0

        # Video-Codec per ffprobe bestimmen (Fallback auf die Stream-Liste)
        vcodec = probe_video_codec(p) or (
            (vs.get("codec_name") or "").lower() if vs else "")
        container = (fmt.get("format_name", "") or "").lower()

        detail = f"Datei: {Path(p).name} | Größe: {size} | Dauer: {int(mins)}m {int(secs)}s"
        if vs:
            detail += (f" | Video: {vcodec or '?'} "
                       f"{vs.get('width','?')}x{vs.get('height','?')} "
                       f"{vs.get('pix_fmt','?')} @ {self._src_fps:.3f} fps")
        if as_:
            detail += (f" | Audio: {as_.get('codec_name','?')} "
                       f"{as_.get('sample_rate','?')} Hz")
        self.info_label.configure(text=detail)

        # ── Resolve-Diagnose ────────────────────────────────
        findings, rec, blocker = analyze_for_resolve(info)
        self._recommended = rec

        # h264/hevc unter Linux: Resolve-Gratisversion blockiert -> DNxHR HQ
        if IS_LINUX and vcodec in RESOLVE_BLOCKING_CODECS:
            self.resolve_hint.configure(text=RESOLVE_BLOCK_WARNING,
                                        text_color=YELLOW)
            if self.preset_name.get() != PRESET_DNXHR_HQ:
                self._switch_to_preset(PRESET_DNXHR_HQ)
                self._log_msg(
                    f"⚠ {vcodec.upper()} erkannt ({container}) – Preset "
                    f"automatisch auf „{PRESET_DNXHR_HQ}“ umgestellt.", "warn")
            self._recommended = self._recommended or PRESET_DNXHR_HQ
            self.status_var.set(RESOLVE_BLOCK_WARNING)
        elif rec and blocker:
            self.resolve_hint.configure(fg_color="transparent", text_color=RED,
                text=f"❌ Resolve importiert das so nicht. Empfehlung: {rec}  "
                     "→ Bereich „Resolve-Check“")
        elif rec:
            self.resolve_hint.configure(text_color=YELLOW,
                text=f"⚠ Für Resolve besser umwandeln. Empfehlung: {rec}  "
                     "→ Bereich „Resolve-Check“")
        else:
            self.resolve_hint.configure(text_color=GREEN,
                text="✅ Datei ist bereits Resolve-tauglich.")

    def _show_file_info(self):
        p = self.input_file.get()
        if os.path.isfile(p):
            info = get_file_info(p)
            messagebox.showinfo("Datei Information", json.dumps(info, indent=2)[:1000])

    def _on_mode_change(self):
        self._build_preset_panel()

    def _on_group_change(self):
        names = self._group_presets()
        if hasattr(self, "preset_menu"):
            self.preset_menu.configure(values=names)
        if names and self.preset_name.get() not in names:
            self.preset_name.set(names[0])
        self._on_preset_change()

    def _on_preset_change(self):
        p = PRESETS.get(self.preset_name.get(), {})
        if hasattr(self, "preset_desc"):
            vc = p.get("vcodec", "?")
            ac = p.get("acodec", "?")
            ct = p.get("format", "?")
            self.preset_desc.configure(
                text=f"{p.get('desc', '')}\n→ {vc} / {ac} in .{ct}")

    def _on_wm_toggle(self):
        state = "normal" if self.do_wm.get() else "disabled"
        self._set_state_recursive(self.wm_frame_inner, state)

    def _set_state_recursive(self, widget, state):
        for child in widget.winfo_children():
            try:
                child.configure(state=state)
            except Exception:
                pass
            self._set_state_recursive(child, state)

    def _calc_manual_hash(self):
        p = self.hash_file_var.get()
        if os.path.isfile(p):
            algo = self.hash_algo.get()
            h = compute_hash(p, algo)
            self.hash_result.delete("1.0", "end")
            self.hash_result.insert("1.0",
                f"Datei: {p}\nAlgorithmus: {algo}\nHash: {h}")

    def _cancel(self):
        if self._processing and self._proc:
            self._cancelled = True
            try:
                self._proc.terminate()
            except Exception:
                pass
            self.status_var.set("Verarbeitung wird abgebrochen...")

    def _open_output_dir(self):
        d = self.output_dir.get()
        if os.path.exists(d):
            subprocess.Popen(["xdg-open", d])

# ══════════════════════════════════════════════════════════
# MAIN ENTRY
# ══════════════════════════════════════════════════════════

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("green")
    try:
        from tkinterdnd2 import TkinterDnD, DND_FILES
        class CTkDnD(ctk.CTk, TkinterDnD.DnDWrapper):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.TkdndVersion = TkinterDnD._require(self)
        root = CTkDnD()
        dnd_enabled = True
    except Exception:
        root = ctk.CTk()
        dnd_enabled = False
    app = VideoOptimizerPro(root)
    if dnd_enabled:
        def _on_drop(event):
            raw = event.data.strip()
            if raw.startswith("{") and "}" in raw:
                p = raw[1:raw.index("}")]
            else:
                p = raw.split()[0]
            if p.startswith("file://"):
                import urllib.parse
                p = urllib.parse.unquote(p[7:])
            if os.path.isfile(p):
                app.input_file.set(os.path.abspath(p))
                app._on_input_change()
        root.drop_target_register(DND_FILES)
        root.dnd_bind("<<Drop>>", _on_drop)
    import sys
    if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
        app.input_file.set(os.path.abspath(sys.argv[1]))
        app._on_input_change()
    root.mainloop()
