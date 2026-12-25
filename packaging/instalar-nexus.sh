#!/bin/sh
# Instalador de dois cliques do Nexus (Linux): copia o app, cria o
# icone no menu de aplicativos e abre o Nexus. Sem comando nenhum.
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.local/share/nexus"
mkdir -p "$DEST" "$HOME/.local/share/applications" "$HOME/.local/share/icons"
cp "$DIR/Nexus" "$DEST/Nexus"
chmod +x "$DEST/Nexus"
[ -f "$DIR/nexus.png" ] && cp "$DIR/nexus.png" "$HOME/.local/share/icons/nexus.png"
cat > "$HOME/.local/share/applications/nexus.desktop" <<DESK
[Desktop Entry]
Type=Application
Name=Nexus
Comment=Presença que escuta, só responde a você
Exec=$DEST/Nexus
Icon=$HOME/.local/share/icons/nexus.png
Terminal=false
Categories=Utility;
DESK
chmod +x "$HOME/.local/share/applications/nexus.desktop"
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$HOME/.local/share/applications" || true
nohup "$DEST/Nexus" >/dev/null 2>&1 &
