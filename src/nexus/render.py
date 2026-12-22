import math,random
from PIL import Image,ImageDraw,ImageFilter,ImageFont
W,H=1600,1000
BG=(10,9,16);PANEL=(19,17,28);LINE=(84,70,120);AMBER=(168,140,255);TXT=(232,230,226);MUT=(150,148,145)
def font(sz,bold=False,mono=False):
    paths=(["/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"] if mono else
      ["/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if bold else
      ["/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"])
    for p in paths:
        try:return ImageFont.truetype(p,sz)
        except Exception:pass
    return ImageFont.load_default()
def spaced(d,xy,text,f,fill,sp=6):
    x,y=xy
    for ch in text:d.text((x,y),ch,font=f,fill=fill);x+=d.textlength(ch,font=f)+sp
    return x
def panel(d,box,num,title):
    x0,y0,x1,y1=box;d.rounded_rectangle(box,10,fill=PANEL,outline=(58,56,52),width=1)
    for cx,cy,sx,sy in [(x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)]:
        d.line([(cx,cy+12*sy),(cx,cy),(cx+12*sx,cy)],fill=AMBER,width=2)
    d.text((x0+22,y0+16),num,font=font(15,mono=True),fill=AMBER)
    spaced(d,(x0+58,y0+16),title,font(15,True),TXT,4)
def face(img,cx,cy,R,t=0):
    """Tema principal: presença séria, bonita e acolhedora (rosto realista embutido),
    bordas desvanecendo no fundo escuro. Sem máscara, sem caveira, sem olhos vazios."""
    from pathlib import Path
    asset=Path(__file__).with_name("assets")/"rosto.jpg"
    if not asset.exists():
        orb(img,cx,cy,int(R*.82),t);return
    foto=Image.open(asset).convert("RGB")
    alt=int(R*1.55);larg=int(alt*foto.width/foto.height)
    foto=foto.resize((larg,alt),Image.LANCZOS).convert("RGBA")
    # máscara elíptica suave: some nas bordas, rosto intacto no centro
    masc=Image.new("L",(larg,alt),0);md=ImageDraw.Draw(masc)
    md.ellipse([larg*.04,alt*.015,larg*.96,alt*.985],fill=255)
    masc=masc.filter(ImageFilter.GaussianBlur(46))
    foto.putalpha(masc)
    img.alpha_composite(foto,(cx-larg//2,cy-int(alt*.47)))

def orb(img,cx,cy,R,t=0):
    """Tema principal: orbe roxa cinematográfica séria — nuvem de partículas
    violeta com núcleo quente contido, rim light e sombra. Sem rosto."""
    rnd=random.Random(23)
    # halo difuso atrás
    halo=Image.new("RGBA",img.size,(0,0,0,0));hd=ImageDraw.Draw(halo)
    for i in range(46):
        rr=R*(1.55-i*0.012);hd.ellipse([cx-rr,cy-rr,cx+rr,cy+rr],fill=(88,52,190,4))
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(42)))
    layer=Image.new("RGBA",img.size,(0,0,0,0));d=ImageDraw.Draw(layer)
    # clusters p/ vazios escuros (não bola de glitter uniforme)
    clusters=[(rnd.uniform(-.62,.62),rnd.uniform(-.62,.62),rnd.uniform(.18,.42)) for _ in range(26)]
    for i in range(34000):
        if rnd.random()<0.72:
            gx,gy,gs=rnd.choice(clusters);x=rnd.gauss(gx,gs*.55);y=rnd.gauss(gy,gs*.55)
        else:
            a=rnd.uniform(0,2*math.pi);r=math.sqrt(rnd.random());x,y=math.cos(a)*r,math.sin(a)*r
        r2=x*x+y*y
        if r2>1:continue
        z=math.sqrt(1-r2)
        light=max(0.0,(-x*.55-y*.75+z*.35))  # luz canto sup. esquerdo
        core=max(0.0,1-math.hypot(x+.14,y+.10)*2.6)  # núcleo deslocado
        base=26+150*light*z+120*core
        cr=int(min(255,base*.62+46*core));cg=int(min(255,base*.46+30*core));cb=int(min(255,base*1.3+52))
        px,py=cx+x*R,cy+y*R;sz=2 if rnd.random()<.85 else 3
        d.ellipse([px,py,px+sz,py+sz],fill=(cr,cg,cb,235))
    # filamentos/sinapses esparsos
    pts=[(cx+rnd.uniform(-.8,.8)*R,cy+rnd.uniform(-.8,.8)*R) for _ in range(90)]
    for a,b in zip(pts,pts[1:]):
        if math.hypot(a[0]-b[0],a[1]-b[1])<R*.42:d.line([a,b],fill=(190,165,255,46),width=1)
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(.6)))
    # terminador de sombra inf. direita + rim light
    sh=Image.new("RGBA",img.size,(0,0,0,0));sd=ImageDraw.Draw(sh)
    for i in range(50):
        rr=R*(1-i/110);sd.ellipse([cx-rr+R*.22,cy-rr+R*.19,cx+rr+R*.22,cy+rr+R*.19],fill=(4,2,12,5))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(34)))
    rim=Image.new("RGBA",img.size,(0,0,0,0));rd=ImageDraw.Draw(rim)
    rd.arc([cx-R,cy-R,cx+R,cy+R],start=118,end=262,fill=(215,195,255,200),width=3)
    rd.ellipse([cx-R,cy-R,cx+R,cy+R],outline=(140,110,230,70),width=2)
    img.alpha_composite(rim.filter(ImageFilter.GaussianBlur(5)))
    # reflexo discreto no chão
    ref=Image.new("RGBA",img.size,(0,0,0,0));fd=ImageDraw.Draw(ref)
    fd.ellipse([cx-R*.72,cy+R*1.06,cx+R*.72,cy+R*1.24],fill=(110,70,220,52))
    img.alpha_composite(ref.filter(ImageFilter.GaussianBlur(26)))
DIAS=("segunda-feira","terça-feira","quarta-feira","quinta-feira","sexta-feira","sábado","domingo")
MESES=("janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro")
def saudacao(hora):
    """Saudação pelo horário real: manhã, tarde ou noite."""
    try:h=int(str(hora).split(":")[0])
    except Exception:h=12
    return "Bom dia" if 5<=h<12 else "Boa tarde" if 12<=h<18 else "Boa noite"
def data_extenso(dt):
    """Data por extenso em português, ex.: terça-feira, 22 de dezembro."""
    return f"{DIAS[dt.weekday()]}, {dt.day} de {MESES[dt.month-1]}"
def scene(tema="orbe",estado="OUVINDO",hora="13:19",cerebro="conectado",data=""):
    img=Image.new("RGBA",(W,H),BG+(255,));d=ImageDraw.Draw(img)
    for rr in (352,378,404):d.ellipse([W/2-rr,470-rr,W/2+rr,470+rr],outline=(52,44,78),width=1)
    if tema=="rosto":face(img,W//2,470,340)
    else:orb(img,W//2,470,296)
    d=ImageDraw.Draw(img)
    spaced(d,(48,38),"NEXUS",font(34,True),TXT,14)
    spaced(d,(50,88),"PRESENÇA QUE ESCUTA · SÓ RESPONDE A VOCÊ",font(12),MUT,3)
    if data:d.text((50,114),data,font=font(14),fill=AMBER)
    d.text((W-150,36),hora,font=font(34),fill=TXT)
    d.rounded_rectangle([W-300,86,W-48,126],8,fill=PANEL,outline=LINE)
    d.ellipse([W-278,100,W-264,114],fill=AMBER);spaced(d,(W-248,97),"PILOT SEGURO",font(14,True),TXT,3)
    # esquerda
    panel(d,(48,150,360,300),"01","NÚCLEO")
    for i,(k,v,p) in enumerate([("Cérebro",cerebro,.92),("Memória","local",.85),("Formas","24 prontas",.98)]):
        y=205+i*34;d.text((72,y),k,font=font(16),fill=MUT);d.text((336-d.textlength(v,font=font(15)),y),v,font=font(15),fill=TXT)
        d.line([(72,y+24),(336,y+24)],fill=(55,55,60),width=3);d.line([(72,y+24),(72+264*p,y+24)],fill=(190,190,200),width=3)
    panel(d,(48,318,360,468),"02","DIAGNÓSTICO")
    for i,t in enumerate(["Identidade: é você","Voz pronta, só a sua","Pilot confirma com “sim”"]):
        y=372+i*34;d.ellipse([72,y,92,y+20],outline=AMBER);d.line([(77,y+10),(81,y+15),(88,y+5)],fill=AMBER,width=2)
        d.text((104,y),t,font=font(16),fill=TXT)
    panel(d,(48,486,360,650),"03","REGISTRO DE VOZ")
    d.text((72,540),"“Nexus, abre a loja\ne confere os vídeos”",font=font(20),fill=TXT)
    rnd=random.Random(3)
    for i in range(46):
        x=72+i*6;h=rnd.randint(3,16);d.line([(x,622-h),(x,622+h)],fill=AMBER if i%9==0 else MUT,width=2)
    panel(d,(48,668,360,800),"04","CONTROLE")
    d.text((72,724),"Esc  Esc",font=font(17,mono=True),fill=AMBER);d.text((250,724),"para tudo",font=font(15),fill=MUT)
    d.text((72,758),"Senha / cartão",font=font(15),fill=MUT);d.text((238,758),"nunca digita",font=font(15),fill=TXT)
    # direita
    panel(d,(1060,150,1552,520),"05","AÇÃO NA TELA")
    passos=[("Conferindo a tela","FEITO",1),("Abrindo a loja","FEITO",1),("Lendo os vídeos","AGORA",0),("Esperando seu “sim”","SEGURO",0)]
    for i,(t,s,feito) in enumerate(passos):
        y=222+i*66;d.ellipse([1096,y,1140,y+44],outline=AMBER if not feito else (120,120,130),width=2)
        if feito:d.line([(1108,y+23),(1116,y+31),(1130,y+14)],fill=AMBER,width=3)
        else:d.text((1112,y+10),str(i+1),font=font(18,True),fill=AMBER)
        if i<3:d.line([(1118,y+44),(1118,y+66)],fill=(90,90,100),width=2)
        d.text((1168,y+8),t,font=font(21,True),fill=TXT);d.text((1528-d.textlength(s,font=font(13,mono=True)),y+13),s,font=font(13,mono=True),fill=AMBER if s!="FEITO" else MUT)
    d.rounded_rectangle([1096,470,1528,502],5,fill=(46,34,84))
    t="NADA É ENVIADO SEM VOCÊ CONFIRMAR";d.text((1312-d.textlength(t,font=font(13,mono=True))/2,479),t,font=font(13,mono=True),fill=(216,200,255))
    panel(d,(1060,538,1552,700),"06","SEU DIA")
    d.text((1096,592),saudacao(hora)+". Tudo pronto.",font=font(24),fill=TXT)
    for i,(a,b) in enumerate([("14:00","vídeo do curso"),("17:30","próximo pico"),("Loja","42 vídeos no ar")]):
        x=1096+i*160;d.text((x,640),a,font=font(24,True),fill=AMBER);d.text((x,670),b,font=font(13),fill=MUT)
    for i,(a,b) in enumerate([("Pilot","clique por mim"),("Formas","vire um cachorro"),("Segurança","só a sua voz")]):
        x=1060+i*168;panel(d,(x,718,x+156,800),"","")
        d.text((x+78-d.textlength(a,font=font(19,True))/2,742),a,font=font(19,True),fill=TXT)
        d.text((x+78-d.textlength(b,font=font(12))/2,770),b,font=font(12),fill=MUT)
    d.ellipse([W/2-92,858,W/2-80,870],fill=AMBER);spaced(d,(W/2-64,852),estado,font(16,True),TXT,6)
    t="FALE NATURALMENTE · SEM CAIXA DE ESCREVER · SEM PERGUNTAS PRONTAS"
    d.text(((W-d.textlength(t,font=font(11)))/2,892),t,font=font(11),fill=MUT)
    return img.convert("RGB")
