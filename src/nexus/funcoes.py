"""Funções locais do Nexus: rápidas, sem internet e sem enviar nada sozinho."""
import ast, datetime, operator, re
from .render import data_extenso, saudacao

_OPS={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,
      ast.Div:operator.truediv,ast.Mod:operator.mod,ast.Pow:operator.pow,
      ast.USub:operator.neg,ast.UAdd:operator.pos}

def calcular(expressao):
    """Calculadora segura (só números e + - * / % **), sem executar código."""
    def ev(no):
        if isinstance(no,ast.Expression): return ev(no.body)
        if isinstance(no,ast.Constant) and isinstance(no.value,(int,float)): return no.value
        if isinstance(no,ast.BinOp) and type(no.op) in _OPS:
            a,b=ev(no.left),ev(no.right)
            if isinstance(no.op,ast.Pow) and abs(b)>12: raise ValueError("expoente grande demais")
            return _OPS[type(no.op)](a,b)
        if isinstance(no,ast.UnaryOp) and type(no.op) in _OPS: return _OPS[type(no.op)](ev(no.operand))
        raise ValueError("conta não reconhecida")
    valor=ev(ast.parse(expressao.replace(",",".").replace("x","*"),mode="eval"))
    return int(valor) if float(valor).is_integer() else round(valor,6)

def interpretar(texto, agora=None):
    """Entende pedidos locais. Retorna (tipo, resposta) ou (None, '') p/ o cérebro."""
    agora=agora or datetime.datetime.now()
    t=" ".join(texto.lower().strip().split())
    if re.search(r"\bque horas\b|\bhora(s)? (é|são)\b",t):
        return "hora",f"{saudacao(agora.strftime('%H:%M'))}! Agora são {agora:%H:%M}."
    if re.search(r"\bque dia\b|\bdata de hoje\b|\bdia de hoje\b",t):
        return "data",f"Hoje é {data_extenso(agora.date())} de {agora.year}."
    m=re.search(r"lembra(?:r)?(?: me)? de (.+?)(?: às? (\d{1,2})[:h](\d{2})?)?$",t)
    if m:
        quando=f" às {int(m.group(2)):02d}:{m.group(3) or '00'}" if m.group(2) else ""
        return "lembrete",f"Anotado: {m.group(1)}{quando}."
    m=re.search(r"(?:calcula|quanto é|quanto da|quanto dá)\s+(.+)$",t)
    if m:
        try: return "calculo",f"Dá {calcular(m.group(1))}."
        except Exception: return "calculo","Não consegui fazer essa conta desse jeito."
    m=re.search(r"temporizador de (\d+)\s*(segundos?|minutos?|horas?)",t)
    if m:
        n=int(m.group(1)); mult={"segundo":1,"minuto":60,"hora":3600}[m.group(2).rstrip("s")]
        return "temporizador",f"Temporizador de {n} {m.group(2)} pronto ({n*mult} segundos)."
    if t.startswith(("guarda isso","anota isso","lembra disso")):
        resto=texto.split(":",1)[-1].strip() if ":" in texto else ""
        return "memoria",f"Guardei na sua memória local: {resto}" if resto else "Me fala o que guardar depois dos dois pontos."
    return None,""

def backup_sem_segredos(cfg):
    """Cópia das preferências para exportar — nunca inclui a chave de API."""
    return {k:v for k,v in cfg.d.items() if k!="chave"}
