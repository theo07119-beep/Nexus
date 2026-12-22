@echo off
cd /d "%~dp0"
echo Instalando o Nexus no Windows...
py -m pip install .
echo Pronto! Abra com o comando: nexus
pause
