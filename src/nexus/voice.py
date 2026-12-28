"""Voz do Nexus: local, grátis, sem conta e sem chave.

Amostras das 4 vozes vão embutidas (voz_amostras.py) e tocam em qualquer
PC. Falar texto livre usa o Piper se ele estiver instalado neste PC
(modelos na pasta de dados ou no PATH); sem Piper, usa a voz do sistema
(spd-say/espeak-ng no Linux, say no Mac) com altura/ritmo da voz
escolhida. Sem nenhum motor, o Nexus mostra o texto e não finge falar.
Nenhum serviço pago ou 18+ é usado ou sugerido.
"""
import base64, os, shutil, subprocess, tempfile, threading
from pathlib import Path
from .config import data_dir

try:
    from .voz_amostras import AMOSTRAS, VOZES
except Exception:  # módulo de amostras ausente: aba continua honesta
    AMOSTRAS, VOZES = {}, [("faber", "Faber", "Padrão, jovem e leve")]

# altura/ritmo de cada voz pro motor do sistema (nunca grave/robótica)
_AJUSTE = {"faber": (62, 168), "cadu": (58, 162), "faber-leve": (70, 172),
           "cadu-calmo": (58, 148)}


def _tocar_arquivo(caminho):
    for cmd in (["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet"],
                ["paplay"], ["aplay", "-q"], ["afplay"]):
        if shutil.which(cmd[0]):
            subprocess.Popen(cmd + [str(caminho)],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
    if os.name == "nt":
        try:
            import winsound
            winsound.PlaySound(str(caminho), winsound.SND_FILENAME | winsound.SND_ASYNC)
            return True
        except Exception:
            return False
    return False


def ouvir_amostra(voz_id):
    """Toca a amostra embutida da voz. Retorna (ok, mensagem)."""
    dados = AMOSTRAS.get(voz_id)
    if not dados:
        return False, "Amostra desta voz não veio neste pacote."
    destino = data_dir() / f"amostra-{voz_id}.ogg"
    try:
        destino.write_bytes(base64.b64decode(dados))
    except Exception:
        return False, "Não consegui preparar a amostra."
    if _tocar_arquivo(destino):
        return True, "Tocando a amostra…"
    return False, "Sem tocador de áudio neste PC (ffplay/paplay/aplay)."


def _piper_modelo(voz_id):
    base = "cadu" if voz_id.startswith("cadu") else "faber"
    for pasta in (data_dir() / "vozes", Path.home() / ".local/share/nexus/vozes"):
        modelo = pasta / f"pt_BR-{base}-medium.onnx"
        if modelo.exists():
            return modelo
    return None


def falar(texto, voz_id="faber"):
    """Fala o texto com a voz escolhida, em segundo plano.
    Retorna (ok, como) — honesto quando não há motor de voz no PC."""
    texto = (texto or "").strip()
    if not texto:
        return False, "nada pra falar"
    altura, ritmo = _AJUSTE.get(voz_id, (62, 168))

    def run():
        piper, modelo = shutil.which("piper"), _piper_modelo(voz_id)
        if piper and modelo:
            saida = Path(tempfile.gettempdir()) / "nexus-fala.wav"
            try:
                subprocess.run([piper, "--model", str(modelo), "--output_file", str(saida)],
                               input=texto.encode(), timeout=60,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                _tocar_arquivo(saida)
                return
            except Exception:
                pass
        for cmd in (["spd-say", "-l", "pt-BR", "-p", str(altura - 50), "-r", str(ritmo - 170)],
                    ["espeak-ng", "-v", "pt-br", "-p", str(altura), "-s", str(ritmo)],
                    ["espeak", "-v", "pt-br", "-p", str(altura), "-s", str(ritmo)],
                    ["say", "-v", "Luciana", "-r", str(ritmo)]):
            if shutil.which(cmd[0]):
                subprocess.Popen(cmd + [texto], stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL)
                return

    if shutil.which("piper") and _piper_modelo(voz_id):
        threading.Thread(target=run, daemon=True).start()
        return True, "voz local (Piper)"
    if any(shutil.which(c) for c in ("spd-say", "espeak-ng", "espeak", "say")):
        threading.Thread(target=run, daemon=True).start()
        return True, "voz do sistema, no tom escolhido"
    return False, "sem motor de voz neste PC — amostras tocam, texto livre não"


def status():
    """Wake word real precisa de motor de reconhecimento local."""
    try:
        import speech_recognition  # noqa
        return True, "Reconhecimento de voz disponível."
    except Exception:
        return False, ("Sem motor de reconhecimento local neste PC, o Nexus não "
                       "finge ouvir “Nexus” de janela fechada: ele fica acordado "
                       "em segundo plano e abre no atalho Ctrl+Alt+N ou no ícone.")
