"""Atualização pelo próprio Nexus (1.0.12).

Verifica a Release mais nova no GitHub, baixa o pacote do sistema,
instala por cima do programa e reabre — preservando e-mail, memória,
chave, voz e tema, que vivem na pasta de dados, fora do programa.
"""
import json, os, shutil, subprocess, sys, tarfile, tempfile, urllib.request, zipfile
from pathlib import Path

VERSAO = "1.0.12"
URL = "https://api.github.com/repos/theo07119-beep/Nexus/releases/latest"
_ASSET = {"win32": "Nexus-Windows.zip", "darwin": "Nexus-Mac.zip"}


def _asset_nome():
    return _ASSET.get(sys.platform, "Nexus-Linux.tar.gz")


def _versao_maior(nova, atual=VERSAO):
    def partes(v):
        return tuple(int(x) if x.isdigit() else 0 for x in str(v).split("."))
    return partes(nova) > partes(atual)


def verificar(url=URL):
    """(tem_nova, mensagem, info) — info traz versão e link do pacote."""
    try:
        req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                                   "User-Agent": "Nexus"})
        with urllib.request.urlopen(req, timeout=12) as r:
            d = json.loads(r.read())
        nova = str(d.get("tag_name", "")).lstrip("v")
        if nova and _versao_maior(nova):
            nome = _asset_nome()
            link = next((a.get("browser_download_url") for a in d.get("assets", [])
                         if a.get("name") == nome), None)
            if not link:
                return False, f"Versão {nova} saiu, mas o pacote deste sistema ainda não.", {}
            return True, f"Versão {nova} disponível. Toque em Atualizar agora.", \
                {"versao": nova, "link": link, "nome": nome}
        return False, f"Você já está na versão mais nova ({VERSAO}).", {}
    except Exception:
        return False, "Não consegui verificar agora (sem internet ou sem release ainda).", {}


def baixar(info, progresso=None):
    """Baixa o pacote pra uma pasta temporária. progresso(fração 0-1)."""
    destino = Path(tempfile.mkdtemp(prefix="nexus-update-")) / info["nome"]
    req = urllib.request.Request(info["link"], headers={"User-Agent": "Nexus"})
    with urllib.request.urlopen(req, timeout=60) as r, open(destino, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        lido = 0
        while True:
            bloco = r.read(1 << 16)
            if not bloco:
                break
            f.write(bloco); lido += len(bloco)
            if progresso and total:
                progresso(lido / total)
    return destino


def instalar_e_reabrir(pacote):
    """Instala por cima e reabre o Nexus atualizado. Dados ficam intactos
    (pasta de dados separada). Retorna (ok, mensagem); se ok, o chamador
    deve fechar esta janela — o novo processo já subiu."""
    pasta = Path(tempfile.mkdtemp(prefix="nexus-novo-"))
    try:
        if str(pacote).endswith(".tar.gz"):
            with tarfile.open(pacote) as t:
                t.extractall(pasta, filter="data")
        else:
            with zipfile.ZipFile(pacote) as z:
                z.extractall(pasta)
    except Exception:
        return False, "O pacote baixado veio incompleto. Tente de novo."
    instalador = pasta / "instalar-nexus.sh"
    if instalador.exists() and sys.platform.startswith("linux"):
        # o instalador de dois cliques copia por cima, mantém ícone/autostart
        # e abre o Nexus novo sozinho
        subprocess.Popen(["sh", str(instalador)], cwd=str(pasta),
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True, "Atualizando e reabrindo…"
    exe = pasta / ("Nexus.exe" if os.name == "nt" else "Nexus")
    if exe.exists():
        atual = Path(sys.executable)
        try:
            if atual.name.lower().startswith("nexus"):
                shutil.copy2(exe, atual.with_suffix(".novo"))
                atual.with_suffix(".novo").replace(atual)
                subprocess.Popen([str(atual)])
                return True, "Atualizando e reabrindo…"
        except Exception:
            pass
        subprocess.Popen([str(exe)])
        return True, "Versão nova aberta. Feche esta janela antiga."
    return False, "Não achei o programa dentro do pacote baixado."
