import json, os
from pathlib import Path
def data_dir():
    if os.name=='nt': base=Path(os.environ.get('APPDATA',Path.home()))/'Nexus'
    else: base=Path(os.environ.get('XDG_CONFIG_HOME',Path.home()/'.config'))/'nexus'
    base.mkdir(parents=True,exist_ok=True); return base
DEFAULTS={"tema":"orbe","provedor":"gemini","modelo":"","chave":"","email":"","memoria":[],"lembretes":[],"voz":"faber","autostart":True,"segundo_plano":True,"wake":True,"voice_id":False,"pilot_confirmar":True,"atualizacao_disponivel":False}
class Config:
    def __init__(self,path=None):
        self.path=Path(path) if path else data_dir()/'config.json'; self.d=dict(DEFAULTS)
        if self.path.exists():
            try:self.d.update(json.loads(self.path.read_text()))
            except Exception:pass
    def get(self,k):return self.d.get(k,DEFAULTS.get(k))
    def set(self,k,v):self.d[k]=v;self.save()
    def save(self):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        tmp=self.path.with_suffix('.tmp');tmp.write_text(json.dumps(self.d,ensure_ascii=False,indent=2))
        try:os.chmod(tmp,0o600)
        except Exception:pass
        tmp.replace(self.path)
