# 🎬 TUXPLAYER Video Audio Optimizer Pro

[![Version](https://img.shields.io/badge/Version-4.2.2-00ff00?style=flat-square&logo=linux)](https://tuxhs.de)
[![License](https://img.shields.io/badge/Lizenz-Proprietary-red?style=flat-square)](https://tuxhs.de)
[![Platform](https://img.shields.io/badge/Platform-Linux-blue?style=flat-square&logo=linux)](https://tuxhs.de)
[![Python](https://img.shields.io/badge/Python-3.10+-yellow?style=flat-square&logo=python)](https://python.org)
[![GUI](https://img.shields.io/badge/GUI-CustomTkinter-00aaff?style=flat-square)](https://github.com/TomSchimansky/CustomTkinter)
[![Author](https://img.shields.io/badge/Artist-TUXPLAYER-00ff00?style=flat-square)](https://tuxhs.de)

> Profi Video/Audio Optimierer mit Wasserzeichen, Plattform-Presets,
> Schnitt-Codecs für DaVinci Resolve, Hash-Verifikation, Rotation,
> Audio-Extraktion und KDE Dolphin-Integration.
> **Entwickelt von Heiko Schäfer | TUXPLAYER | https://tuxhs.de**

---

## ✨ Features

| Feature | Beschreibung |
|---|---|
| 🎬 **Schnitt-Codecs** | ProRes 422 (Proxy/LT/Standard/HQ), ProRes 4444 + XQ, DNxHR LB/SQ/HQ/HQX/444, DNxHD Legacy – alle als MOV mit PCM-Ton |
| 🎞 **Resolve-Check** | Prüft per ffprobe, warum DaVinci Resolve eine Datei ablehnt, und schlägt das passende Preset vor |
| 📡 **Plattform-Presets** | Linux Allround MP4, YouTube HD/4K, TikTok 9:16, Instagram Reels/Post, Web WebM, Mobil H.265 |
| 🗄 **Lossless / Archiv** | FFV1 (MKV), UT Video (MOV), QuickTime RLE, Stream-Copy-Archiv |
| ⚡ **Rewrap & Audio-Fix** | Container tauschen oder nur die Tonspur nach PCM wandeln – ohne das Bild neu zu rechnen |
| 🎵 **Audio-Export** | MP3, FLAC, OGG, WAV (16/24 Bit), AAC, OPUS mit wählbarem Preset |
| 🔊 **Audio-Extraktion** | Audio direkt aus Video extrahieren |
| 💧 **Wasserzeichen** | PNG-Logo einbetten, Position/Deckkraft/Größe frei wählbar + Live-Vorschau |
| 🔐 **Hash-Verifikation** | SHA-256, SHA-512, MD5, SHA-1, BLAKE2b – automatisch nach Export |
| 🔄 **Rotation** | 90°/180° Drehung, horizontale/vertikale Spiegelung |
| 🎯 **VFR → CFR** | Variable Framerate von Handy/Screencast auf konstant zwingen |
| ⚖ **Qualitäts-Gewichtung** | Schnell / Ausgewogen / Beste Qualität |
| 📊 **Fortschritt in Prozent** | Echter Balken statt Endlos-Animation, inklusive Encoding-Speed |
| 📋 **Protokoll** | Farbcodiertes Verarbeitungs-Log mit vollem FFmpeg-Befehl, speicherbar |
| ✂️ **Trimmen & Mehrteil-Schnitt** | Integrierter mpv-Player, Start/Ende-Marker, „Bereich rausschneiden“ (Mittelteile entfernen) & verlustfreier Blitz-Schnitt (`-c copy`) |

| 🖱 **Drag & Drop & KDialog** | Dateien direkt aus Dolphin ins Fenster ziehen oder über den nativen KDE-Dateidialog auswählen |
| 🐬 **Dolphin Integration** | KDE Service Menu: Rechtsklick → direkt öffnen, Audio extrahieren, Hash berechnen |
| 🎨 **TUXPLAYER Dark Theme** | CustomTkinter-Oberfläche mit abgerundeten Elementen, animiertes Logo, grünes Dark UI |

---

## 🎞 Warum importiert DaVinci Resolve meine Videos nicht?

Das ist kein Fehler der Datei, sondern eine Lizenzfrage: **die kostenlose
DaVinci Resolve Version unter Linux bringt keinen H.264/H.265-Decoder und
keinen AAC-Decoder mit.** Eine normale Handy- oder YouTube-MP4 besteht aber
genau daraus. Resolve zeigt solche Dateien dann gar nicht erst im Media Pool
an, oder sie landen dort schwarz bzw. stumm.

Die Lösung ist kein Trick, sondern das, was in der Film-Branche ohnehin
Standard ist: vor dem Schnitt in einen **Schnitt-Codec** wandeln.

| Schritt | Was tun |
|---|---|
| 1 | Datei im Reiter **Eingabe & Ausgabe** wählen |
| 2 | Reiter **Resolve-Check** → `🔍 Eingabe-Datei prüfen` |
| 3 | `✅ Empfehlung übernehmen` drücken |
| 4 | `▶ Verarbeitung starten` |

Erkennt das Programm beim Laden einen **h264- oder hevc-Codec unter Linux**,
stellt es das Preset von sich aus auf **DNxHR HQ** um und schreibt eine gelbe
Warnung ins Fenster. Du musst also im Normalfall gar nichts auswählen.

### ⚠ Hinweis für DaVinci Resolve Studio

Alles oben Beschriebene gilt für die **kostenlose** Version. **Resolve Studio
bringt die Decoder für H.264, H.265 und AAC mit** — dort lassen sich normale
MP4-Dateien direkt importieren, eine Umwandlung ist nicht nötig.

Der Resolve-Check unterscheidet das derzeit **nicht**: er bewertet H.264,
H.265 und AAC immer als Blocker und empfiehlt die Umwandlung. Als
Studio-Nutzer kannst du diese Meldung übergehen, wenn an der Datei sonst
nichts auszusetzen ist — eine Wandlung nach ProRes oder DNxHR kostet dich
dann nur Rechenzeit und ein Vielfaches an Speicherplatz, ohne etwas zu
verbessern.

Sinnvoll bleibt der Schnitt-Codec auch für Studio in zwei Fällen: bei
**variabler Bildrate** (VFR), die Resolve beim Schnitt aus dem Takt bringt,
und wenn die Wiedergabe trotz Decoder **ruckelt** — Langzeit-GOP-Material
wie H.264 ist zum Schneiden deutlich rechenintensiver als ProRes oder DNxHR.

### Welcher Schnitt-Codec ist der richtige?

| Preset | Codec | Wann |
|---|---|---|
| **DNxHR HQ (MOV)** ★ | dnxhd / PCM 24 Bit | Standard-Empfehlung, 8 Bit 4:2:2 |
| **ProRes 422 HQ (MOV)** ★ | prores_ks / PCM 24 Bit | Gleichwertig, 10 Bit, wenn du ProRes gewohnt bist |
| ProRes 422 Proxy / LT | prores_ks / PCM 16 Bit | Lange Projekte, schwacher Rechner |
| DNxHR LB / SQ | dnxhd / PCM 16 Bit | Proxy-Schnitt, kleine Dateien |
| DNxHR HQX / 444 | dnxhd / PCM 24 Bit | 10 Bit, Color-Grading, HDR |
| ProRes 4444 / 4444 XQ | prores_ks / PCM 24 Bit | Alpha-Kanal (Grafik, Keying) |
| DNxHD 1080p25 120/185 | dnxhd / PCM | Altes Avid-Format, fest 1920×1080 @ 25 fps |
| **Audio-Fix** | copy / PCM 16 Bit | Bild ist in Ordnung, nur der AAC-Ton stört – blitzschnell |
| **Rewrap nach MOV** | copy / copy | Nur der Container stimmt nicht – kein Neukodieren |

> **Hinweis zur Dateigröße:** Schnitt-Codecs sind absichtlich groß. Aus 200 KB
> MP4 werden schnell 5 MB MOV. Das ist gewollt – diese Formate sind auf
> schnelles Springen in der Timeline optimiert, nicht auf kleine Dateien.
> Für die Veröffentlichung danach wieder ein MP4-Preset nehmen.

---

## 📋 Voraussetzungen

```bash
# CachyOS / Arch Linux
sudo pacman -S ffmpeg python3 tk xclip mpv kdialog

# CustomTkinter (Pflicht – die gesamte Oberfläche baut darauf auf)
pip install --user --break-system-packages customtkinter

# Drag & Drop & Vorschau (empfohlen – für Dolphin Drag & Drop und Bildvorschau)
pip install --user --break-system-packages tkinterdnd2 pillow
```

**Prüfen:**
```bash
ffmpeg -version && python3 -c "import customtkinter, tkinter; print('GUI OK')"
```

Ob dein FFmpeg alle nötigen Encoder mitbringt, beantwortet das Programm
selbst: Reiter **Resolve-Check** → `🧪 Encoder-Verfügbarkeit testen`.
Gebraucht werden `prores_ks`, `dnxhd`, `libx264`, `libx265`, `libvpx-vp9`,
`ffv1`, `utvideo`, `qtrle`, `pcm_s16le`, `pcm_s24le`, `aac`, `libmp3lame`.

---

## 🚀 Installation

```bash
# 1. Repository klonen
git clone https://github.com/Tuxplayers/video-audio-optimizer.git
cd video-audio-optimizer

# 2. Script ausführbar machen
chmod +x video_audio_optimizer.py

# 3. Starten
python3 video_audio_optimizer.py

# Direkt mit Datei starten (nutzt auch das Dolphin-Menü)
python3 video_audio_optimizer.py /pfad/zum/video.mp4

# 4. Optional: Dolphin Service Menu installieren
chmod +x install_dolphin_menu.sh
./install_dolphin_menu.sh
```

---

## 🐬 Dolphin Service Menu

Nach `install_dolphin_menu.sh` erscheint im Rechtsklick auf Video/Audio-Dateien:

```
Aktionen
  ├── 🔐 TUXPLAYER SHA-256 Hash
  ├── 🎵 TUXPLAYER Audio → MP3 320k
  └── 🎬 TUXPLAYER Optimizer öffnen
```

**Manuell:**
```bash
mkdir -p ~/.local/share/kio/servicemenus
cp tuxplayer-optimizer.desktop ~/.local/share/kio/servicemenus/
kbuildsycoca6 --noincremental
```

---

## 🎚 Presets im Überblick

Die Presets sind in drei Kategorien sortiert. Oben im Fenster erst die
**Kategorie** wählen, darunter das **Preset**.

### 🎬 Schnittprogramm (DaVinci Resolve)

Alles MOV mit PCM-Ton bei 48 kHz – siehe Tabelle weiter oben.

### 📡 Plattform / Social Media

| Preset | Auflösung | Format | Ziel |
|---|---|---|---|
| **Linux Allround** | Original | MP4 H.264 / AAC | Universal: VLC, mpv, Kdenlive, Browser, TV, Handy |
| YouTube HD | 1920×1080 | MP4 H.264 | YouTube Upload |
| YouTube 4K | 3840×2160 | MP4 H.264 | YouTube 4K |
| TikTok 9:16 | 1080×1920 | MP4 H.264 | TikTok / Reels / Shorts |
| Instagram Reels | 1080×1920 | MP4 H.264 | Instagram Reels |
| Instagram Post | 1080×1080 | MP4 H.264 | Instagram Quadrat |
| Web Optimiert | 1280×720 | WebM VP9 | Webseite |
| Mobil Kompakt | 1280×720 | MP4 H.265 | Smartphone |
| Benutzerdefiniert | frei | MP4 | Eigene Werte |

> **Linux Allround** nutzt `-c:v libx264 -pix_fmt yuv420p -c:a aac` mit CRF 20,
> Profil High@4.1 und `+faststart`. Das läuft erfahrungsgemäß überall –
> **mit der einen bekannten Ausnahme: der Resolve-Gratisversion.**

### 🗄 Lossless / Archiv

| Preset | Codec | Zweck |
|---|---|---|
| FFV1 Lossless | ffv1 (MKV) | Verlustfreie Archivierung, Archiv-Standard |
| UT Video Lossless | utvideo (MOV) | Verlustfrei und schnell, Resolve liest es |
| QuickTime RLE | qtrle (MOV) | Grafiken, Screencasts |
| Archiv MKV | copy | Stream-Copy ohne Neukodierung |

---

## 🔐 Hash-Verifikation

Ist **„Hash automatisch nach Export berechnen"** aktiv, erscheint der Hash
nach dem Export im Reiter **Protokoll**:

```
🔐 HASH (SHA-256): c785f055...ca92d29
```

Über `💾 Protokoll speichern` landet er zusammen mit dem kompletten
FFmpeg-Befehl in einer Textdatei. Im Reiter **Hash** lässt sich außerdem
jede beliebige Datei von Hand prüfen.

**Empfehlungen:**
- **YouTube / GitHub Releases** → SHA-256
- **Archiv / Langzeit** → SHA-512 oder BLAKE2b
- **Duplikat-Check** → MD5

---

## 📁 Projektstruktur

```
video-audio-optimizer/
├── video_audio_optimizer.py     # Haupt-Applikation
├── install_dolphin_menu.sh      # Dolphin Service Menu Installer
├── tuxplayer-optimizer.desktop  # KDE Service Menu Datei
├── tuxvid_dolphin.sh            # Dolphin-Aufruf
├── tuxvid_launch.sh             # Starter
└── Readme.md                    # Diese Datei
```

---

## 📋 Changelog

### v4.2.2 — 28.12.2026

**Neuer Reiter „Trimmen / Schnitt“ mit Mehrteil-Schnittliste**
Videos lassen sich jetzt direkt im Tool zuschneiden — wahlweise über einen einzelnen
Start/Ende-Bereich (`In / Out`) oder über eine sichtbare Schnittliste für mehrere
Segmente. Über `➕ Teil behalten` werden gewünschte Abschnitte gesammelt, über
`✂️ Bereich rausschneiden` lassen sich unerwünschte Stellen mitten im Video
entfernen (Intervall-Teilung). FFmpeg fügt die verbleibenden Teile anschließend
nahtlos zusammen (`concat`) und wendet optional direkt das gewählte Ziel-Preset
sowie das Wasserzeichen an. Für reine Zuschnitte ohne Neukodierung steht ein
verlustfreier Blitz-Schnitt (`-c copy`) bereit.

**Integrierter mpv-Audio/Bild-Player mit Marker-Steuerung**
Im Schnitt-Tab läuft die Vorschau direkt im Programmfenster (Wayland-kompatibel
ohne externes Zweitfenster): `mpv` übernimmt Ton und exakte Zeitposition über
IPC-Socket, während das Vorschaufenster das aktuelle Bild mitführt. Über `⏪ -1s`,
`+1s ⏩` sowie `📍 Start hier setzen` und `📍 Ende hier setzen` lassen sich
Schnittpunkte während der Wiedergabe setzen.

**KDE-Integration, Drag & Drop und kompaktes UI-Layout**
- **Drag & Drop (`tkinterdnd2`):** Video- und Audiodateien können direkt aus
  Dolphin auf das Programmfenster gezogen werden.
- **Nativer KDE-Dateidialog (`kdialog`):** Ersetzt beim Durchsuchen das schlichte
  Standard-Tkinter-Fenster durch den gewohnten KDE-Dialog.
- **Kompakteres Haupt-Layout:** Die drei Haupt-Buttons (`Start`, `Abbrechen`,
  `Ausgabe öffnen`) sitzen jetzt dauerhaft erreichbar in einer Reihe oben im
  Header; `Rotation` ist neben die benutzerdefinierten Werte gewandert, wodurch
  der Haupt-Tab komplett ohne Scrollbalken auskommt.

### v4.0.0 — 26.10.2026

**Oberfläche komplett auf CustomTkinter umgestellt**
Statt der eckigen Standard-Tkinter-Widgets jetzt abgerundete `CTkButton`,
`CTkEntry`, `CTkOptionMenu`, `CTkSlider`, `CTkTextbox` und ein `CTkTabview`
anstelle des alten `ttk.Notebook`. Das TUXPLAYER-Dark-Theme (Schwarz/Grün)
und das animierte TX-Logo sind unverändert geblieben – es sieht aus wie
vorher, nur moderner. Dialoge (Datei öffnen, Fehlermeldungen) bleiben
bewusst bei Standard-Tkinter, dafür hat CustomTkinter keinen Ersatz.

**Neues Preset „Linux Allround: MP4 (H.264 / High-Compatibility)"**
Ein Preset, das nichts kaputt macht: H.264 in yuv420p mit AAC-Ton. Läuft in
jedem Linux-Player und jedem Schnitt-Tool – außer in der Resolve-Gratisversion,
und genau dafür gibt es die Schnitt-Codecs unten.

**Automatische Codec-Erkennung beim Laden**
`_on_input_change` liest den Video-Codec jetzt per ffprobe aus. Ist es h264
oder hevc und läuft das Ganze unter Linux, erscheint eine gelbe Warnung
(„Warnung: Dieser Codec blockiert in DaVinci Resolve (Gratis). DNxHR HQ
empfohlen!") und das Preset stellt sich selbst auf DNxHR HQ um. Grund: genau
diese Kombination ist der häufigste Fall, in dem Resolve eine Datei stumm
verschluckt – und man sieht dem Dateinamen nicht an, was drinsteckt.

**Eigenes Erfolgs-Fenster mit kopierbarem Pfad**
Nach dem Export kommt kein Standard-Meldungsfenster mehr, sondern ein
eigenes `CTkToplevel`: Überschrift „Datei erfolgreich optimiert:",
darunter der Pfad in einem schreibgeschützten Feld, dazu die Knöpfe
`📋 Pfad kopieren` und `OK`. Der Pfad ist beim Öffnen bereits komplett
markiert, Strg+C reicht also. Grund: in der alten Messagebox stand der
Pfad als toter Text – wer die Datei danach in Resolve, ins Terminal oder
in einen Upload ziehen wollte, musste ihn abtippen.

**Versionsnummer kommt aus dem Header**
Die Konstante `VERSION` liest die Nummer aus dem Rhodium-Header der eigenen
Datei. Weil `gitsave` über `tuxhead.py` nur die Kopfzeile hochzählt, lief
eine fest eingetragene Nummer im Code sonst ab dem ersten Commit auseinander.

### v3.1.0 — 26.10.2026

**Schnitt-Codecs für DaVinci Resolve ergänzt**
ProRes 422 in vier Stufen, ProRes 4444 und 4444 XQ mit Alpha, DNxHR in fünf
Stufen plus altes DNxHD – alle als MOV mit PCM-Ton bei 48 kHz, weil Resolve
komprimierten Ton genauso wenig mag wie komprimiertes Bild.

**Neuer Reiter „Resolve-Check"**
Analysiert die Datei per ffprobe und sagt im Klartext, woran es scheitert:
Codec, Container, Pixelformat, Samplerate, variable Framerate,
Rotations-Metadaten. Dazu ein Knopf, der das empfohlene Preset direkt setzt,
und einer, der prüft, ob das installierte FFmpeg alle Encoder mitbringt.

**Weitere Formate**
Lossless-Gruppe (FFV1, UT Video, QuickTime RLE) sowie zwei schnelle Helfer:
„Rewrap nach MOV" tauscht nur den Container, „Audio-Fix" rechnet nur den Ton
nach PCM und lässt das Bild unangetastet – beides in Sekunden statt Minuten.

**Technische Korrekturen unter der Haube**
- FFmpeg wird ohne Shell aufgerufen (Argument-Liste). Dateinamen mit
  Leerzeichen, Anführungszeichen oder `$` können nichts mehr zerschießen.
- `-preset` wird nur noch an Encoder geschickt, die das kennen (x264/x265).
  ProRes, DNxHR und FFV1 kennen es nicht.
- Fortschrittsbalken zeigt echte Prozent (über `-progress`) statt einer
  Endlos-Animation, dazu die Encoding-Geschwindigkeit.
- `Abbrechen` beendet nur den eigenen FFmpeg-Prozess. Vorher lief dort ein
  `killall ffmpeg` – das hätte auch fremde Encodings mitgerissen.
- Stream-Copy-Presets sagen jetzt Bescheid, wenn Rotation oder Wasserzeichen
  gewählt sind. Beides ist ohne Neukodieren technisch unmöglich.
- `-movflags +faststart` für alle MP4-Presets (Video startet im Browser,
  bevor es vollständig geladen ist).

### v3.0.x — 09.04.2026
- Wasserzeichen-Vorschau, Hash-Auswahl, Plattform-Presets
- Dynamisches Logo, Audio-Extraktion, Rotation, Qualitäts-Gewichtung
- Dolphin Service Menu Support

---

## 🛠 Entwicklung

Entwickelt nach dem **Rhodium Standard (Rh)** – TUXPLAYER Coding Conventions.

```
PROJEKT / AUTOR / ARTIST / VERSION / BESCHREIBUNG / STATUS
DEPENDENCIES / KONTAKT / WEBSITE / GITHUB / LIZENZ / CHANGELOG
```

```bash
# Änderungen committen
gitsave

# Zum Live-Server deployen (wenn eingerichtet)
# git push origin main
```

---

## 📜 Lizenz

**Proprietary – TUXPLAYER Commercial License**
© 2026 Heiko Schäfer | TUXPLAYER | https://tuxhs.de
Alle Rechte vorbehalten. Keine Weiterverbreitung ohne schriftliche Genehmigung.

---

## 🤘 Kontakt

| | |
|---|---|
| 🌐 Website | https://tuxhs.de |
| 🐙 GitHub | https://github.com/Tuxplayers |
| 📧 E-Mail | info@tuxhs.de |
| 🎸 Artist | TUXPLAYER – Heavy Metal & Linux |
