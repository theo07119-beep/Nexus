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
 ("cm","polegadas"):0.393701,("polegadas","cm"):2.54,("gb","mb"):1024,("mb","gb"):1/1024,
 ("horas","minutos"):60,("hora","minutos"):60,("minutos","horas"):1/60,("minutos","segundos"):60,
 ("horas","segundos"):3600,("segundos","minutos"):1/60,("dias","horas"):24,("semanas","dias"):7}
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
    m=re.search(r"(?<!velocidade )m[ée]dia de ([\d.,\s e]+)",t)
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
    m=re.search(r"raiz quadrada de ([\d.,]+)",t)
    if m:
        v=_num(m.group(1)); return "raiz",f"A raiz quadrada de {_fmt(v)} é {_fmt(math.sqrt(v))}."
    m=re.search(r"([\d.,]+) (?:elevado a|na pot[êe]ncia) (-?[\d.,]+)",t)
    if m:
        base,exp=_num(m.group(1)),_num(m.group(2))
        if abs(exp)>12: return "potencia","Esse expoente é grande demais pra mim."
        return "potencia",f"{_fmt(base)} elevado a {_fmt(exp)} é {_fmt(base**exp)}."
    m=re.search(r"([\d.,]+) ao (quadrado|cubo)",t)
    if m:
        v=_num(m.group(1)); exp=2 if m.group(2)=="quadrado" else 3
        return "potencia",f"{_fmt(v)} ao {m.group(2)} é {_fmt(v**exp)}."
    # calendário falado (2026-12-27): dia da semana, daqui a/há X dias, dias no mês
    m=re.search(r"(?:que dia da semana (?:é|cai)|dia da semana de) (\d{1,2})/(\d{1,2})/(\d{4})",t)
    if m:
        try:
            alvo=datetime.date(int(m.group(3)),int(m.group(2)),int(m.group(1)))
            return "calendario",f"{alvo:%d/%m/%Y} cai numa {data_extenso(alvo).split(',')[0]}." if alvo.weekday()<5 else f"{alvo:%d/%m/%Y} cai num {data_extenso(alvo).split(',')[0]}."
        except ValueError: return "calendario","Essa data não existe no calendário."
    m=re.search(r"daqui a (\d+) (dias?|semanas?)",t)
    if m:
        n=int(m.group(1))*(7 if m.group(2).startswith("semana") else 1)
        alvo=agora.date()+datetime.timedelta(days=n)
        return "calendario",f"Daqui a {m.group(1)} {m.group(2)} vai ser {data_extenso(alvo)} de {alvo.year}."
    m=re.search(r"h[áa] (\d+) (dias?|semanas?) atr[áa]s",t)
    if m:
        n=int(m.group(1))*(7 if m.group(2).startswith("semana") else 1)
        alvo=agora.date()-datetime.timedelta(days=n)
        return "calendario",f"Há {m.group(1)} {m.group(2)} atrás foi {data_extenso(alvo)} de {alvo.year}."
    m=re.search(r"quantos dias tem (?:o m[êe]s de )?(janeiro|fevereiro|mar[çc]o|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)(?: de (\d{4}))?",t)
    if m:
        import calendar as _cal
        meses={"janeiro":1,"fevereiro":2,"março":3,"marco":3,"abril":4,"maio":5,"junho":6,"julho":7,"agosto":8,"setembro":9,"outubro":10,"novembro":11,"dezembro":12}
        ano=int(m.group(2) or agora.year)
        return "calendario",f"{m.group(1).capitalize()} de {ano} tem {_cal.monthrange(ano,meses[m.group(1)])[1]} dias."
    # matemática da escola (2026-12-28): MMC e MDC de dois ou mais números
    m=re.search(r"\b(mmc|mdc) (?:de )?([\d\s,e]+)",t)
    if m:
        nums=[int(x) for x in re.findall(r"\d+",m.group(2)) if int(x)>0]
        if len(nums)>=2:
            if m.group(1)=="mdc":
                v=nums[0]
                for n in nums[1:]: v=math.gcd(v,n)
            else:
                v=nums[0]
                for n in nums[1:]: v=v*n//math.gcd(v,n)
            lista=", ".join(str(n) for n in nums[:-1])+f" e {nums[-1]}"
            return m.group(1),f"O {m.group(1).upper()} de {lista} é {v}."
    # reforço 2026-12-28: fração, divisores, área e perímetro (escola, sem internet)
    m=re.search(r"simplifica(?:r)? (?:a fra[çc][ãa]o )?(\d+)\s*/\s*(\d+)",t)
    if m:
        a,b=int(m.group(1)),int(m.group(2))
        if b==0: return "fracao","Não dá pra dividir por zero."
        g=math.gcd(a,b); return "fracao",f"{a}/{b} simplificada é {a//g}/{b//g}."
    m=re.search(r"divisores de (\d+)",t)
    if m:
        n=int(m.group(1))
        if n<1 or n>100000: return "divisores","Me passa um número de 1 a 100 mil."
        divs=[i for i in range(1,n+1) if n%i==0]
        return "divisores",f"Os divisores de {n} são: {', '.join(map(str,divs))}."
    m=re.search(r"[áa]rea do quadrado (?:de )?lado ([\d.,]+)",t)
    if m: v=_num(m.group(1)); return "area",f"A área do quadrado de lado {_fmt(v)} é {_fmt(v*v)}."
    m=re.search(r"[áa]rea do ret[âa]ngulo ([\d.,]+) (?:por|x) ([\d.,]+)",t)
    if m: a,b=_num(m.group(1)),_num(m.group(2)); return "area",f"A área do retângulo {_fmt(a)} por {_fmt(b)} é {_fmt(a*b)}."
    m=re.search(r"[áa]rea do tri[âa]ngulo base ([\d.,]+) altura ([\d.,]+)",t)
    if m: a,b=_num(m.group(1)),_num(m.group(2)); return "area",f"A área do triângulo de base {_fmt(a)} e altura {_fmt(b)} é {_fmt(a*b/2)}."
    m=re.search(r"[áa]rea do c[íi]rculo (?:de )?raio ([\d.,]+)",t)
    if m: v=_num(m.group(1)); return "area",f"A área do círculo de raio {_fmt(v)} é {_fmt(math.pi*v*v)}."
    m=re.search(r"per[íi]metro do quadrado (?:de )?lado ([\d.,]+)",t)
    if m: v=_num(m.group(1)); return "perimetro",f"O perímetro do quadrado de lado {_fmt(v)} é {_fmt(4*v)}."
    m=re.search(r"per[íi]metro do ret[âa]ngulo ([\d.,]+) (?:por|x) ([\d.,]+)",t)
    if m: a,b=_num(m.group(1)),_num(m.group(2)); return "perimetro",f"O perímetro do retângulo {_fmt(a)} por {_fmt(b)} é {_fmt(2*(a+b))}."
    # geometria da escola (2026-12-29): Pitágoras, volumes e regra de três
    m=re.search(r"hipotenusa (?:de |com )?catetos? ([\d.,]+) e ([\d.,]+)",t)
    if m: a,b=_num(m.group(1)),_num(m.group(2)); return "pitagoras",f"Com catetos {_fmt(a)} e {_fmt(b)}, a hipotenusa é {_fmt(math.hypot(a,b))}."
    m=re.search(r"cateto (?:de )?hipotenusa ([\d.,]+) e (?:outro )?cateto ([\d.,]+)",t)
    if m:
        h,c=_num(m.group(1)),_num(m.group(2))
        if h<=c: return "pitagoras","A hipotenusa tem que ser maior que o cateto."
        return "pitagoras",f"Com hipotenusa {_fmt(h)} e cateto {_fmt(c)}, o outro cateto é {_fmt(math.sqrt(h*h-c*c))}."
    m=re.search(r"volume do cubo (?:de )?lado ([\d.,]+)",t)
    if m: v=_num(m.group(1)); return "volume",f"O volume do cubo de lado {_fmt(v)} é {_fmt(v**3)}."
    m=re.search(r"volume da caixa ([\d.,]+) (?:por|x) ([\d.,]+) (?:por|x) ([\d.,]+)",t)
    if m: a,b,c=_num(m.group(1)),_num(m.group(2)),_num(m.group(3)); return "volume",f"O volume da caixa {_fmt(a)} por {_fmt(b)} por {_fmt(c)} é {_fmt(a*b*c)}."
    m=re.search(r"volume do cilindro raio ([\d.,]+) altura ([\d.,]+)",t)
    if m: r,h=_num(m.group(1)),_num(m.group(2)); return "volume",f"O volume do cilindro de raio {_fmt(r)} e altura {_fmt(h)} é {_fmt(math.pi*r*r*h)}."
    m=re.search(r"volume da esfera (?:de )?raio ([\d.,]+)",t)
    if m: r=_num(m.group(1)); return "volume",f"O volume da esfera de raio {_fmt(r)} é {_fmt(4/3*math.pi*r**3)}."
    m=re.search(r"regra de tr[êe]s:?\s*([\d.,]+) est[áa] para ([\d.,]+) assim como ([\d.,]+) est[áa] para (?:quanto|x)",t)
    if m:
        a,b,c=_num(m.group(1)),_num(m.group(2)),_num(m.group(3))
        if a==0: return "regra3","Não dá pra fazer regra de três com zero no primeiro número."
        return "regra3",f"Se {_fmt(a)} está para {_fmt(b)}, então {_fmt(c)} está para {_fmt(b*c/a)}."
    # matemática da escola (2026-12-30): Bhaskara, juros e velocidade média
    m=re.search(r"(?:bhaskara|equa[çc][ãa]o do segundo grau) a\s*=?\s*(-?[\d.,]+) b\s*=?\s*(-?[\d.,]+) c\s*=?\s*(-?[\d.,]+)",t)
    if m:
        a,b,c=_num(m.group(1)),_num(m.group(2)),_num(m.group(3))
        if a==0: return "bhaskara","Com a = 0 não é equação do segundo grau."
        delta=b*b-4*a*c
        if delta<0: return "bhaskara",f"O delta é {_fmt(delta)}, então não tem raiz real."
        raiz=math.sqrt(delta)
        return "bhaskara",f"Delta {_fmt(delta)}: x1 = {_fmt((-b+raiz)/(2*a))} e x2 = {_fmt((-b-raiz)/(2*a))}."
    m=re.search(r"juros simples (?:de )?([\d.,]+) (?:a|com) ([\d.,]+)% (?:por|ao) m[êe]s (?:por|durante) (\d+) meses",t)
    if m:
        capital,taxa,meses=_num(m.group(1)),_num(m.group(2)),int(m.group(3))
        juros=capital*taxa/100*meses
        return "juros",f"Juros simples: {_fmt(juros)} de juros, total {_fmt(capital+juros)}."
    m=re.search(r"juros compostos (?:de )?([\d.,]+) (?:a|com) ([\d.,]+)% (?:por|ao) m[êe]s (?:por|durante) (\d+) meses",t)
    if m:
        capital,taxa,meses=_num(m.group(1)),_num(m.group(2)),int(m.group(3))
        total=capital*(1+taxa/100)**meses
        return "juros",f"Juros compostos: {_fmt(total-capital)} de juros, total {_fmt(total)}."
    m=re.search(r"velocidade m[ée]dia (?:de )?([\d.,]+) ?km em ([\d.,]+) ?(?:horas?|h)\b",t)
    if m:
        dist,tempo=_num(m.group(1)),_num(m.group(2))
        if tempo==0: return "velocidade","O tempo não pode ser zero."
        return "velocidade",f"A velocidade média é {_fmt(dist/tempo)} km/h."
    # matemática da escola (2026-12-31): equação do 1º grau, trigonometria e log
    m=re.search(r"resolve\s+(-?[\d.,]*)\s*x\s*(?:([+-])\s*([\d.,]+))?\s*=\s*(-?[\d.,]+)",t)
    if m:
        a_txt=m.group(1)
        a=-1.0 if a_txt=="-" else (1.0 if a_txt in ("","+") else _num(a_txt))
        b=_num(m.group(3)) if m.group(3) else 0.0
        if m.group(2)=="-": b=-b
        c=_num(m.group(4))
        if a==0: return "equacao1","Sem x multiplicando, não é equação do primeiro grau."
        return "equacao1",f"x = {_fmt((c-b)/a)}."
    m=re.search(r"(seno|cosseno|tangente) de (-?[\d.,]+) graus",t)
    if m:
        ang=_num(m.group(2)); rad=math.radians(ang)
        if m.group(1)=="tangente" and abs(math.cos(rad))<1e-12:
            return "trig",f"A tangente de {_fmt(ang)} graus não existe (cosseno zero)."
        v={"seno":math.sin(rad),"cosseno":math.cos(rad),"tangente":math.tan(rad)}[m.group(1)]
        return "trig",f"{'A' if m.group(1)=='tangente' else 'O'} {m.group(1)} de {_fmt(ang)} graus é {_fmt(v)}."
    m=re.search(r"log(?:aritmo)? (?:de )?([\d.,]+)(?: na base ([\d.,]+))?",t)
    if m:
        v=_num(m.group(1)); base=_num(m.group(2)) if m.group(2) else 10.0
        if v<=0 or base<=0 or base==1: return "log","Log só existe com número positivo e base positiva diferente de 1."
        return "log",f"O log de {_fmt(v)} na base {_fmt(base)} é {_fmt(math.log(v,base))}."
    if "webcam" in t or "câmera" in t or "camera" in t:
        from .webcam import capturar_leve
        ok, msg = capturar_leve()
        return "webcam", ("Foto leve da webcam guardada neste PC." if ok else msg)
    if "pomodoro" in t: return "pomodoro","Pomodoro pronto: 25 minutos de foco, depois 5 de pausa. Eu aviso no fim."
    if re.search(r"\bajuda\b|o que voc[êe] (?:sabe|faz)",t):
        return "ajuda",("Sei fazer sem internet: hora/data, calculadora, porcentagem, desconto, média, "
          "conversões (km, kg, celsius, horas...), tabuada, primo, fatorial, raiz quadrada, potência, senha forte, moeda, dado, sorteio, "
          "dias até uma data e até o Natal/Ano Novo/aniversário, dia da semana de qualquer data, daqui a/há quantos dias, quantos dias tem o mês, MMC e MDC, simplificar fração, divisores, área e perímetro, Pitágoras (hipotenusa e cateto), volume (cubo, caixa, cilindro, esfera), regra de três, Bhaskara (equação do segundo grau), juros simples e compostos, velocidade média, equação do primeiro grau (resolve 2x + 4 = 10), seno/cosseno/tangente em graus, log, webcam leve (opcional, sem travar), IMC, lembretes, temporizador, pomodoro e memória local. O resto eu pergunto ao cérebro que você configurar.")
    return None,""

def interpretar(texto, agora=None):
    """Entende pedidos locais. Retorna (tipo, resposta) ou (None, '') p/ o cérebro."""
    agora=agora or datetime.datetime.now()
    t=" ".join(texto.lower().strip().split())
    if re.search(r"\bque horas\b|\bhora(s)? (é|são)\b",t):
        return "hora",f"{saudacao(agora.strftime('%H:%M'))}! Agora são {agora:%H:%M}."
    if re.search(r"\bque dia (?:é|eh|foi|será)\b|\bdata de hoje\b|\bdia de hoje\b",t):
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
