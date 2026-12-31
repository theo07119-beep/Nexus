"""Cenas do Nexus pré-renderizadas com Pillow (1.0.12).

Por que pré-renderizar: na 1.0.8 a interface era desenhada item a item no
Tk Canvas (1.400+ ovais de partículas) e redesenhada inteira a cada pulso
de 700ms — no Linux real isso travava (medido: redesenho mediano ~72ms,
picos >1,8s). Agora cada tela é UMA imagem bonita, gerada uma vez na
thread principal e guardada em cache; a animação mexe só em 2 itens
baratos do Canvas (anel e ponto de estado).

Visual = foto aprovada pelo Theo: bolinha roxa densa de partículas
(prova-nexus-orbe-roxa) como tema principal e rosto grafite/dourado
afastado (mockup v8 / prova-nexus-rosto-afastado) como alternativa.
"""
import io, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1200
INK = (232, 234, 239, 255); MUT = (158, 163, 175, 255); FAINT = (112, 117, 129, 255)
ACC = (196, 164, 110, 255); SLATE = (150, 158, 182, 255)
ROXO = (167, 139, 250, 255); ROXO_ESC = (109, 40, 217, 255)
ASSETS = Path(__file__).with_name("assets")
DIAS = ("segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo")
MESES = ("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro")
CX, CY = 815, 500  # centro da presença, igual à foto aprovada


def data_extenso(dt):
    return f"{DIAS[dt.weekday()]}, {dt.day} de {MESES[dt.month-1]}"


PICOS = ((10, 0), (12, 0), (14, 0), (17, 30), (20, 0))  # picos reais do Theo


def proximo_pico(hora):
    try: h, m = (int(x) for x in str(hora).split(":")[:2])
    except Exception: h, m = 12, 0
    agora = h * 60 + m
    for ph, pm in PICOS:
        if ph * 60 + pm > agora:
            falta = ph * 60 + pm - agora
            detalhe = f"em {falta//60}h{falta%60:02d}" if falta >= 60 else f"em {falta} min"
            return f"{ph:02d}:{pm:02d}", "próximo pico · " + detalhe
    falta = 24 * 60 - agora + PICOS[0][0] * 60
    return "10:00", f"amanhã · em {falta//60}h{falta%60:02d}"


ESPECIAIS = ((12, 25, "Natal"), (1, 1, "Ano Novo"), (2, 14, "Aniversário"))


def proxima_data_especial(hoje):
    import datetime as _dt
    if hoje is None: hoje = _dt.date.today()
    cands = []
    for mes, dia, nome in ESPECIAIS:
        for ano in (hoje.year, hoje.year + 1):
            alvo = _dt.date(ano, mes, dia)
            if alvo >= hoje: cands.append((alvo, nome)); break
    alvo, nome = min(cands)
    falta = (alvo - hoje).days
    detalhe = "é hoje" if falta == 0 else "amanhã" if falta == 1 else f"em {falta} dias"
    return nome, detalhe


def progresso_pico(hora):
    try: h, m = (int(x) for x in str(hora).split(":")[:2])
    except Exception: h, m = 12, 0
    agora = h * 60 + m
    marcos = [ph * 60 + pm for ph, pm in PICOS]
    for i, marco in enumerate(marcos):
        if marco > agora:
            antes = marcos[i - 1] if i else marcos[-1] - 24 * 60
            return max(0.0, min(1.0, (agora - antes) / (marco - antes)))
    antes, marco = marcos[-1], marcos[0] + 24 * 60
    return max(0.0, min(1.0, (agora - antes) / (marco - antes)))


def saudacao(hora):
    try: h = int(str(hora).split(":")[0])
    except Exception: h = 12
    return "Bom dia" if 5 <= h < 12 else "Boa tarde" if 12 <= h < 18 else "Boa noite"


# ---------------------------------------------------------------- fontes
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


def font(peso, sz):
    return _font(f"NotoSans-{peso}.ttf", sz)


def mono(sz):
    return _font("DejaVuSansMono.ttf", sz)


def tracked(d, xy, text, fnt, fill, tracking=0, anchor="la"):
    x, y = xy
    ws = [d.textlength(c, font=fnt) for c in text]
    tot = sum(ws) + tracking * max(0, len(text) - 1)
    if anchor == "ma": x -= tot / 2
    elif anchor == "ra": x -= tot
    for c, w in zip(text, ws):
        d.text((x, y), c, font=fnt, fill=fill, anchor="la"); x += w + tracking
    return tot


# ---------------------------------------------------------------- presença
def _esfera(n, seed):
    """Pontos numa esfera: (x, y, z, brilho) — densos, com profundidade."""
    rng = random.Random(seed); pts = []
    for _ in range(n):
        u, v = rng.uniform(-1, 1), rng.uniform(0, 2 * math.pi)
        r = math.sqrt(max(0.0, 1 - u * u))
        pts.append((r * math.cos(v), u, r * math.sin(v), rng.random()))
    return pts


_ORBE = _esfera(28000, 7)
_POEIRA = [(random.Random(100 + i).uniform(0, W), random.Random(200 + i).uniform(0, H),
            random.Random(300 + i).random()) for i in range(260)]


def _glow(img, cx, cy, raio, cor, alpha):
    # borrão em 1/4 da resolução: mesmo visual, ~16x mais barato
    q = 4
    camada = Image.new("RGBA", (img.width // q, img.height // q), (0, 0, 0, 0))
    ImageDraw.Draw(camada).ellipse([(cx - raio) / q, (cy - raio) / q,
                                    (cx + raio) / q, (cy + raio) / q], fill=cor + (alpha,))
    camada = camada.filter(ImageFilter.GaussianBlur(max(2, raio * 0.55 / q)))
    img.alpha_composite(camada.resize(img.size, Image.BILINEAR))


_PRESENCA_CACHE = {}


def _bolinha(img, cx=CX, cy=CY, raio=305, escala=1.0):
    chave = ("orbe", cx, cy, raio, img.size)
    if len(_PRESENCA_CACHE) > 8: _PRESENCA_CACHE.clear()
    if raio != 305 and chave in _PRESENCA_CACHE:
        img.alpha_composite(_PRESENCA_CACHE[chave])
        return img
    antes = img.copy() if raio != 305 else None
    resultado = _bolinha_desenhar(img, cx, cy, raio, escala)
    if antes is not None:
        from PIL import ImageChops
        _PRESENCA_CACHE[chave] = ImageChops.subtract(resultado, antes)
    return resultado


def _bolinha_desenhar(img, cx=CX, cy=CY, raio=305, escala=1.0):
    """Bolinha roxa densa igual à foto: núcleo claro deslocado, borda que
    dissolve, anéis finos em volta. Pontos de 1px em lotes por cor."""
    _glow(img, cx, cy, int(raio * 1.35), (76, 29, 149), 150)
    _glow(img, cx - raio * 0.20, cy - raio * 0.16, int(raio * 0.60), (140, 100, 255), 185)
    d = ImageDraw.Draw(img)
    for gr, a in [(1.32, 46), (1.21, 66), (1.10, 88)]:
        r = raio * gr
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(167, 139, 250, a), width=1)
    # luz vindo do alto-esquerda, como na referência
    lx, ly, lz = -0.45, -0.55, 0.70
    lotes = {}
    for px, py, pz, rnd in _ORBE:
        # borda que dissolve (foto aprovada), sem círculo duro
        dist = math.sqrt(px * px + py * py)
        if dist > 0.82 and rnd > max(0.0, 1.0 - (dist - 0.82) * 4.2):
            continue
        rr = raio * (0.96 + 0.07 * rnd)
        x, y = cx + px * rr, cy + py * rr
        luz = max(0.0, px * lx + py * ly + pz * lz)
        brilho = 0.42 + 1.05 * (luz ** 1.15) * (0.60 + 0.40 * rnd)
        if pz < -0.25:  # fundo da esfera quase some: profundidade
            brilho *= 0.45
        nivel = min(9, int(brilho * 10))
        lotes.setdefault(nivel, []).append((x, y))
    cores = [(46, 24, 110), (66, 38, 160), (84, 52, 205), (102, 68, 238), (120, 86, 250),
             (140, 108, 252), (162, 134, 253), (186, 162, 254), (212, 194, 254), (240, 236, 255)]
    for nivel, pontos in lotes.items():
        d.point(pontos, fill=cores[nivel] + (255,))
        if nivel >= 5:  # 2px nos brilhantes: não somem ao reduzir pra janela
            d.point([(x + 1, y) for x, y in pontos], fill=cores[nivel] + (255,))
            d.point([(x, y + 1) for x, y in pontos], fill=cores[nivel] + (255,))
    return img


def _rosto(img, cx=CX, cy=CY):
    """Rosto grafite/dourado AFASTADO: a presença aprovada (embutida)
    recortada, menor e com borda que dissolve no fundo — nunca o oval
    gigante achatado da 1.0.8."""
    base = None
    try:
        from .assets_data import DADOS
        base = Image.open(io.BytesIO(DADOS["presenca.jpg"])).convert("RGBA")
    except Exception:
        p = ASSETS / "presenca.jpg"
        if p.exists():
            base = Image.open(p).convert("RGBA")
    _glow(img, cx, cy, 470, (52, 42, 24), 90)
    d = ImageDraw.Draw(img)
    for gr, a in [(1.32, 26), (1.21, 38), (1.10, 52)]:
        r = 335 * gr
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(196, 164, 110, a), width=1)
    if base is None:
        return _bolinha(img, cx, cy)
    # recorta só o rosto (sem o "OUVINDO" da imagem) e afasta: 72% do tamanho
    recorte = base.crop((420, 70, 1220, 905))
    nw, nh = int(recorte.width * 0.80), int(recorte.height * 0.80)
    recorte = recorte.resize((nw, nh), Image.LANCZOS)
    mascara = Image.new("L", (nw, nh), 0)
    ImageDraw.Draw(mascara).ellipse([nw * 0.04, nh * 0.01, nw * 0.96, nh * 0.99], fill=255)
    mascara = mascara.filter(ImageFilter.GaussianBlur(70))
    img.paste(recorte, (int(cx - nw / 2), int(cy - nh / 2) + 6), mascara)
    # poeira dourada ao redor, contida
    rng = random.Random(11); pontos = []
    for _ in range(420):
        ang, dist = rng.uniform(0, 2 * math.pi), rng.gauss(315, 60)
        pontos.append((cx + dist * math.cos(ang), cy + dist * math.sin(ang) * 1.08))
    ImageDraw.Draw(img).point(pontos, fill=(217, 164, 65, 130))
    return img


_FUNDO_CACHE = {}


def _fundo(tema):
    if tema in _FUNDO_CACHE:
        return _FUNDO_CACHE[tema].copy()
    img = _fundo_novo(tema)
    _FUNDO_CACHE[tema] = img
    return img.copy()


def _fundo_novo(tema):
    if tema == "rosto":
        img = Image.new("RGBA", (W, H), (9, 9, 11, 255))
        _glow(img, CX, CY, 640, (34, 32, 40), 120)
        return _rosto(img)
    img = Image.new("RGBA", (W, H), (7, 6, 13, 255))
    _glow(img, CX, CY, 700, (30, 18, 62), 130)
    d = ImageDraw.Draw(img)
    d.point([(x, y) for x, y, r in _POEIRA if r > 0.55], fill=(150, 130, 220, 70))
    return _bolinha(img)


def icone(tamanho=512):
    """Ícone do Nexus: a bolinha roxa em fundo escuro arredondado."""
    img = Image.new("RGBA", (tamanho, tamanho), (0, 0, 0, 0))
    fundo = Image.new("RGBA", (tamanho, tamanho), (0, 0, 0, 0))
    ImageDraw.Draw(fundo).rounded_rectangle([0, 0, tamanho, tamanho],
                                            tamanho // 5, fill=(10, 8, 20, 255))
    img.alpha_composite(fundo)
    # desenha a bolinha numa tela 1920 e recorta o centro: mesmo desenho da foto
    tela = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _bolinha(tela, CX, CY, 335)
    lado = 980
    recorte = tela.crop((CX - lado // 2, CY - lado // 2, CX + lado // 2, CY + lado // 2))
    recorte = recorte.resize((tamanho, tamanho), Image.LANCZOS)
    mascara = Image.new("L", (tamanho, tamanho), 0)
    ImageDraw.Draw(mascara).rounded_rectangle([0, 0, tamanho, tamanho], tamanho // 5, fill=255)
    img.paste(recorte, (0, 0), mascara)
    return img



_LOGO_CACHE = {}

def logo(tamanho=64):
    """Logo original do Nexus: orbe roxa de partículas com anel, fundo transparente."""
    if tamanho in _LOGO_CACHE:
        return _LOGO_CACHE[tamanho].copy()
    img = Image.new("RGBA", (tamanho, tamanho), (0, 0, 0, 0))
    tela = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _bolinha(tela, CX, CY, 335)
    lado = 980
    recorte = tela.crop((CX - lado // 2, CY - lado // 2, CX + lado // 2, CY + lado // 2))
    img.alpha_composite(recorte.resize((tamanho, tamanho), Image.LANCZOS))
    if len(_LOGO_CACHE) > 6: _LOGO_CACHE.clear()
    _LOGO_CACHE[tamanho] = img
    return img.copy()

# ---------------------------------------------------------------- painéis
_SOMBRA_CACHE = {}


def _panel(img, x, y, w, h, acento):
    if (w, h) not in _SOMBRA_CACHE:
        sh = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([30, 38, 30 + w, 38 + h], 12, fill=(0, 0, 0, 150))
        _SOMBRA_CACHE[(w, h)] = sh.filter(ImageFilter.GaussianBlur(14))
    img.alpha_composite(_SOMBRA_CACHE[(w, h)], (x - 30, y - 30))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x, y, x + w, y + h], 12, fill=(15, 16, 23, 228),
                        outline=(58, 60, 74, 255), width=1)
    d.line([x + 14, y + 1, x + w - 14, y + 1], fill=(255, 255, 255, 46), width=1)
    for cx, sx in [(x, 1), (x + w, -1)]:  # cantos em L, só no topo (foto aprovada)
        d.line([cx, y + 16, cx, y], fill=acento[:3] + (170,), width=2)
        d.line([cx, y, cx + sx * 16, y], fill=acento[:3] + (170,), width=2)
    return d


def _head(d, x, y, num, title, acento):
    d.text((x, y), num, font=mono(13), fill=acento)
    tracked(d, (x + 38, y), title, font("SemiBold", 13), INK, tracking=2.2)


def _check(d, x, y, text, acento, size=15):
    d.ellipse([x, y, x + 20, y + 20], outline=(150, 158, 182, 220), width=2)
    d.line([(x + 5, y + 10), (x + 9, y + 14)], fill=acento, width=2)
    d.line([(x + 9, y + 14), (x + 16, y + 6)], fill=acento, width=2)
    d.text((x + 32, y - 1), text, font=font("Regular", size), fill=INK)


def _bar(d, x, y, w, frac, acento=None):
    d.rounded_rectangle([x, y, x + w, y + 4], 2, fill=(44, 46, 58, 255))
    cor = acento if acento else (170, 176, 196, 255)
    d.rounded_rectangle([x, y, x + max(6, w * frac), y + 4], 2, fill=cor)


# regiões clicáveis da tela principal (coordenadas 1920x1200)
REGIOES_PRINCIPAL = {
    "config": (1610, 82, 1868, 124),
    "pilot": (1248, 768, 1444, 850),
    "formas": (1460, 768, 1656, 850),
    "seguranca": (1672, 768, 1868, 850),
}


def scene(tema="orbe", estado="OUVINDO", hora="13:19", cerebro="conectado", data="", hoje=None):
    """Tela principal igual à foto aprovada, no estilo de cada modo."""
    tema = "rosto" if tema == "rosto" else "orbe"
    acento = ACC if tema == "rosto" else ROXO
    img = _fundo(tema)
    d = ImageDraw.Draw(img)

    img.alpha_composite(logo(88), (36, 22)); d = ImageDraw.Draw(img)
    tracked(d, (132, 42), "NEXUS", font("SemiBold", 30), INK, tracking=10)
    tracked(d, (134, 88), "PRESENÇA QUE ESCUTA · SÓ RESPONDE A VOCÊ", font("Regular", 11), FAINT, tracking=2.2)
    tracked(d, (1868, 40), hora, font("Light", 30), INK, tracking=1, anchor="ra")
    dd = _panel(img, 1610, 82, 258, 42, acento)
    dd.ellipse([1632, 97, 1644, 109], fill=acento)
    tracked(dd, (1656, 93), "CONFIGURAÇÕES", font("SemiBold", 13), INK, tracking=1.6)

    dd = _panel(img, 52, 168, 348, 178, acento); _head(dd, 76, 190, "01", "NÚCLEO", acento)
    for i, (a, b, f) in enumerate([("Cérebro", cerebro, .92), ("Memória", "local", .84),
                                   ("Formas", "24 prontas", .72)]):
        y = 232 + i * 38
        dd.text((76, y), a, font=font("Regular", 16), fill=MUT)
        tracked(dd, (376, y), b, font("Regular", 15), INK if i or cerebro == "conectado" else acento, anchor="ra")
        _bar(dd, 76, y + 24, 300, f)
    dd = _panel(img, 52, 362, 348, 164, acento); _head(dd, 76, 384, "02", "DIAGNÓSTICO", acento)
    for i, t in enumerate(["Identidade: é você", "Voz pronta, só a sua", "Pilot confirma com “sim”"]):
        _check(dd, 76, 426 + i * 34, t, acento)
    dd = _panel(img, 52, 542, 348, 176, acento); _head(dd, 76, 564, "03", "REGISTRO DE VOZ", acento)
    dd.text((76, 604), "“Nexus, abre a loja", font=font("Regular", 19), fill=INK)
    dd.text((76, 632), "e confere os vídeos”", font=font("Regular", 19), fill=INK)
    rng = random.Random(8)
    for i in range(42):
        hh = 4 + 16 * abs(math.sin(i * .55)) * rng.uniform(.45, 1)
        x = 76 + i * 7
        dd.line([x, 692 - hh / 2, x, 692 + hh / 2],
                fill=acento if i % 9 == 0 else SLATE, width=2)
    dd = _panel(img, 52, 734, 348, 132, acento); _head(dd, 76, 756, "04", "CONTROLE", acento)
    dd.text((76, 798), "Esc  Esc", font=mono(16), fill=acento)
    tracked(dd, (376, 798), "para tudo", font("Regular", 15), MUT, anchor="ra")
    dd.text((76, 830), "Senha / cartão", font=font("Regular", 15), fill=MUT)
    tracked(dd, (376, 830), "nunca digita", font("Regular", 15), INK, anchor="ra")

    dd = _panel(img, 1248, 168, 620, 392, acento); _head(dd, 1280, 192, "05", "AÇÃO NA TELA", acento)
    steps = [("Conferindo a tela", "FEITO", True), ("Abrindo a loja", "FEITO", True),
             ("Lendo os vídeos", "AGORA", False), ("Esperando seu “sim”", "SEGURO", False)]
    for i, (t, st, done) in enumerate(steps):
        y = 244 + i * 72
        if i < 3:
            dd.line([1302, y + 44, 1302, y + 72], fill=(255, 255, 255, 45), width=2)
        dd.ellipse([1280, y, 1324, y + 44], outline=SLATE if done else acento, width=2)
        if done:
            dd.line([(1292, y + 22), (1300, y + 30)], fill=acento, width=3)
            dd.line([(1300, y + 30), (1314, y + 14)], fill=acento, width=3)
        else:
            dd.text((1302, y + 8), str(i + 1), font=font("SemiBold", 20), fill=acento, anchor="ma")
        dd.text((1352, y + 7), t, font=font("SemiBold" if i >= 2 else "Regular", 21), fill=INK)
        tracked(dd, (1836, y + 12), st, mono(12), acento if i >= 2 else SLATE, anchor="ra")
    fundo_barra = (52, 43, 29, 255) if tema == "rosto" else (43, 32, 84, 255)
    dd.rounded_rectangle([1280, 512, 1836, 542], 6, fill=fundo_barra,
                         outline=acento[:3] + (110,), width=1)
    tracked(dd, (1558, 519), "NADA É ENVIADO SEM VOCÊ CONFIRMAR", mono(12), acento, tracking=1, anchor="ma")

    dd = _panel(img, 1248, 576, 620, 176, acento); _head(dd, 1280, 598, "06", "SEU DIA", acento)
    dd.text((1280, 638), saudacao(hora) + ". Tudo pronto.", font=font("Light", 26), fill=INK)
    if data:
        tracked(dd, (1836, 604), data, font("Regular", 13), FAINT, anchor="ra")
    pico, pico_detalhe = proximo_pico(hora)
    especial, especial_detalhe = proxima_data_especial(hoje)
    for x, a, b in [(1280, pico, pico_detalhe), (1486, hora, "agora, ao vivo"), (1672, especial, especial_detalhe)]:
        dd.text((x, 686), a, font=font("SemiBold", 24), fill=acento)
        dd.text((x, 718), b, font=font("Regular", 13), fill=FAINT)
    _bar(dd, 1280, 744, 556, progresso_pico(hora), acento)
    for i, (a, b) in enumerate([("Pilot", "clique por mim"), ("Formas", "bolinha ou rosto"),
                                ("Segurança", "só a sua voz")]):
        x = 1248 + i * 212; dd = _panel(img, x, 768, 196, 82, acento)
        dd.text((x + 98, 786), a, font=font("SemiBold", 20), fill=INK, anchor="ma")
        dd.text((x + 98, 816), b, font=font("Regular", 13), fill=FAINT, anchor="ma")

    d = ImageDraw.Draw(img)
    tracked(d, (470, 982), "FALE NATURALMENTE · SEM CAIXA DE ESCREVER · SEM PERGUNTAS PRONTAS",
            font("Regular", 11), FAINT, tracking=1.6)
    dd = _panel(img, 452, 1012, 1416, 140, acento)
    tracked(dd, (484, 1032), "LOG", mono(12), acento, tracking=2)
    terceira = ("aguardando confirmação para continuar" if cerebro == "conectado"
                else "cérebro ainda não configurado — toque em CONFIGURAÇÕES")
    for i, t in enumerate([f"[{hora}:02] voz reconhecida — dono confirmado",
                           f"[{hora}:04] tela lida localmente · nenhum print saiu do PC",
                           f"[{hora}:06] " + terceira]):
        dd.text((484, 1062 + i * 28), t, font=mono(14), fill=MUT)
    d = ImageDraw.Draw(img)
    d.ellipse([743, 923, 753, 933], fill=acento)
    tracked(d, (823, 918), estado, font("SemiBold", 14), INK, tracking=4, anchor="ma")
    return img.convert("RGB")


# ---------------------------------------------------------------- entrada
_ENTRADA_PTS = None
_ENTRADA_FUNDO = {}


def _entrada_pts():
    global _ENTRADA_PTS
    if _ENTRADA_PTS is None:
        rng = random.Random(7)
        pts = []
        for px, py, pz, rnd in _ORBE[::7]:  # 4.000 partículas: leve e denso
            ang, dist = rng.uniform(0, 2 * math.pi), rng.uniform(520, 980)
            pts.append((960 + dist * math.cos(ang), 460 + dist * math.sin(ang) * 0.72,
                        960 + px * 300, 460 + py * 300, pz, rnd, rng.uniform(0, 0.35)))
        _ENTRADA_PTS = pts
    return _ENTRADA_PTS


def _ease(t):
    return 1 - (1 - t) ** 3


def entrada(t, tema="orbe", escala=1.0):
    """Tela de entrada original Nexus: partículas se
    formando na presença, anel de carregamento, NEXUS surgindo.
    Renderiza direto no tamanho da janela (escala) — sem resize por frame."""
    t = max(0.0, min(1.0, t)); e = escala
    acento = ACC if tema == "rosto" else ROXO
    chave = (tema, int(t * 12), round(e, 3))
    if len(_ENTRADA_FUNDO) > 26: _ENTRADA_FUNDO.clear()
    if chave not in _ENTRADA_FUNDO:
        fundo = Image.new("RGBA", (int(W * e), int(H * e)),
                          (6, 5, 11, 255) if tema != "rosto" else (8, 8, 10, 255))
        _glow(fundo, 960 * e, 460 * e, int((220 + 400 * _ease(t)) * e),
              (76, 29, 149) if tema != "rosto" else (52, 42, 24), int(40 + 90 * t))
        _ENTRADA_FUNDO[chave] = fundo
    img = _ENTRADA_FUNDO[chave].copy()
    d = ImageDraw.Draw(img)
    lotes = {}
    for x0, y0, x1, y1, pz, rnd, atraso in _entrada_pts():
        p = _ease(max(0.0, min(1.0, (t - atraso) / max(0.01, 0.78 - atraso))))
        x, y = (x0 + (x1 - x0) * p) * e, (y0 + (y1 - y0) * p) * e
        nivel = min(9, int((0.35 + 0.85 * p) * (0.55 + 0.45 * rnd) * 10))
        lotes.setdefault(nivel, []).append((x, y))
    if tema == "rosto":
        cores = [(40, 30, 14), (66, 48, 20), (92, 66, 26), (118, 86, 34), (144, 106, 44),
                 (170, 128, 56), (196, 150, 72), (218, 178, 98), (236, 205, 140), (250, 232, 190)]
    else:
        cores = [(46, 24, 110), (66, 38, 160), (84, 52, 205), (102, 68, 238), (120, 86, 250),
                 (140, 108, 252), (162, 134, 253), (186, 162, 254), (212, 194, 254), (240, 236, 255)]
    for nivel, pontos in lotes.items():
        d.point(pontos, fill=cores[nivel] + (255,))
        d.point([(x + 1, y) for x, y in pontos], fill=cores[nivel] + (255,))
        d.point([(x, y + 1) for x, y in pontos], fill=cores[nivel] + (255,))
    for gr, a in [(1.32, 40), (1.21, 60), (1.10, 84)]:
        r = 300 * gr * e
        d.ellipse([960 * e - r, 460 * e - r, 960 * e + r, 460 * e + r],
                  outline=acento[:3] + (a,), width=1)
    r = 300 * 1.21 * e
    d.arc([960 * e - r, 460 * e - r, 960 * e + r, 460 * e + r], start=-90,
          end=-90 + 360 * _ease(t), fill=acento[:3] + (235,), width=max(2, int(3 * e)))
    alfa = int(255 * max(0.0, min(1.0, (t - 0.35) / 0.4)))
    if alfa > 0:
        f = alfa / 255
        cor_nome = tuple(int(c * f + 8 * (1 - f)) for c in INK[:3]) + (255,)
        cor_sub = tuple(int(c * f + 8 * (1 - f)) for c in FAINT[:3]) + (255,)
        tracked(d, (960 * e, 884 * e), "NEXUS", font("SemiBold", max(12, int(54 * e))),
                cor_nome, tracking=(34 - 16 * _ease(t)) * e, anchor="ma")
        tracked(d, (960 * e, 958 * e), "PRESENÇA QUE ESCUTA · SÓ RESPONDE A VOCÊ",
                font("Regular", max(8, int(13 * e))), cor_sub, tracking=3 * e, anchor="ma")
    etapas = ["NÚCLEO", "MEMÓRIA LOCAL", "VOZ", "PRESENÇA"]
    etapa = etapas[min(3, int(t * 4))]
    d.rounded_rectangle([750 * e, 1018 * e, 1170 * e, 1022 * e], 2, fill=(44, 46, 58, 255))
    d.rounded_rectangle([750 * e, 1018 * e, (750 + 420 * _ease(t)) * e, 1022 * e], 2, fill=acento)
    tracked(d, (960 * e, 1038 * e), etapa if t < 1 else "PRONTO",
            mono(max(8, int(12 * e))), acento, tracking=3 * e, anchor="ma")
    return img.convert("RGB")


# ---------------------------------------------------------------- config
ABAS = ("Cérebro", "Temas", "Vozes", "Segurança", "Atualizar")
# regiões clicáveis das configurações (1920x1200); app.py usa as mesmas
REGIOES_CONFIG = {"voltar": (1610, 52, 1868, 104)}
for _i, _aba in enumerate(ABAS):
    REGIOES_CONFIG[f"aba:{_aba}"] = (52 + _i * 252, 150, 52 + _i * 252 + 232, 212)


def _toggle(d, x, y, ligado, acento):
    d.rounded_rectangle([x, y, x + 64, y + 32], 16,
                        fill=acento[:3] + (255,) if ligado else (42, 45, 56, 255))
    bx = x + 36 if ligado else x + 4
    d.ellipse([bx, y + 4, bx + 24, y + 28], fill=(255, 255, 255, 255))


def _botao(d, x, y, w, h, texto, acento, principal=False):
    if principal:
        d.rounded_rectangle([x, y, x + w, y + h], 10, fill=acento[:3] + (255,))
        cor = (16, 12, 28, 255) if acento == ROXO else (26, 20, 8, 255)
    else:
        d.rounded_rectangle([x, y, x + w, y + h], 10, fill=(22, 24, 33, 255),
                            outline=(255, 255, 255, 52), width=1)
        cor = INK
    d.text((x + w / 2, y + h / 2 - 11), texto, font=font("SemiBold", 17), fill=cor, anchor="ma")
    return (x, y, x + w, y + h)


def config_scene(aba, cfg, status="", versao="1.0.12", provedor_nomes=(), vozes=(),
                 progresso=None):
    """Configurações no mesmo nível da foto: vidro fumê, abas, sem cara
    de formulário. Devolve (imagem, regiões clicáveis extras)."""
    tema = cfg.get("tema") or "orbe"
    acento = ACC if tema == "rosto" else ROXO
    img = Image.new("RGBA", (W, H), (7, 6, 13, 255) if tema != "rosto" else (9, 9, 11, 255))
    _glow(img, 1500, 240, 560, (76, 29, 149) if tema != "rosto" else (52, 42, 24), 70)
    _glow(img, 240, 1080, 520, (40, 24, 92) if tema != "rosto" else (40, 34, 20), 60)
    d = ImageDraw.Draw(img)
    d.point([(x, y) for x, y, r in _POEIRA if r > 0.6], fill=acento[:3] + (60,))
    img.alpha_composite(logo(88), (36, 26)); d = ImageDraw.Draw(img)
    tracked(d, (132, 46), "NEXUS", font("SemiBold", 30), INK, tracking=10)
    tracked(d, (134, 92), "CONFIGURAÇÕES", font("Regular", 12), FAINT, tracking=3.2)
    regioes = dict(REGIOES_CONFIG)
    dd = _panel(img, 1610, 52, 258, 52, acento)
    tracked(dd, (1739, 67), "←  VOLTAR", font("SemiBold", 15), INK, tracking=2, anchor="ma")
    # abas
    for nome in ABAS:
        x0, y0, x1, y1 = REGIOES_CONFIG[f"aba:{nome}"]
        ativa = nome == aba
        d.rounded_rectangle([x0, y0, x1, y1], 12,
                            fill=acento[:3] + (255,) if ativa else (18, 20, 28, 235),
                            outline=acento[:3] + (200,) if ativa else (255, 255, 255, 40), width=1)
        cor = (16, 12, 28, 255) if ativa and acento == ROXO else (26, 20, 8, 255) if ativa else MUT
        d.text(((x0 + x1) / 2, y0 + 18), nome, font=font("SemiBold", 19), fill=cor, anchor="ma")
    # painel principal + lateral
    dd = _panel(img, 52, 244, 1180, 884, acento)
    dl = _panel(img, 1272, 244, 596, 884, acento)
    # lateral: presença atual + resumo
    if tema == "rosto":
        _rosto(img, 1570, 520)
    else:
        _bolinha(img, 1570, 520, 205)
    dl = ImageDraw.Draw(img)
    tracked(dl, (1570, 788), "BOLINHA ROXA" if tema != "rosto" else "ROSTO DOURADO",
            font("SemiBold", 15), INK, tracking=3, anchor="ma")
    dl.text((1570, 820), "tema principal" if tema != "rosto" else "tema alternativo",
            font=font("Regular", 14), fill=FAINT, anchor="ma")
    linhas = [("Versão", versao), ("Dados", "só neste PC"),
              ("Pilot", "só com o seu “sim”"), ("Senha / cartão", "nunca digita")]
    for i, (a, b) in enumerate(linhas):
        y = 884 + i * 52
        dl.line([1320, y - 14, 1820, y - 14], fill=(255, 255, 255, 26), width=1)
        dl.text((1320, y), a, font=font("Regular", 15), fill=MUT)
        tracked(dl, (1820, y), b, font("Regular", 15), INK, anchor="ra")

    x, y = 108, 292
    if aba == "Cérebro":
        dd.text((x, y), "Escolha o cérebro", font=font("Light", 34), fill=INK)
        dd.text((x, y + 50), "A chave fica só neste PC, fora do programa. Atualizar não apaga nada.",
                font=font("Regular", 16), fill=FAINT)
        atual = cfg.get("provedor")
        for i, (pid, nome, detalhe) in enumerate(provedor_nomes):
            cy = y + 104 + i * 70
            sel = pid == atual
            dd.rounded_rectangle([x, cy, x + 1068, cy + 58], 12,
                                 fill=(44, 33, 86, 255) if sel and acento == ROXO else (62, 50, 30, 255) if sel else (20, 22, 31, 255),
                                 outline=acento[:3] + (255,) if sel else (255, 255, 255, 36),
                                 width=2 if sel else 1)
            dd.text((x + 28, cy + 16), nome, font=font("SemiBold", 21), fill=INK)
            tracked(dd, (x + 1000, cy + 20), detalhe, font("Regular", 15), MUT, anchor="ra")
            if sel:
                dd.text((x + 1032, cy + 14), "✓", font=font("SemiBold", 24), fill=acento)
            regioes[f"provedor:{pid}"] = (x, cy, x + 1068, cy + 58)
        fy = y + 104 + len(provedor_nomes) * 70 + 14
        dd.text((x, fy), "Sua chave (mascarada, fica só neste PC)", font=font("Regular", 15), fill=MUT)
        dd.rounded_rectangle([x, fy + 30, x + 1068, fy + 88], 10, fill=(10, 11, 17, 255),
                             outline=(255, 255, 255, 52), width=1)
        regioes["campo:chave"] = (x + 16, fy + 40, x + 1052, fy + 78)
        dd.text((x, fy + 104), "Modelo (vazio = melhor padrão)", font=font("Regular", 15), fill=MUT)
        dd.rounded_rectangle([x, fy + 134, x + 1068, fy + 192], 10, fill=(10, 11, 17, 255),
                             outline=(255, 255, 255, 52), width=1)
        regioes["campo:modelo"] = (x + 16, fy + 144, x + 1052, fy + 182)
        regioes["testar"] = _botao(dd, x, fy + 216, 240, 56, "Testar chave", acento)
        regioes["salvar"] = _botao(dd, x + 264, fy + 216, 240, 56, "Salvar", acento, True)
        if status:
            dd.text((x + 532, fy + 232), status, font=font("Regular", 16), fill=acento)
    elif aba == "Temas":
        dd.text((x, y), "Como o Nexus aparece", font=font("Light", 34), fill=INK)
        dd.text((x, y + 50), "Dois modos, nos estilos aprovados. Troca na hora e fica salvo.",
                font=font("Regular", 16), fill=FAINT)
        for i, (tid, nome, detalhe) in enumerate([("orbe", "Bolinha roxa", "principal · partículas roxas"),
                                                  ("rosto", "Rosto dourado", "alternativo · afastado e sério")]):
            cx0 = x + i * 548
            sel = tema == tid
            dd.rounded_rectangle([cx0, y + 118, cx0 + 520, y + 618], 16,
                                 fill=(18, 19, 27, 255),
                                 outline=acento[:3] + (255,) if sel else (255, 255, 255, 36),
                                 width=3 if sel else 1)
            if tid == "orbe":
                _bolinha(img, cx0 + 260, y + 330, 168)
            else:
                _rosto(img, cx0 + 260, y + 330)
            dd = ImageDraw.Draw(img)
            dd.text((cx0 + 260, y + 532), nome, font=font("SemiBold", 24), fill=INK, anchor="ma")
            dd.text((cx0 + 260, y + 568), detalhe, font=font("Regular", 15), fill=FAINT, anchor="ma")
            if sel:
                dd.text((cx0 + 484, y + 136), "✓", font=font("SemiBold", 28), fill=acento)
            regioes[f"tema:{tid}"] = (cx0, y + 118, cx0 + 520, y + 618)
        dd.text((x, y + 664), "A tela de entrada usa o mesmo modo escolhido.",
                font=font("Regular", 16), fill=MUT)
    elif aba == "Vozes":
        dd.text((x, y), "Voz do Nexus", font=font("Light", 34), fill=INK)
        dd.text((x, y + 50), "Vozes locais e grátis, sem conta e sem chave. Toque em Ouvir e escolha.",
                font=font("Regular", 16), fill=FAINT)
        atual = cfg.get("voz") or "faber"
        for i, (vid, nome, detalhe) in enumerate(vozes):
            cy = y + 112 + i * 104
            sel = vid == atual
            dd.rounded_rectangle([x, cy, x + 1068, cy + 88], 12,
                                 fill=(44, 33, 86, 255) if sel and acento == ROXO else (62, 50, 30, 255) if sel else (20, 22, 31, 255),
                                 outline=acento[:3] + (255,) if sel else (255, 255, 255, 36),
                                 width=2 if sel else 1)
            dd.text((x + 28, cy + 14), nome, font=font("SemiBold", 22), fill=INK)
            dd.text((x + 28, cy + 48), detalhe, font=font("Regular", 15), fill=FAINT)
            regioes[f"ouvir:{vid}"] = _botao(dd, x + 812, cy + 16, 228, 56, "Ouvir", acento, sel)
            regioes[f"voz:{vid}"] = (x, cy, x + 796, cy + 88)
        ty = y + 112 + len(vozes) * 104 + 26
        for rotulo, chave in [("Iniciar com o PC e ficar em segundo plano", "autostart"),
                              ("Fechar a janela mantém o Nexus acordado (atalho Ctrl+Alt+N)", "segundo_plano"),
                              ("Só responder à minha voz (Voice ID)", "voice_id")]:
            dd.text((x, ty + 2), rotulo, font=font("Regular", 17), fill=INK)
            _toggle(dd, x + 1004, ty, bool(cfg.get(chave)), acento)
            regioes[f"toggle:{chave}"] = (x, ty - 6, x + 1068, ty + 42)
            ty += 62
        if status:
            dd.text((x, ty + 8), status, font=font("Regular", 16), fill=acento)
    elif aba == "Segurança":
        dd.text((x, y), "Segurança", font=font("Light", 34), fill=INK)
        regras = [("Pilot só com “sim”", "Nada é clicado ou enviado sem você confirmar."),
                  ("Senha e cartão", "O Nexus nunca digita senha nem número de cartão."),
                  ("WhatsApp e e-mail", "Nunca envia mensagem sozinho."),
                  ("Esc Esc", "Para tudo na hora."),
                  ("Seus dados", "E-mail, memória, chave, voz e tema ficam fora do programa.")]
        for i, (a, b) in enumerate(regras):
            cy = y + 104 + i * 96
            _check(dd, x, cy + 4, a, acento, 20)
            dd.text((x + 32, cy + 40), b, font=font("Regular", 15), fill=FAINT)
        regioes["encerrar"] = _botao(dd, x, y + 612, 340, 56, "Encerrar de verdade", acento)
        if status:
            dd.text((x + 372, y + 628), status, font=font("Regular", 16), fill=acento)
    else:  # Atualizar
        dd.text((x, y), "Atualizar pelo próprio app", font=font("Light", 34), fill=INK)
        dd.text((x, y + 50), f"Você está na versão {versao}. A atualização troca só o programa —",
                font=font("Regular", 16), fill=FAINT)
        dd.text((x, y + 76), "e-mail, memória, chave, voz e tema ficam guardados neste PC.",
                font=font("Regular", 16), fill=FAINT)
        regioes["verificar"] = _botao(dd, x, y + 132, 320, 60, "Verificar atualização", acento, True)
        if status:
            dd.text((x, y + 224), status, font=font("Regular", 19), fill=INK)
        if progresso is not None:
            _bar(dd, x, y + 292, 1068, max(0.0, min(1.0, progresso)), acento)
            dd.text((x, y + 312), f"Baixando… {int(progresso * 100)}%",
                    font=mono(15), fill=acento)
        dd.text((x, y + 420), "Quando sair versão nova, ela aparece aqui. É só tocar,",
                font=font("Regular", 16), fill=MUT)
        dd.text((x, y + 448), "esperar baixar e o Nexus reabre já atualizado.",
                font=font("Regular", 16), fill=MUT)
    return img.convert("RGB"), regioes


def modal_pilot(acao, tema="orbe"):
    """Confirmação do Pilot desenhada no estilo do app (sem janela feia)."""
    acento = ACC if tema == "rosto" else ROXO
    img = Image.new("RGBA", (W, H), (5, 5, 9, 255))
    _glow(img, CX, 560, 560, (76, 29, 149) if tema != "rosto" else (52, 42, 24), 90)
    if tema == "rosto":
        _rosto(img, CX, 430)
    else:
        _bolinha(img, CX, 430, 240)
    dd = _panel(img, 560, 716, 800, 300, acento)
    tracked(dd, (CX, 752), "PILOT SEGURO", font("SemiBold", 14), acento, tracking=3, anchor="ma")
    dd.text((CX, 796), "Posso " + acao + "?", font=font("Light", 30), fill=INK, anchor="ma")
    dd.text((CX, 844), "Nada é enviado sem você confirmar.", font=font("Regular", 16),
            fill=FAINT, anchor="ma")
    regioes = {"sim": _botao(dd, 700, 896, 240, 64, "Sim, pode", acento, True),
               "nao": _botao(dd, 980, 896, 240, 64, "Não", acento)}
    return img.convert("RGB"), regioes
