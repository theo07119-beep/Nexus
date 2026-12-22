import tkinter as tk,threading,time
from tkinter import ttk,messagebox
from PIL import ImageTk
from .config import Config
from .render import scene,data_extenso,W,H
import datetime
from .brain import PROVEDORES,testar
from .pilot import Pilot
from .updater import VERSAO,verificar
class Nexus(tk.Tk):
    def __init__(self):
        super().__init__();self.title("Nexus");self.configure(bg="#0d0e11")
        self.geometry("1280x800");self.minsize(960,600)
        self.cfg=Config();self.pilot=Pilot();self.estado="OUVINDO"
        self.canvas=tk.Canvas(self,highlightthickness=0,bg="#0d0e11");self.canvas.pack(fill="both",expand=True)
        self._cache={};self._job=None;self._gerando=False
        self.canvas.bind("<Configure>",lambda e:self.agendar())
        self.fallback();self.after(60,self.desenhar)
        self.canvas.bind("<Button-1>",self.clique)
        self.bind("<Escape>",lambda e:self.pilot.parar() or self.estado_set("PARADO"))
        self.after(1000,self.relogio)
    def estado_set(self,e):self.estado=e;self.desenhar()
    def relogio(self):self.desenhar();self.after(10000,self.relogio)
    def fallback(self,msg="Carregando o Nexus…"):
        # Conteúdo nativo imediato: nunca tela preta vazia, mesmo se a
        # imagem pesada demorar/falhar (lição do Vértice no PC do Theo).
        w,h=max(self.canvas.winfo_width(),960),max(self.canvas.winfo_height(),600)
        c=self.canvas;c.delete("all");c.configure(bg="#17131f")
        c.create_oval(w/2-150,h/2-190,w/2+150,h/2+110,fill="#4b2a8f",outline="#b79cff",width=3)
        c.create_text(60,55,anchor="nw",text="N E X U S",fill="#f2efff",font=("DejaVu Sans",30,"bold"))
        c.create_text(w/2,h/2+145,text=msg,fill="#f2efff",font=("DejaVu Sans",20,"bold"))
        c.create_text(w/2,h/2+185,text="Se esta tela ficar, clique para abrir as configurações.",fill="#cfc8e8",font=("DejaVu Sans",13))
        self.sx,self.sy=w/W,h/H;self.update_idletasks()
    def agendar(self):
        if self._job:self.after_cancel(self._job)
        self._job=self.after(220,self.desenhar)
    def desenhar(self):
        self._job=None
        w,h=max(self.canvas.winfo_width(),320),max(self.canvas.winfo_height(),200)
        chave=(self.cfg.get("tema"),self.estado,time.strftime("%H:%M"),"conectado" if self.cfg.get("chave") or self.cfg.get("provedor")=="ollama" else "configure",data_extenso(datetime.date.today()))
        img=self._cache.get(chave)
        if img is None:
            if not self._gerando:
                self._gerando=True
                def gerar():
                    try:
                        nova=scene(*chave)
                        self.after(0,lambda:(self._cache.__setitem__(chave,nova),setattr(self,"_gerando",False),self.desenhar()))
                    except Exception:
                        self.after(0,lambda:(setattr(self,"_gerando",False),self.fallback("Nexus aberto — modo seguro")))
                threading.Thread(target=gerar,daemon=True).start()
            return
        try:
            foto=ImageTk.PhotoImage(img.resize((w,h)))
        except Exception:
            self.fallback("Nexus aberto — modo seguro");return
        self.foto=foto;self.canvas.delete("all");self.canvas.create_image(0,0,anchor="nw",image=self.foto)
        self.sx,self.sy=w/W,h/H;self.update_idletasks()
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
        # Cérebro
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
        # Temas
        f=ttk.Frame(nb);nb.add(f,text="Temas")
        ttk.Label(f,text="Tema principal: orbe roxa de partículas. Opcional: rosto afastado, sem aproximar.").pack(anchor="w",pady=8)
        for nome,valor in [("Orbe roxa de partículas (principal)","orbe"),("Rosto afastado (opcional)","rosto")]:
            ttk.Button(f,text=nome,command=lambda v=valor:(self.cfg.set("tema",v),self.desenhar())).pack(fill="x",pady=4)
        # Vozes
        f=ttk.Frame(nb);nb.add(f,text="Vozes")
        ttk.Label(f,text="Wake word “Nexus”, voz e Voice ID são opcionais e ficam neste PC.").pack(anchor="w",pady=8)
        for rotulo,chave_cfg in [("Ouvir “Nexus” (wake word)","wake"),("Só responder à minha voz (Voice ID)","voice_id")]:
            var=tk.BooleanVar(value=bool(self.cfg.get(chave_cfg)))
            ttk.Checkbutton(f,text=rotulo,variable=var,command=lambda v=var,k=chave_cfg:self.cfg.set(k,v.get())).pack(anchor="w",pady=4)
        ttk.Label(f,text="Sem microfone/modelo de voz instalado, o Nexus avisa e não finge ouvir.").pack(anchor="w",pady=10)
        # Segurança
        f=ttk.Frame(nb);nb.add(f,text="Segurança")
        ttk.Label(f,text="Pilot sempre confirma com “sim”. Senha/cartão: nunca digita.\nWhatsApp e e-mail: nunca envia sozinho. Esc Esc para tudo.").pack(anchor="w",pady=8)
        ttk.Label(f,text=f"Versão {VERSAO}. Atualizar preserva e-mail, memória, chave e temas.").pack(anchor="w",pady=8)
        upd=ttk.Label(f,text="");upd.pack(anchor="w")
        ttk.Button(f,text="Verificar atualização",command=lambda:upd.config(text=verificar()[1])).pack(anchor="w",pady=6)
def main():
    Nexus().mainloop()
if __name__=="__main__":main()
