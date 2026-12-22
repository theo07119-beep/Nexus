import json,urllib.request
VERSAO="0.2.0"
def verificar(url=""):
    if not url:return False,"Atualização ainda não publicada."
    try:
        with urllib.request.urlopen(url,timeout=10) as r:d=json.loads(r.read())
        return d.get("versao","")>VERSAO,d.get("versao",VERSAO)
    except Exception:return False,"Não consegui verificar agora."
# Atualizar troca só o programa; config.json (e-mail, memória, chave, tema) fica na pasta de dados e nunca é apagado.
