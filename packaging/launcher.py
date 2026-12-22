"""Entrada do app empacotado (PyInstaller).

Nao usar src/nexus/__main__.py direto no PyInstaller: ele roda como script
solto e os imports relativos (from .render import ...) quebram com
"attempted relative import with no known parent package" -- o app fechava
sem abrir nada no Linux. Este launcher importa o pacote do jeito certo.
"""
import sys, traceback
from pathlib import Path
from nexus.__main__ import main
if __name__ == "__main__":
    try:
        main()
    except Exception:
        erro = traceback.format_exc()
        print(erro, file=sys.stderr)
        try:
            Path.home().joinpath("nexus-erro.txt").write_text(erro, encoding="utf-8")
        except Exception:
            pass
        raise SystemExit(1)
