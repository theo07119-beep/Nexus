import json,urllib.request
VERSAO="1.0.2"
URL="https://api.github.com/repos/theo07119-beep/Nexus/releases/latest"
def verificar(url=URL):
    try:
        req=urllib.request.Request(url,headers={"Accept":"application/vnd.github+json","User-Agent":"Nexus"})
        with urllib.request.urlopen(req,timeout=10) as r:d=json.loads(r.read())
        nova=str(d.get("tag_name","")).lstrip("v")
        if nova and nova>VERSAO:return True,f"Atualização {nova} disponível no GitHub."
        return False,f"Você está na versão mais nova ({VERSAO})."
    except Exception:return False,"Não consegui verificar agora (sem internet ou sem release ainda)."
# Atualizar troca só o programa; config.json (e-mail, memória, chave, tema) fica na pasta de dados e nunca é apagado.
