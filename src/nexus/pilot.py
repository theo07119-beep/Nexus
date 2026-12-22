class Pilot:
    """Fila segura: nada executa sem confirmação 'sim'; senha/cartão nunca."""
    PROIBIDO=("senha","cartao","cartão","password","cvv")
    def __init__(self):self.fila=[];self.log=[]
    def propor(self,acao):
        if any(p in acao.lower() for p in self.PROIBIDO):
            self.log.append("recusado: nunca digito senha ou cartão");return False
        self.fila.append(acao);self.log.append("aguardando seu sim: "+acao);return True
    def confirmar(self,resposta):
        if resposta.strip().lower() not in ("sim","confirmo","pode"):return None
        if not self.fila:return None
        acao=self.fila.pop(0);self.log.append("confirmado: "+acao);return acao
    def parar(self):self.fila.clear();self.log.append("parado pelo dono")
