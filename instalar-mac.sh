#!/bin/sh
set -e
cd "$(dirname "$0")"
echo "Instalando o Nexus no Mac..."
python3 -m pip install .
echo "Pronto! Abra com o comando: nexus"
