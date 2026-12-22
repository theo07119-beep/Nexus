#!/bin/sh
set -e
cd "$(dirname "$0")/.."
python3 -m pip install pyinstaller pillow
python3 -m PyInstaller --noconfirm --onefile --name Nexus --paths src --hidden-import PIL.ImageTk packaging/launcher.py
echo "Pronto: dist/Nexus (arquivo unico, dois cliques ou ./dist/Nexus)"
