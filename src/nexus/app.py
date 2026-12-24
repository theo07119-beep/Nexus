import tkinter as tk, threading, time, datetime
from tkinter import ttk, messagebox
from .config import Config
from .brain import PROVEDORES, testar
from .pilot import Pilot
from .updater import VERSAO, verificar
from .render import scene, data_extenso, W, H

BG = "#0a0b0d"

class Nexus(tk.Tk):
    """Janela leve: a cena (réplica do mockup aprovado) é desenhada com
    Pillow na thread principal e mostrada como imagem — sem thread avisando
    a janela (era isso que prendia o Linux na tela feia) e sem GPU/WebView."""
    def __init__(self):
        super().__init__()
        self.title("Nexus"); self.configure(bg=BG)
        self.geometry("1440x900"); self.minsize(960, 600)
        self.cfg = Config(); self.pilot = Pilot(); self.estado = "OUVINDO"
        self.canvas = tk.Canvas(self, highlightthickness=0, bg=BG)
        self.canvas.pack(fill="both", expand=True)
        self._job = None; self._foto = None; self._cena = None; self._chave = None
        self._ox = self._oy = 0; self._escala = 1.0; self._pulso = 0; self._ponto = None
        self.canvas.bind("<Configure>", lambda e: self.agendar())
        self.canvas.bind("<Button-1>", self.clique)
        self.bind("<Escape>", lambda e: self.pilot.parar() or self.estado_set("PARADO"))
        self.desenhar()
        self.after(10000, self.relogio)
        self.after(700, self.pulsar)

    def estado_set(self, e):
        self.estado = e; self.desenhar()

    def relogio(self):
        self.desenhar(); self.after(10000, self.relogio)

    def agendar(self):
        if self._job: self.after_cancel(self._job)
        self._job = self.after(140, self.desenhar)

    def _imagem_cena(self):
        hora = time.strftime("%H:%M")
        cerebro = "conectado" if self.cfg.get("chave") or self.cfg.get("provedor") == "ollama" else "configure"
        hoje = datetime.date.today()
        chave = (hora, self.estado, cerebro, hoje)
        if chave != self._chave:
            self._cena = scene(estado=self.estado, hora=hora, cerebro=cerebro,
                               data=data_extenso(hoje), hoje=hoje)
            self._chave = chave
        return self._cena

    def desenhar(self):
        self._job = None
        c = self.canvas
        w, h = max(c.winfo_width(), 320), max(c.winfo_height(), 200)
        try:
            from PIL import ImageTk
            cena = self._imagem_cena()
            escala = min(w / W, h / H)
            nw, nh = max(1, int(W * escala)), max(1, int(H * escala))
            img = cena.resize((nw, nh)) if (nw, nh) != (W, H) else cena
            self._foto = ImageTk.PhotoImage(img)
            self._ox, self._oy, self._escala = (w - nw) // 2, (h - nh) // 2, escala
            c.delete("all"); c.configure(bg=BG)
            c.create_image(self._ox, self._oy, anchor="nw", image=self._foto)
            self._ponto = c.create_oval(0, 0, 0, 0, fill="#c4a46e", outline="")
            self._pos_ponto()
        except Exception:
            c.delete("all"); c.configure(bg=BG)
            c.create_text(w // 2, h // 2 - 30, text="N E X U S", fill="#e8eaef",
                          font=("DejaVu Sans", 34, "bold"))
            c.create_text(w // 2, h // 2 + 24, text="Nexus aberto — clique para configurações.",
                          fill="#9ea3af", font=("DejaVu Sans", 15))
            self._ox = self._oy = 0; self._escala = w / W; self._ponto = None
        self.update_idletasks()

    def _pos_ponto(self):
        if not self._ponto: return
        r = 5 + (2 if self._pulso % 2 else 0)
        x = self._ox + 748 * self._escala; y = self._oy + 928 * self._escala
        self.canvas.coords(self._ponto, x - r, y - r, x + r, y + r)

    def pulsar(self):
        self._pulso += 1
        try: self._pos_ponto()
        except Exception: pass
        self.after(700, self.pulsar)

    def clique(self, e):
        x = (e.x - self._ox) / self._escala; y = (e.y - self._oy) / self._escala
        if 1248 < x < 1444 and 768 < y < 850: self.pilot_demo()
        elif 1460 < x < 1656 and 768 < y < 850: self.configuracoes("Temas")
        elif 1672 < x < 1868 and 768 < y < 850: self.configuracoes("Segurança")
        elif x > 1610 and y < 140: self.configuracoes()

    def pilot_demo(self):
        if self.pilot.propor("abrir a loja e conferir os vídeos"):
            self.estado_set("ESPERANDO SEU SIM")
            if messagebox.askyesno("Pilot seguro", "Posso abrir a loja e conferir os vídeos?\nNada é enviado sem você confirmar."):
                self.pilot.confirmar("sim"); self.estado_set("FAZENDO")
                import webbrowser; webbrowser.open("https://loja-do-theo.pages.dev")
            else:
                self.pilot.parar(); self.estado_set("OUVINDO")

    def configuracoes(self, aba=None):
        win = tk.Toplevel(self); win.title("Nexus — Configurações")
        win.geometry("640x560"); win.configure(bg="#111318")
        nb = ttk.Notebook(win); nb.pack(fill="both", expand=True, padx=14, pady=14)
        f = ttk.Frame(nb); nb.add(f, text="Cérebro")
        ttk.Label(f, text="Escolha o cérebro. A chave fica só neste PC.").pack(anchor="w", pady=8)
        prov = tk.StringVar(value=self.cfg.get("provedor"))
        ttk.Combobox(f, textvariable=prov, values=list(PROVEDORES), state="readonly").pack(fill="x")
        ttk.Label(f, text="Chave de API (mascarada)").pack(anchor="w", pady=(12, 2))
        chave = tk.StringVar(value=self.cfg.get("chave")); ttk.Entry(f, textvariable=chave, show="•").pack(fill="x")
        ttk.Label(f, text="Modelo (vazio = melhor padrão)").pack(anchor="w", pady=(12, 2))
        modelo = tk.StringVar(value=self.cfg.get("modelo")); ttk.Entry(f, textvariable=modelo).pack(fill="x")
        status = ttk.Label(f, text=""); status.pack(anchor="w", pady=10)
        def testar_btn():
            status.config(text="Testando…")
            def run():
                ok, msg = testar(prov.get(), chave.get(), modelo.get())
                self.after(0, lambda: status.config(text=("✓ " if ok else "✗ ") + msg))
            threading.Thread(target=run, daemon=True).start()
        ttk.Button(f, text="Testar chave", command=testar_btn).pack(side="left", pady=6)
        def salvar():
            self.cfg.d.update(provedor=prov.get(), chave=chave.get(), modelo=modelo.get())
            self.cfg.save(); status.config(text="Salvo neste PC."); self._chave = None; self.desenhar()
        ttk.Button(f, text="Salvar", command=salvar).pack(side="left", padx=8, pady=6)
        f = ttk.Frame(nb); nb.add(f, text="Temas")
        ttk.Label(f, text="Tema principal: presença de partículas séria (grafite e dourado),\nigual à foto aprovada.").pack(anchor="w", pady=8)
        f = ttk.Frame(nb); nb.add(f, text="Vozes")
        ttk.Label(f, text="Wake word “Nexus”, voz e Voice ID são opcionais e ficam neste PC.").pack(anchor="w", pady=8)
        for rotulo, chave_cfg in [("Ouvir “Nexus” (wake word)", "wake"), ("Só responder à minha voz (Voice ID)", "voice_id")]:
            var = tk.BooleanVar(value=bool(self.cfg.get(chave_cfg)))
            ttk.Checkbutton(f, text=rotulo, variable=var,
                            command=lambda v=var, k=chave_cfg: self.cfg.set(k, v.get())).pack(anchor="w", pady=4)
        ttk.Label(f, text="Sem microfone/modelo de voz instalado, o Nexus avisa e não finge ouvir.").pack(anchor="w", pady=10)
        f = ttk.Frame(nb); nb.add(f, text="Segurança")
        ttk.Label(f, text="Pilot sempre confirma com “sim”. Senha/cartão: nunca digita.\nWhatsApp e e-mail: nunca envia sozinho. Esc Esc para tudo.").pack(anchor="w", pady=8)
        ttk.Label(f, text=f"Versão {VERSAO}. Atualizar preserva e-mail, memória, chave e temas.").pack(anchor="w", pady=8)
        upd = ttk.Label(f, text=""); upd.pack(anchor="w")
        ttk.Button(f, text="Verificar atualização", command=lambda: upd.config(text=verificar()[1])).pack(anchor="w", pady=6)
        if aba:
            for i in range(nb.index("end")):
                if nb.tab(i, "text") == aba: nb.select(i)

def main():
    Nexus().mainloop()

if __name__ == "__main__":
    main()
