#!/usr/bin/env bash
# ============================================================
# PROJEKT:      TUXPLAYER Dolphin Service Menu Installer
# AUTOR:        Heiko Schäfer
# ARTIST:       TUXPLAYER
# VERSION:      1.0.0
# BESCHREIBUNG: Installiert das TUXPLAYER Optimizer Dolphin-Menü
#               und das Haupt-Script an die richtige Position
# WEBSITE:      https://tuxhs.de
# ============================================================

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

SCRIPT_TARGET="$HOME/scripts/tools/video/video_audio_optimizer.py"
DESKTOP_DIR="$HOME/.local/share/kio/servicemenus"
DESKTOP_FILE="$DESKTOP_DIR/tuxplayer-optimizer.desktop"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo -e "${GREEN}╔══════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║  TUXPLAYER Dolphin Service Menu Installer ║${NC}"
echo -e "${GREEN}╚══════════════════════════════════════════╝${NC}"
echo ""

# 1. Script-Ziel erstellen
echo -e "${YELLOW}[1/4] Kopiere Haupt-Script nach $SCRIPT_TARGET${NC}"
mkdir -p "$(dirname "$SCRIPT_TARGET")"
cp "$SCRIPT_DIR/video_audio_optimizer.py" "$SCRIPT_TARGET"
chmod +x "$SCRIPT_TARGET"
echo -e "${GREEN}      ✅ Script installiert${NC}"

# 2. Desktop-Verzeichnis
echo -e "${YELLOW}[2/4] Erstelle Service-Menu Verzeichnis: $DESKTOP_DIR${NC}"
mkdir -p "$DESKTOP_DIR"
echo -e "${GREEN}      ✅ Verzeichnis erstellt${NC}"

# 3. .desktop Datei anpassen und kopieren
echo -e "${YELLOW}[3/4] Installiere Dolphin Service Menu${NC}"
sed "s|/home/heiko/scripts/tools/video/video_audio_optimizer.py|$SCRIPT_TARGET|g" \
    "$SCRIPT_DIR/tuxplayer-optimizer.desktop" > "$DESKTOP_FILE"
chmod +x "$DESKTOP_FILE"
echo -e "${GREEN}      ✅ $DESKTOP_FILE installiert${NC}"

# 4. Abhängigkeiten prüfen
echo -e "${YELLOW}[4/4] Prüfe Abhängigkeiten${NC}"

MISSING=()
command -v ffmpeg  &>/dev/null || MISSING+=("ffmpeg")
command -v ffprobe &>/dev/null || MISSING+=("ffprobe")
command -v python3 &>/dev/null || MISSING+=("python3")
command -v xclip   &>/dev/null || MISSING+=("xclip (für Hash-Kopierfunktion)")

python3 -c "import tkinter" 2>/dev/null || MISSING+=("python3-tk")
python3 -c "from PIL import Image" 2>/dev/null && \
    echo -e "${GREEN}      ✅ Pillow verfügbar (Wasserzeichen-Vorschau aktiv)${NC}" || \
    echo -e "${YELLOW}      ⚠  Pillow nicht installiert – Vorschau deaktiviert${NC}"
    echo -e "         → pip install pillow --break-system-packages"

if [ ${#MISSING[@]} -eq 0 ]; then
    echo -e "${GREEN}      ✅ Alle Abhängigkeiten vorhanden${NC}"
else
    echo -e "${RED}      ❌ Fehlende Pakete: ${MISSING[*]}${NC}"
    echo -e "         → sudo pacman -S ${MISSING[*]}"
fi

# 5. Dolphin Cache leeren
echo ""
echo -e "${YELLOW}Leere KDE Service-Cache…${NC}"
if command -v kbuildsycoca6 &>/dev/null; then
    kbuildsycoca6 --noincremental 2>/dev/null && \
        echo -e "${GREEN}✅ kbuildsycoca6 OK${NC}"
elif command -v kbuildsycoca5 &>/dev/null; then
    kbuildsycoca5 --noincremental 2>/dev/null && \
        echo -e "${GREEN}✅ kbuildsycoca5 OK${NC}"
else
    echo -e "${YELLOW}⚠  kbuildsycoca nicht gefunden – starte Dolphin manuell neu${NC}"
fi

echo ""
echo -e "${GREEN}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║  Installation abgeschlossen!                              ║${NC}"
echo -e "${GREEN}║                                                           ║${NC}"
echo -e "${GREEN}║  Starte Dolphin neu (oder drücke F5) um das Menü         ║${NC}"
echo -e "${GREEN}║  im Rechtsklick-Kontextmenü zu sehen:                    ║${NC}"
echo -e "${GREEN}║                                                           ║${NC}"
echo -e "${GREEN}║  🎬 TUXPLAYER Optimizer                                   ║${NC}"
echo -e "${GREEN}║     → In TUXPLAYER Optimizer öffnen                      ║${NC}"
echo -e "${GREEN}║     → Audio schnell extrahieren (MP3 320k)               ║${NC}"
echo -e "${GREEN}║     → SHA-256 Hash berechnen                             ║${NC}"
echo -e "${GREEN}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "KDE Store (Service Menus):  ${YELLOW}https://store.kde.org/browse?cat=102${NC}"
echo ""
