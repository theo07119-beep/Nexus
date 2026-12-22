py -m pip install pyinstaller pillow
py -m PyInstaller --noconfirm --onefile --windowed --name Nexus --paths src --hidden-import PIL.ImageTk packaging/launcher.py
Write-Host "Pronto: dist\Nexus.exe"
