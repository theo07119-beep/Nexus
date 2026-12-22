#!/bin/sh
set -e
python3 -m pip install pyinstaller pillow
pyinstaller --noconfirm --windowed --name Nexus --paths src src/nexus/__main__.py
