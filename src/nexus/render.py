"""Cena principal do Nexus — réplica fiel do mockup v8 aprovado pelo Theo
(2026-12-21): grafite, vidro fumê, presença de partículas com olhos
dourados contidos, painéis 01-06, log inferior. A presença vem embutida
(assets/presenca.jpg, gerada do mesmo desenho do mockup) para abrir leve
e na hora em qualquer PC, sem gerar imagem pesada nem depender de GPU.
"""
import io, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1200
INK = (232, 234, 239, 255); MUT = (158, 163, 175, 255); FAINT = (112, 117, 129, 255)
ACC = (196, 164, 110, 255); SLATE = (150, 158, 182, 255)
ASSETS = Path(__file__).with_name("assets")
DIAS = ("segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo")
MESES = ("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro")

def data_extenso(dt):
    return f"{DIAS[dt.weekday()]}, {dt.day} de {MESES[dt.month-1]}"

PICOS = ((10,0),(12,0),(14,0),(17,30),(20,0))  # picos reais do Theo
def proximo_pico(hora):
    """(rotulo, detalhe) do proximo pico a partir da hora HH:MM."""
    try: h,m = (int(x) for x in str(hora).split(":")[:2])
    except Exception: h,m = 12,0
    agora = h*60+m
    for ph,pm in PICOS:
        if ph*60+pm > agora:
            falta = ph*60+pm-agora
            detalhe = f"em {falta//60}h{falta%60:02d}" if falta>=60 else f"em {falta} min"
            return f"{ph:02d}:{pm:02d}", "próximo pico · "+detalhe
    falta = 24*60-agora+PICOS[0][0]*60
    return "10:00", f"amanhã · em {falta//60}h{falta%60:02d}"

ESPECIAIS = ((12,25,"Natal"),(1,1,"Ano Novo"),(2,14,"Aniversário"))
def proxima_data_especial(hoje):
    """(titulo, detalhe) da proxima data especial a partir de hoje (date)."""
    import datetime as _dt
    if hoje is None: hoje = _dt.date.today()
    cands = []
    for mes, dia, nome in ESPECIAIS:
        for ano in (hoje.year, hoje.year+1):
            alvo = _dt.date(ano, mes, dia)
            if alvo >= hoje: cands.append((alvo, nome)); break
    alvo, nome = min(cands)
    falta = (alvo - hoje).days
    detalhe = "é hoje" if falta == 0 else "amanhã" if falta == 1 else f"em {falta} dias"
    return nome, detalhe

def progresso_pico(hora):
    """Fracao 0-1 do caminho entre o pico anterior e o proximo."""
    try: h,m = (int(x) for x in str(hora).split(":")[:2])
    except Exception: h,m = 12,0
    agora = h*60+m
    marcos = [ph*60+pm for ph,pm in PICOS]
    for i, marco in enumerate(marcos):
        if marco > agora:
            antes = marcos[i-1] if i else marcos[-1]-24*60
            return max(0.0, min(1.0, (agora-antes)/(marco-antes)))
    antes, marco = marcos[-1], marcos[0]+24*60
    return max(0.0, min(1.0, (agora-antes)/(marco-antes)))

def saudacao(hora):
    try: h = int(str(hora).split(":")[0])
    except Exception: h = 12
    return "Bom dia" if 5 <= h < 12 else "Boa tarde" if 12 <= h < 18 else "Boa noite"

def _font(nome, sz):
    try:
        from .assets_data import DADOS
        if nome in DADOS:
            return ImageFont.truetype(io.BytesIO(DADOS[nome]), sz)
    except Exception:
        pass
    for base in (ASSETS / "fonts", Path("/usr/share/fonts/truetype/noto"), Path("/usr/share/fonts/truetype/dejavu")):
        p = base / nome
        if p.exists():
            try: return ImageFont.truetype(str(p), sz)
            except Exception: pass
    return ImageFont.load_default()

def font(peso, sz):  # peso: Light, Regular, SemiBold
    return _font(f"NotoSans-{peso}.ttf", sz)

def mono(sz):
    return _font("DejaVuSansMono.ttf", sz)

def tracked(d, xy, text, fnt, fill, tracking=0, anchor="la"):
    x, y = xy; ws = [d.textlength(c, font=fnt) for c in text]
    tot = sum(ws) + tracking * (len(text) - 1)
    if anchor == "ma": x -= tot / 2
    elif anchor == "ra": x -= tot
    for c, w in zip(text, ws):
        d.text((x, y), c, font=fnt, fill=fill, anchor="la"); x += w + tracking
    return tot

def _fundo():
    try:
        from .assets_data import DADOS
        return Image.open(io.BytesIO(DADOS["presenca.jpg"])).convert("RGBA").resize((W, H), Image.LANCZOS)
    except Exception:
        pass
    p = ASSETS / "presenca.jpg"
    if p.exists():
        return Image.open(p).convert("RGBA").resize((W, H), Image.LANCZOS)
    # fallback visível (nunca tela preta): grafite com brilho central
    img = Image.new("RGBA", (W, H), (10, 11, 13, 255))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([415, 60, 1215, 1060], fill=(46, 50, 66, 160))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))
    return img

def scene(tema="presenca", estado="OUVINDO", hora="13:19", cerebro="conectado", data="", hoje=None):
    img = _fundo()
    d = ImageDraw.Draw(img)

    def panel(x, y, w, h):
        sh = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([30, 38, 30 + w, 38 + h], 10, fill=(0, 0, 0, 150))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (x - 30, y - 30))
        dd = ImageDraw.Draw(img)
        dd.rounded_rectangle([x, y, x + w, y + h], 10, fill=(17, 19, 24, 222), outline=(255, 255, 255, 36), width=1)
        dd.line([x + 12, y + 1, x + w - 12, y + 1], fill=(255, 255, 255, 48), width=1)
        for cx, sx in [(x, 1), (x + w, -1)]:  # cantos em L dourados, só no topo (igual ao mockup)
            dd.line([cx, y + 16, cx, y], fill=(196, 164, 110, 160), width=2)
            dd.line([cx, y, cx + sx * 16, y], fill=(196, 164, 110, 160), width=2)
        return dd

    def head_panel(dd, x, y, num, title):
        dd.text((x, y), num, font=mono(13), fill=ACC)
        tracked(dd, (x + 38, y), title, font("SemiBold", 13), INK, tracking=2.2)

    def check(dd, x, y, text, size=15):
        dd.ellipse([x, y, x + 20, y + 20], outline=(150, 158, 182, 220), width=2)
        dd.line([(x + 5, y + 10), (x + 9, y + 14)], fill=ACC, width=2)
        dd.line([(x + 9, y + 14), (x + 16, y + 6)], fill=ACC, width=2)
        dd.text((x + 32, y - 1), text, font=font("Regular", size), fill=INK)

    def bar(dd, x, y, w, frac):
        dd.rounded_rectangle([x, y, x + w, y + 4], 2, fill=(255, 255, 255, 28))
        dd.rounded_rectangle([x, y, x + w * frac, y + 4], 2, fill=(170, 176, 196, 255))

    # topo
    tracked(d, (52, 42), "NEXUS", font("SemiBold", 30), INK, tracking=10)
    tracked(d, (54, 88), "PRESENÇA QUE ESCUTA · SÓ RESPONDE A VOCÊ", font("Regular", 11), FAINT, tracking=2.2)
    tracked(d, (1868, 40), hora, font("Light", 30), INK, tracking=1, anchor="ra")
    panel(1610, 82, 258, 42); d = ImageDraw.Draw(img)
    d.ellipse([1632, 97, 1644, 109], fill=ACC)
    tracked(d, (1656, 93), "PILOT SEGURO", font("SemiBold", 13), INK, tracking=2)

    # esquerda 01-04
    dd = panel(52, 168, 348, 178); head_panel(dd, 76, 190, "01", "NÚCLEO")
    for i, (a, b, f) in enumerate([("Cérebro", cerebro, .92), ("Memória", "local", .84), ("Formas", "24 prontas", .72)]):
        y = 232 + i * 38
        dd.text((76, y), a, font=font("Regular", 16), fill=MUT)
        tracked(dd, (376, y), b, font("Regular", 15), INK, anchor="ra")
        bar(dd, 76, y + 24, 300, f)
    dd = panel(52, 362, 348, 164); head_panel(dd, 76, 384, "02", "DIAGNÓSTICO")
    for i, t in enumerate(["Identidade: é você", "Voz pronta, só a sua", "Pilot confirma com “sim”"]):
        check(dd, 76, 426 + i * 34, t)
    dd = panel(52, 542, 348, 176); head_panel(dd, 76, 564, "03", "REGISTRO DE VOZ")
    dd.text((76, 604), "“Nexus, abre a loja", font=font("Regular", 19), fill=INK)
    dd.text((76, 632), "e confere os vídeos”", font=font("Regular", 19), fill=INK)
    rng = random.Random(8)
    for i in range(42):
        h = 4 + 16 * abs(math.sin(i * .55)) * rng.uniform(.45, 1)
        x = 76 + i * 7
        dd.line([x, 692 - h / 2, x, 692 + h / 2], fill=ACC if i % 9 == 0 else SLATE, width=2)
    dd = panel(52, 734, 348, 132); head_panel(dd, 76, 756, "04", "CONTROLE")
    dd.text((76, 798), "Esc  Esc", font=mono(16), fill=ACC)
    tracked(dd, (376, 798), "para tudo", font("Regular", 15), MUT, anchor="ra")
    dd.text((76, 830), "Senha / cartão", font=font("Regular", 15), fill=MUT)
    tracked(dd, (376, 830), "nunca digita", font("Regular", 15), INK, anchor="ra")

    # direita: ação na tela
    dd = panel(1248, 168, 620, 392); head_panel(dd, 1280, 192, "05", "AÇÃO NA TELA")
    steps = [("Conferindo a tela", "FEITO", True), ("Abrindo a loja", "FEITO", True),
             ("Lendo os vídeos", "AGORA", False), ("Esperando seu “sim”", "SEGURO", False)]
    for i, (t, st, done) in enumerate(steps):
        y = 244 + i * 72
        if i < 3: dd.line([1302, y + 44, 1302, y + 72], fill=(255, 255, 255, 45), width=2)
        if done:
            dd.ellipse([1280, y, 1324, y + 44], outline=SLATE, width=2)
            dd.line([(1292, y + 22), (1300, y + 30)], fill=ACC, width=3)
            dd.line([(1300, y + 30), (1314, y + 14)], fill=ACC, width=3)
        else:
            dd.ellipse([1280, y, 1324, y + 44], outline=ACC, width=2)
            dd.text((1302, y + 8), str(i + 1), font=font("SemiBold", 20), fill=ACC, anchor="ma")
        dd.text((1352, y + 7), t, font=font("SemiBold" if i >= 2 else "Regular", 21), fill=INK)
        tracked(dd, (1836, y + 12), st, mono(12), ACC if i >= 2 else SLATE, anchor="ra")
    dd.rounded_rectangle([1280, 512, 1836, 542], 6, fill=(52, 43, 29, 255), outline=(196, 164, 110, 110), width=1)
    tracked(dd, (1558, 519), "NADA É ENVIADO SEM VOCÊ CONFIRMAR", mono(12), ACC, tracking=1, anchor="ma")

    # seu dia + botões
    dd = panel(1248, 576, 620, 176); head_panel(dd, 1280, 598, "06", "SEU DIA")
    dd.text((1280, 638), saudacao(hora) + ". Tudo pronto.", font=font("Light", 26), fill=INK)
    if data: tracked(dd, (1836, 646), data, font("Regular", 14), FAINT, anchor="ra")
    pico, pico_detalhe = proximo_pico(hora)
    especial, especial_detalhe = proxima_data_especial(hoje)
    for x, a, b in [(1280, pico, pico_detalhe), (1470, hora, "agora, ao vivo"), (1660, especial, especial_detalhe)]:
        dd.text((x, 686), a, font=font("SemiBold", 24), fill=ACC)
        dd.text((x, 716), b, font=font("Regular", 14), fill=FAINT)
    bar(dd, 1280, 742, 556, progresso_pico(hora))  # caminho ate o proximo pico
    for i, (a, b) in enumerate([("Pilot", "clique por mim"), ("Formas", "vire um cachorro"), ("Segurança", "só a sua voz")]):
        x = 1248 + i * 212; dd = panel(x, 768, 196, 82)
        dd.text((x + 98, 786), a, font=font("SemiBold", 20), fill=INK, anchor="ma")
        dd.text((x + 98, 816), b, font=font("Regular", 13), fill=FAINT, anchor="ma")

    # log inferior
    d = ImageDraw.Draw(img)
    tracked(d, (470, 982), "FALE NATURALMENTE · SEM CAIXA DE ESCREVER · SEM PERGUNTAS PRONTAS",
            font("Regular", 11), FAINT, tracking=1.6)
    dd = panel(452, 1012, 1416, 140)
    tracked(dd, (484, 1032), "LOG", mono(12), ACC, tracking=2)
    for i, t in enumerate([f"[{hora}:02] voz reconhecida — dono confirmado",
                           f"[{hora}:04] tela lida localmente · nenhum print saiu do PC",
                           f"[{hora}:06] aguardando confirmação para continuar"]):
        dd.text((484, 1062 + i * 28), t, font=mono(14), fill=MUT)

    # estado sob a presença
    d = ImageDraw.Draw(img)
    d.ellipse([743, 923, 753, 933], fill=ACC)
    tracked(d, (823, 918), estado, font("SemiBold", 14), INK, tracking=4, anchor="ma")
    return img.convert("RGB")
