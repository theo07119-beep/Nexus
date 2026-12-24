"""Funções locais do Nexus: rápidas, sem internet e sem enviar nada sozinho."""
import ast, datetime, operator, re
from .datas import data_extenso, saudacao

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


# --- 1.0.0: caixa de ferramentas local (sem internet) ---
import math, random, secrets, string
def _num(x): return float(str(x).replace(",","."))
def _fmt(v):
    return str(int(v)) if float(v).is_integer() else f"{v:.4f}".rstrip("0").rstrip(".").replace(".",",")
CONVERSOES={("km","milhas"):0.621371,("milhas","km"):1.60934,("kg","libras"):2.20462,("libras","kg"):0.453592,
 ("metros","pes"):3.28084,("pes","metros"):0.3048,("litros","galoes"):0.264172,("galoes","litros"):3.78541,
 ("cm","polegadas"):0.393701,("polegadas","cm"):2.54,("gb","mb"):1024,("mb","gb"):1/1024}
def converter(valor,de,para):
    de,para=de.lower(),para.lower()
    if (de,para) in CONVERSOES: return valor*CONVERSOES[(de,para)]
    if de in ("celsius","c") and para in ("fahrenheit","f"): return valor*9/5+32
    if de in ("fahrenheit","f") and para in ("celsius","c"): return (valor-32)*5/9
    raise ValueError("conversão não reconhecida")
def senha_forte(n=16):
    alfabeto=string.ascii_letters+string.digits+"!@#$%&*"
    return "".join(secrets.choice(alfabeto) for _ in range(max(8,min(n,64))))
def eh_primo(n):
    if n<2: return False
    return all(n%i for i in range(2,int(math.isqrt(n))+1))
def interpretar_extra(t,texto,agora):
    m=re.search(r"converter? ([\d.,]+)\s*(\w+) (?:para|em) (\w+)",t)
    if m:
        try: return "conversao",f"{m.group(1)} {m.group(2)} = {_fmt(converter(_num(m.group(1)),m.group(2),m.group(3)))} {m.group(3)}."
        except Exception: return "conversao","Não conheço essa conversão ainda."
    m=re.search(r"(\d+(?:[.,]\d+)?)\s*% de ([\d.,]+)",t)
    if m: return "porcentagem",f"{m.group(1)}% de {m.group(2)} é {_fmt(_num(m.group(1))/100*_num(m.group(2)))}."
    m=re.search(r"desconto de (\d+(?:[.,]\d+)?)% (?:em|de) ([\d.,]+)",t)
    if m:
        v=_num(m.group(2)); return "desconto",f"Com {m.group(1)}% de desconto, {_fmt(v)} vira {_fmt(v*(1-_num(m.group(1))/100))}."
    m=re.search(r"m[ée]dia de ([\d.,\s e]+)",t)
    if m:
        nums=[_num(x) for x in re.findall(r"\d+(?:[.,]\d+)?",m.group(1))]
        if nums: return "media",f"A média é {_fmt(sum(nums)/len(nums))}."
    m=re.search(r"tabuada do (\d+)",t)
    if m:
        n=int(m.group(1)); return "tabuada"," · ".join(f"{n}x{i}={n*i}" for i in range(1,11))
    m=re.search(r"(\d+) (?:é|eh) primo",t)
    if m: return "primo",f"{m.group(1)} {'é primo' if eh_primo(int(m.group(1))) else 'não é primo'}."
    m=re.search(r"fatorial de (\d+)",t)
    if m: return "fatorial",f"{m.group(1)}! = {math.factorial(min(int(m.group(1)),100))}"
    if "senha forte" in t or "gera uma senha" in t: return "senha",f"Senha forte gerada aqui: {senha_forte()}"
    if re.search(r"joga (?:a )?moeda|cara ou coroa",t): return "moeda",random.choice(["Cara!","Coroa!"])
    m=re.search(r"rola (?:um )?dado(?: de (\d+))?",t)
    if m: return "dado",f"Caiu {random.randint(1,int(m.group(1) or 6))}."
    m=re.search(r"sorteia (?:um n[úu]mero )?de (\d+) (?:a|até) (\d+)",t)
    if m: return "sorteio",f"Sorteado: {random.randint(int(m.group(1)),int(m.group(2)))}."
    m=re.search(r"quantos dias (?:faltam )?para (\d{1,2})/(\d{1,2})/(\d{4})",t)
    if m:
        alvo=datetime.date(int(m.group(3)),int(m.group(2)),int(m.group(1)))
        return "dias",f"Faltam {(alvo-agora.date()).days} dias."
    m=re.search(r"imc (?:de )?([\d.,]+) ?kg (?:e )?([\d.,]+) ?m",t)
    if m:
        imc=_num(m.group(1))/(_num(m.group(2))**2); return "imc",f"Seu IMC é {_fmt(imc)}."
    m=re.search(r"quantos dias (?:faltam )?para (?:o )?(natal|ano novo|meu anivers[áa]rio)",t)
    if m:
        nome=m.group(1); mes,dia={"natal":(12,25),"ano novo":(1,1)}.get(nome,(2,14))
        alvo=datetime.date(agora.year,mes,dia)
        if alvo<agora.date(): alvo=datetime.date(agora.year+1,mes,dia)
        falta=(alvo-agora.date()).days
        rotulo="seu aniversário" if "anivers" in nome else "o "+nome
        return "especial",f"Para {rotulo}: {'é hoje!' if falta==0 else 'é amanhã!' if falta==1 else f'faltam {falta} dias.'}"
    if "pomodoro" in t: return "pomodoro","Pomodoro pronto: 25 minutos de foco, depois 5 de pausa. Eu aviso no fim."
    if re.search(r"\bajuda\b|o que voc[êe] (?:sabe|faz)",t):
        return "ajuda",("Sei fazer sem internet: hora/data, calculadora, porcentagem, desconto, média, "
          "conversões (km, kg, celsius...), tabuada, primo, fatorial, senha forte, moeda, dado, sorteio, "
          "dias até uma data e até o Natal/Ano Novo/aniversário, IMC, lembretes, temporizador, pomodoro e memória local. O resto eu pergunto ao cérebro que você configurar.")
    return None,""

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
    return interpretar_extra(t,texto,agora)

def backup_sem_segredos(cfg):
    """Cópia das preferências para exportar — nunca inclui a chave de API."""
    return {k:v for k,v in cfg.d.items() if k!="chave"}
