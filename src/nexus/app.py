import tkinter as tk,threading,time,math,random,datetime
from tkinter import ttk,messagebox
from .config import Config
from .brain import PROVEDORES,testar
from .pilot import Pilot
from .updater import VERSAO,verificar

W,H=1600,1000
BG="#0a0910";PANEL="#14121e";PANEL2="#191627";LINE="#3d3560";ACC="#a88cff";ACC2="#7c4dff";TXT="#eceaf2";MUT="#9a97a3"
DIAS=("segunda-feira","terça-feira","quarta-feira","quinta-feira","sexta-feira","sábado","domingo")
MESES=("janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro")
def data_extenso(dt):return f"{DIAS[dt.weekday()]}, {dt.day} de {MESES[dt.month-1]}"
def saudacao(h):
    h=int(str(h).split(":")[0]);return "Bom dia" if 5<=h<12 else "Boa tarde" if 12<=h<18 else "Boa noite"

class Nexus(tk.Tk):
    def __init__(self):
        super().__init__();self.title("Nexus");self.configure(bg=BG)
        self.geometry("1280x800");self.minsize(960,600)
        self.cfg=Config();self.pilot=Pilot();self.estado="OUVINDO";self.t=0
        self.canvas=tk.Canvas(self,highlightthickness=0,bg=BG);self.canvas.pack(fill="both",expand=True)
        self._job=None;self.sx=self.sy=1;self.particulas=[]
        rnd=random.Random(23)
        clusters=[(rnd.uniform(-.6,.6),rnd.uniform(-.6,.6),rnd.uniform(.16,.4)) for _ in range(24)]
        while len(self.particulas)<1900:
            if rnd.random()<.72:
                gx,gy,gs=rnd.choice(clusters);x,y=rnd.gauss(gx,gs*.55),rnd.gauss(gy,gs*.55)
            else:
                a=rnd.uniform(0,2*math.pi);r=math.sqrt(rnd.random());x,y=math.cos(a)*r,math.sin(a)*r
            if x*x+y*y>1:continue
            z=math.sqrt(1-x*x-y*y);light=max(0.,-x*.55-y*.75+z*.35);core=max(0.,1-math.hypot(x+.14,y+.10)*2.6)
            base=70+170*light*z+140*core
            cor="#%02x%02x%02x"%(min(255,int(base*.62+46*core)),min(255,int(base*.46+30*core)),min(255,int(base*1.3+52)))
            self.particulas.append([x,y,z,cor,3 if rnd.random()<.8 else 4,rnd.uniform(0,6.28)])
        self.canvas.bind("<Configure>",lambda e:self.agendar())
        self.canvas.bind("<Button-1>",self.clique)
        self.bind("<Escape>",lambda e:self.pilot.parar() or self.estado_set("PARADO"))
        self.desenhar();self.after(90,self.animar);self.after(10000,self.relogio)
    def estado_set(self,e):self.estado=e;self.desenhar()
    def relogio(self):self.desenhar();self.after(10000,self.relogio)
    def agendar(self):
        if self._job:self.after_cancel(self._job)
        self._job=self.after(120,self.desenhar)
    def animar(self):
        self.t+=.035;c=self.canvas
        for item,p in getattr(self,"_itens",[]):
            x,y,z,cor,sz,fase=p;ang=self.t*(.25+.35*z);ca,sa=math.cos(ang*.18),math.sin(ang*.18)
            rx=x*ca-z*sa*.35;ry=y+math.sin(self.t*1.4+fase)*.006
            px,py=(800+rx*296)*self.sx,(470+ry*296)*self.sy;s=max(1,sz*self.sx)
            c.coords(item,px,py,px+s,py+s)
        self.after(90,self.animar)
    def desenhar(self):
        self._job=None;c=self.canvas
        w,h=max(c.winfo_width(),960),max(c.winfo_height(),600);self.sx,self.sy=w/W,h/H
        X=lambda v:v*self.sx;Y=lambda v:v*self.sy
        def txt(x,y,s,sz=16,cor=TXT,bold=False,anchor="nw",mono=False):
            fam="DejaVu Sans Mono" if mono else "DejaVu Sans"
            return c.create_text(X(x),Y(y),anchor=anchor,text=s,fill=cor,font=(fam,max(8,int(sz*self.sy)),"bold" if bold else "normal"))
        def panel(box,num,titulo):
            x0,y0,x1,y1=box
            c.create_rectangle(X(x0),Y(y0),X(x1),Y(y1),fill=PANEL,outline="#2c2940")
            for cx,cy,dx,dy in [(x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)]:
                c.create_line(X(cx),Y(cy+12*dy),X(cx),Y(cy),X(cx+12*dx),Y(cy),fill=ACC,width=2)
            if num:txt(x0+22,y0+16,num,15,ACC,mono=True);txt(x0+58,y0+16,titulo,15,TXT,True)
        c.delete("all");c.configure(bg=BG)
        # brilho de fundo + anéis
        for rr,cor in [(330,"#120e22"),(300,"#1a1438"),(272,"#251b52"),(210,"#2e2170"),(140,"#3a2a8a")]:
            c.create_oval(X(800-rr),Y(470-rr),X(800+rr),Y(470+rr),fill=cor,outline="")
        for rr in (352,378,404):c.create_oval(X(800-rr),Y(470-rr),X(800+rr),Y(470+rr),outline="#342c4e")
        # orbe de partículas (nativa, leve)
        self._itens=[]
        for p in self.particulas:
            x,y,z,cor,sz,fase=p;px,py=X(800+x*296),Y(470+y*296);s=max(1,sz*self.sx)
            self._itens.append((c.create_oval(px,py,px+s,py+s,fill=cor,outline=""),p))
        c.create_arc(X(504),Y(174),X(1096),Y(766),start=118,extent=144,outline="#d7c3ff",width=3,style="arc")
        c.create_oval(X(800-213),Y(470+314),X(800+213),Y(470+367),fill="#2a1c5e",outline="")
        if self.cfg.get("tema")=="rosto":
            for ex in (735,865):c.create_oval(X(ex-16),Y(430),X(ex+16),Y(462),fill="#e8dcff",outline="")
            c.create_arc(X(735),Y(520),X(865),Y(600),start=200,extent=140,outline="#cbb8ff",width=3,style="arc")
        hora=time.strftime("%H:%M");cerebro="conectado" if self.cfg.get("chave") or self.cfg.get("provedor")=="ollama" else "configure"
        txt(48,38,"N E X U S",34,TXT,True);txt(50,88,"PRESENÇA QUE ESCUTA · SÓ RESPONDE A VOCÊ",12,MUT)
        txt(50,114,data_extenso(datetime.date.today()),14,ACC)
        txt(1450,36,hora,34,TXT,anchor="nw")
        c.create_rectangle(X(1300),Y(86),X(1552),Y(126),fill=PANEL,outline=LINE)
        c.create_oval(X(1322),Y(100),X(1336),Y(114),fill=ACC,outline="");txt(1352,97,"PILOT SEGURO",14,TXT,True)
        panel((48,150,360,300),"01","NÚCLEO")
        for i,(k,v,p) in enumerate([("Cérebro",cerebro,.92),("Memória","local",.85),("Formas","24 prontas",.98)]):
            y=205+i*34;txt(72,y,k,16,MUT);txt(336,y,v,15,TXT,anchor="ne")
            c.create_line(X(72),Y(y+24),X(336),Y(y+24),fill="#37373c",width=3)
            c.create_line(X(72),Y(y+24),X(72+264*p),Y(y+24),fill="#bebec8",width=3)
        panel((48,318,360,468),"02","DIAGNÓSTICO")
        for i,t in enumerate(["Identidade: é você","Voz pronta, só a sua","Pilot confirma com “sim”"]):
            y=372+i*34;c.create_oval(X(72),Y(y),X(92),Y(y+20),outline=ACC)
            c.create_line(X(77),Y(y+10),X(81),Y(y+15),X(88),Y(y+5),fill=ACC,width=2);txt(104,y,t,15)
        panel((48,486,360,650),"03","REGISTRO DE VOZ")
        txt(72,540,"“Nexus, abre a loja\ne confere os vídeos”",18)
        rnd=random.Random(3)
        for i in range(46):
            x=72+i*6;hh=rnd.randint(3,16)
            c.create_line(X(x),Y(622-hh),X(x),Y(622+hh),fill=ACC if i%9==0 else MUT,width=2)
        panel((48,668,360,800),"04","CONTROLE")
        txt(72,724,"Esc  Esc",17,ACC,mono=True);txt(250,724,"para tudo",15,MUT)
        txt(72,758,"Senha / cartão",15,MUT);txt(238,758,"nunca digita",15)
        panel((1060,150,1552,520),"05","AÇÃO NA TELA")
        passos=[("Conferindo a tela","FEITO",1),("Abrindo a loja","FEITO",1),("Lendo os vídeos","AGORA",0),("Esperando o seu sim","SEGURO",0)]
        for i,(t,s,feito) in enumerate(passos):
            y=222+i*66;c.create_oval(X(1096),Y(y),X(1140),Y(y+44),outline=ACC if not feito else "#787882",width=2)
            if feito:c.create_line(X(1108),Y(y+23),X(1116),Y(y+31),X(1130),Y(y+14),fill=ACC,width=3)
            else:txt(1118,y+10,str(i+1),18,ACC,True,anchor="n")
            if i<3:c.create_line(X(1118),Y(y+44),X(1118),Y(y+66),fill="#5a5a64",width=2)
            txt(1168,y+10,t,19,TXT,True);txt(1528,y+13,s,13,ACC if s!="FEITO" else MUT,anchor="ne",mono=True)
        c.create_rectangle(X(1096),Y(470),X(1528),Y(502),fill="#2e2254",outline="")
        txt(1312,479,"NADA É ENVIADO SEM VOCÊ CONFIRMAR",13,"#d8c8ff",anchor="n",mono=True)
        panel((1060,538,1552,700),"06","SEU DIA")
        txt(1096,592,saudacao(hora)+". Tudo pronto.",24)
        for i,(a,b) in enumerate([("14:00","vídeo do curso"),("17:30","próximo pico"),("Loja","42 vídeos")]):
            x=1096+i*160;txt(x,642,a,21,ACC,True);txt(x,670,b,13,MUT)
        for i,(a,b) in enumerate([("Pilot","clique por mim"),("Formas","vire um cachorro"),("Segurança","só a sua voz")]):
            x=1060+i*168;panel((x,718,x+156,800),"","")
            txt(x+78,744,a,17,TXT,True,anchor="n");txt(x+78,770,b,12,MUT,anchor="n")
        c.create_oval(X(708),Y(858),X(720),Y(870),fill=ACC,outline="")
        txt(736,852," ".join(self.estado),16,TXT,True)
        txt(800,892,"FALE NATURALMENTE · SEM CAIXA DE ESCREVER · SEM PERGUNTAS PRONTAS",11,MUT,anchor="n")
        self.update_idletasks()
    def clique(self,e):
        x,y=e.x/self.sx,e.y/self.sy
        if 1060<x<1216 and 718<y<800:self.pilot_demo()
        elif 1228<x<1384 and 718<y<800:
            self.cfg.set("tema","orbe" if self.cfg.get("tema")=="rosto" else "rosto");self.desenhar()
        elif 1396<x<1552 and 718<y<800:self.configuracoes()
        elif x>1450 and y<140:self.configuracoes()
    def pilot_demo(self):
        if self.pilot.propor("abrir a loja e conferir os vídeos"):
            self.estado_set("ESPERANDO SEU SIM")
            if messagebox.askyesno("Pilot seguro","Posso abrir a loja e conferir os vídeos?\nNada é enviado sem você confirmar."):
                self.pilot.confirmar("sim");self.estado_set("FAZENDO")
                import webbrowser;webbrowser.open("https://loja-do-theo.pages.dev")
            else:self.pilot.parar();self.estado_set("OUVINDO")
    def configuracoes(self):
        win=tk.Toplevel(self);win.title("Nexus — Configurações");win.geometry("640x560");win.configure(bg="#16171c")
        nb=ttk.Notebook(win);nb.pack(fill="both",expand=True,padx=14,pady=14)
        f=ttk.Frame(nb);nb.add(f,text="Cérebro")
        ttk.Label(f,text="Escolha o cérebro. A chave fica só neste PC.").pack(anchor="w",pady=8)
        prov=tk.StringVar(value=self.cfg.get("provedor"))
        ttk.Combobox(f,textvariable=prov,values=list(PROVEDORES),state="readonly").pack(fill="x")
        ttk.Label(f,text="Chave de API (mascarada)").pack(anchor="w",pady=(12,2))
        chave=tk.StringVar(value=self.cfg.get("chave"));ttk.Entry(f,textvariable=chave,show="•").pack(fill="x")
        ttk.Label(f,text="Modelo (vazio = melhor padrão)").pack(anchor="w",pady=(12,2))
        modelo=tk.StringVar(value=self.cfg.get("modelo"));ttk.Entry(f,textvariable=modelo).pack(fill="x")
        status=ttk.Label(f,text="");status.pack(anchor="w",pady=10)
        def testar_btn():
            status.config(text="Testando…")
            def run():
                ok,msg=testar(prov.get(),chave.get(),modelo.get())
                self.after(0,lambda:status.config(text=("✓ " if ok else "✗ ")+msg))
            threading.Thread(target=run,daemon=True).start()
        ttk.Button(f,text="Testar chave",command=testar_btn).pack(side="left",pady=6)
        def salvar():
            self.cfg.d.update(provedor=prov.get(),chave=chave.get(),modelo=modelo.get());self.cfg.save();status.config(text="Salvo neste PC.");self.desenhar()
        ttk.Button(f,text="Salvar",command=salvar).pack(side="left",padx=8,pady=6)
        f=ttk.Frame(nb);nb.add(f,text="Temas")
        ttk.Label(f,text="Tema principal: orbe roxa de partículas. Opcional: rosto afastado, sem aproximar.").pack(anchor="w",pady=8)
        for nome,valor in [("Orbe roxa de partículas (principal)","orbe"),("Rosto afastado (opcional)","rosto")]:
            ttk.Button(f,text=nome,command=lambda v=valor:(self.cfg.set("tema",v),self.desenhar())).pack(fill="x",pady=4)
        f=ttk.Frame(nb);nb.add(f,text="Vozes")
        ttk.Label(f,text="Wake word “Nexus”, voz e Voice ID são opcionais e ficam neste PC.").pack(anchor="w",pady=8)
        for rotulo,chave_cfg in [("Ouvir “Nexus” (wake word)","wake"),("Só responder à minha voz (Voice ID)","voice_id")]:
            var=tk.BooleanVar(value=bool(self.cfg.get(chave_cfg)))
            ttk.Checkbutton(f,text=rotulo,variable=var,command=lambda v=var,k=chave_cfg:self.cfg.set(k,v.get())).pack(anchor="w",pady=4)
        ttk.Label(f,text="Sem microfone/modelo de voz instalado, o Nexus avisa e não finge ouvir.").pack(anchor="w",pady=10)
        f=ttk.Frame(nb);nb.add(f,text="Segurança")
        ttk.Label(f,text="Pilot sempre confirma com “sim”. Senha/cartão: nunca digita.\nWhatsApp e e-mail: nunca envia sozinho. Esc Esc para tudo.").pack(anchor="w",pady=8)
        ttk.Label(f,text=f"Versão {VERSAO}. Atualizar preserva e-mail, memória, chave e temas.").pack(anchor="w",pady=8)
        upd=ttk.Label(f,text="");upd.pack(anchor="w")
        ttk.Button(f,text="Verificar atualização",command=lambda:upd.config(text=verificar()[1])).pack(anchor="w",pady=6)
def main():
    Nexus().mainloop()
if __name__=="__main__":main()
