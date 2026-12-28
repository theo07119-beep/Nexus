#!/bin/sh
# Instalador de dois cliques do Nexus (Linux): copia o app, cria o
# ícone no menu de aplicativos, deixa acordado em segundo plano
# (autostart + atalho Ctrl+Alt+N) e abre o Nexus. Sem comando nenhum.
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.local/share/nexus"
ICONES="$HOME/.local/share/icons"
mkdir -p "$DEST" "$HOME/.local/share/applications" "$ICONES/hicolor/512x512/apps" \
         "$HOME/.config/autostart"
cp "$DIR/Nexus" "$DEST/Nexus"
chmod +x "$DEST/Nexus"
if [ -f "$DIR/nexus.png" ]; then
  cp "$DIR/nexus.png" "$ICONES/nexus.png"
  cp "$DIR/nexus.png" "$ICONES/hicolor/512x512/apps/nexus.png"
fi
cat > "$HOME/.local/share/applications/nexus.desktop" <<DESK
[Desktop Entry]
Type=Application
Name=Nexus
Comment=Presença que escuta, só responde a você
Exec=$DEST/Nexus
Icon=$ICONES/nexus.png
Terminal=false
Categories=Utility;
StartupWMClass=Nexus
DESK
chmod +x "$HOME/.local/share/applications/nexus.desktop"
# acordado em segundo plano desde que o PC liga
cat > "$HOME/.config/autostart/nexus.desktop" <<DESK
[Desktop Entry]
Type=Application
Name=Nexus
Comment=Presença que escuta, só responde a você
Exec=$DEST/Nexus --servico
Icon=$ICONES/nexus.png
Terminal=false
X-GNOME-Autostart-enabled=true
DESK
# atalho Ctrl+Alt+N pra acordar (GNOME; se não for GNOME, ignora)
if command -v gsettings >/dev/null 2>&1; then
  BASE="org.gnome.settings-daemon.plugins.media-keys"
  CAM="/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/nexus/"
  gsettings set "$BASE" custom-keybindings "['$CAM']" 2>/dev/null || true
  gsettings set "$BASE.custom-keybinding:$CAM" name "Acordar o Nexus" 2>/dev/null || true
  gsettings set "$BASE.custom-keybinding:$CAM" command "$DEST/Nexus --acordar" 2>/dev/null || true
  gsettings set "$BASE.custom-keybinding:$CAM" binding "<Control><Alt>n" 2>/dev/null || true
fi
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$HOME/.local/share/applications" || true
command -v gtk-update-icon-cache >/dev/null 2>&1 && gtk-update-icon-cache -f "$ICONES/hicolor" >/dev/null 2>&1 || true
nohup "$DEST/Nexus" >/dev/null 2>&1 &
