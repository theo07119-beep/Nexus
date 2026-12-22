#!/bin/sh
set -e
cd "$(dirname "$0")/.."
python3 -m pip install pyinstaller pillow
python3 -m PyInstaller --noconfirm --onefile --windowed --name Nexus --paths src packaging/launcher.py
echo "Pronto: dist/Nexus.app"
