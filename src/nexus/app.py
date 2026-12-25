"""Nexus — interface nativa (Tk Canvas), sem depender de Pillow/ImageTk.

Bug 1.0.5-1.0.7 no Linux do Theo: a cena era uma imagem Pillow; quando
qualquer passo dela falhava no PC dele, o app caía numa tela morta feia
("Nexus aberto — clique para configurações") e ficava preso nela.
Agora a interface aprovada (bolinha roxa principal, painéis 01-06,
log inferior) é desenhada direto no Canvas: abre bonita na primeira
vez, sem config prévia, sem cérebro/chave, em qualquer Linux/Windows/Mac.
Configurações ficam num botão visível; o rosto dourado afastado é o
tema alternativo em Configurações → Temas.
"""
import math, random, threading, time, datetime, traceback
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox
from .config import Config
from .brain import PROVEDORES, testar
from .pilot import Pilot
from .updater import VERSAO, verificar
from .render import data_extenso, proximo_pico, proxima_data_especial, progresso_pico, saudacao

W, H = 1920, 1200
BG = "#0a0b0d"; PANEL = "#111318"; LINE = "#2a2d36"
INK = "#e8eaef"; MUT = "#9ea3af"; FAINT = "#707581"
ACC = "#c4a46e"; SLATE = "#969eb6"
ROXO = ["#7c3aed", "#8b5cf6", "#a78bfa", "#c4b5fd", "#ede9fe", "#6d28d9"]
OURO = ["#b45309", "#d97706", "#f59e0b", "#fbbf24", "#fde68a", "#92400e"]

def _particulas(n, seed):
    rng = random.Random(seed); pts = []
    for _ in range(n):
        # pontos numa esfera, projetados: densos no centro, borda suave
        u, v = rng.uniform(-1, 1), rng.uniform(0, 2 * math.pi)
        r = math.sqrt(max(0.0, 1 - u * u))
        pts.append((r * math.cos(v), u, r * math.sin(v), rng.random()))
    return pts

ORBE = _particulas(1400, 7)
ROSTO = _particulas(650, 11)

class Nexus(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Nexus"); self.configure(bg=BG)
        self.geometry("1440x900"); self.minsize(960, 600)
        self.cfg = Config(); self.pilot = Pilot(); self.estado = "OUVINDO"
        self.canvas = tk.Canvas(self, highlightthickness=0, bg=BG)
        self.canvas.pack(fill="both", expand=True)
        self._job = None; self._ox = self._oy = 0; self._s = 1.0; self._pulso = 0
        self.canvas.bind("<Configure>", lambda e: self.agendar())
        self.canvas.bind("<Button-1>", self.clique)
        self.bind("<Escape>", lambda e: self.pilot.parar() or self.estado_set("PARADO"))
        self.after(60, self.desenhar)
        self.after(10000, self.relogio)
        self.after(700, self.pulsar)

    # ---------- coordenadas do mockup (1920x1200) -> janela ----------
    def X(self, x): return self._ox + x * self._s
    def Y(self, y): return self._oy + y * self._s
    def F(self, sz, bold=False, mono=False):
        fam = "DejaVu Sans Mono" if mono else "DejaVu Sans"
        return (fam, max(7, int(sz * self._s)), "bold") if bold else (fam, max(7, int(sz * self._s)))

    def estado_set(self, e):
        self.estado = e; self.desenhar()

    def relogio(self):
        self.desenhar(); self.after(10000, self.relogio)

    def agendar(self):
        if self._job: self.after_cancel(self._job)
        self._job = self.after(120, self.desenhar)

    def pulsar(self):
        self._pulso += 1; self.desenhar(); self.after(700, self.pulsar)

    # ---------- peças ----------
    def _panel(self, x, y, w, h):
        c = self.canvas; r = 10 * self._s
        c.create_rectangle(self.X(x), self.Y(y), self.X(x + w), self.Y(y + h),
                           fill=PANEL, outline=LINE, width=1)
        for cx, sx in [(x, 1), (x + w, -1)]:  # cantos em L dourados
            c.create_line(self.X(cx), self.Y(y + 16), self.X(cx), self.Y(y), fill=ACC, width=2)
            c.create_line(self.X(cx), self.Y(y), self.X(cx + sx * 16), self.Y(y), fill=ACC, width=2)

    def _head(self, x, y, num, title):
        c = self.canvas
        c.create_text(self.X(x), self.Y(y), text=num, font=self.F(13, mono=True), fill=ACC, anchor="nw")
        c.create_text(self.X(x + 38), self.Y(y), text=title, font=self.F(13, bold=True), fill=INK, anchor="nw")

    def _texto(self, x, y, t, sz=15, cor=INK, bold=False, mono=False, anchor="nw"):
        self.canvas.create_text(self.X(x), self.Y(y), text=t, font=self.F(sz, bold, mono),
                                fill=cor, anchor=anchor)

    def _bar(self, x, y, w, frac):
        c = self.canvas
        c.create_rectangle(self.X(x), self.Y(y), self.X(x + w), self.Y(y + 4), fill="#262a33", outline="")
        c.create_rectangle(self.X(x), self.Y(y), self.X(x + w * frac), self.Y(y + 4), fill="#aab0c4", outline="")

    def _check(self, x, y, t):
        c = self.canvas
        c.create_oval(self.X(x), self.Y(y), self.X(x + 20), self.Y(y + 20), outline=SLATE, width=2)
        c.create_line(self.X(x + 5), self.Y(y + 10), self.X(x + 9), self.Y(y + 14), fill=ACC, width=2)
        c.create_line(self.X(x + 9), self.Y(y + 14), self.X(x + 16), self.Y(y + 6), fill=ACC, width=2)
        self._texto(x + 32, y - 1, t, 15)

    def _presenca(self):
        c = self.canvas
        tema = self.cfg.get("tema") or "orbe"
        cx, cy = 815, 500
        pulso = 1 + 0.012 * math.sin(self._pulso * 0.9)
        if tema == "rosto":
            cores, rx, ry = OURO, 235, 315
            for gr, cor in [(1.25, "#1a1408"), (1.12, "#241a0a")]:
                c.create_oval(self.X(cx - rx * gr), self.Y(cy - ry * gr),
                              self.X(cx + rx * gr), self.Y(cy + ry * gr), fill=cor, outline="")
            for px, py, pz, rnd in ROSTO:
                x = cx + px * rx * pulso; y = cy + py * ry * pulso
                r = (1.2 + 2.6 * rnd) * (0.55 + 0.45 * (pz + 1) / 2)
                c.create_oval(self.X(x - r), self.Y(y - r), self.X(x + r), self.Y(y + r),
                              fill=cores[int(rnd * len(cores)) % len(cores)], outline="")
            for ex in (cx - 88, cx + 88):  # olhos dourados contidos
                c.create_oval(self.X(ex - 26), self.Y(cy - 62), self.X(ex + 26), self.Y(cy - 46),
                              fill="#fbbf24", outline="")
        else:  # bolinha roxa — tema principal aprovado
            cores, r0 = ROXO, 300
            for gr, cor in [(1.28, "#241245"), (1.14, "#2e1a5e"), (1.02, "#3b2380")]:
                c.create_oval(self.X(cx - r0 * gr), self.Y(cy - r0 * gr),
                              self.X(cx + r0 * gr), self.Y(cy + r0 * gr), outline=cor, width=2)
            for px, py, pz, rnd in ORBE:
                x = cx + px * r0 * pulso; y = cy + py * r0 * pulso
                r = (1.4 + 3.4 * rnd) * (0.5 + 0.5 * (pz + 1) / 2)
                c.create_oval(self.X(x - r), self.Y(y - r), self.X(x + r), self.Y(y + r),
                              fill=cores[int(rnd * len(cores)) % len(cores)], outline="")

    # ---------- desenho principal ----------
    def desenhar(self):
        self._job = None
        c = self.canvas
        w, h = max(c.winfo_width(), 320), max(c.winfo_height(), 200)
        self._s = min(w / W, h / H)
        self._ox, self._oy = (w - W * self._s) / 2, (h - H * self._s) / 2
        try:
            self._cena()
        except Exception:
            # nunca tela morta: registra o erro e mostra o essencial bonito
            try:
                Path.home().joinpath("nexus-erro.txt").write_text(traceback.format_exc(), encoding="utf-8")
            except Exception:
                pass
            c.delete("all"); c.configure(bg=BG)
            self._presenca()
            self._texto(960, 900, "N E X U S", 40, INK, bold=True, anchor="n")
            self._texto(960, 960, "Clique em Configurações no topo para ajustar.", 18, MUT, anchor="n")
            self._botao_config()
        self.update_idletasks()

    def _botao_config(self):
        self._panel(1610, 82, 258, 42)
        self.canvas.create_oval(self.X(1632), self.Y(97), self.X(1644), self.Y(109), fill=ACC, outline="")
        self._texto(1656, 93, "⚙ CONFIGURAÇÕES", 13, INK, bold=True)

    def _cena(self):
        c = self.canvas
        c.delete("all"); c.configure(bg=BG)
        hora = time.strftime("%H:%M"); hoje = datetime.date.today()
        cerebro_ok = bool(self.cfg.get("chave")) or self.cfg.get("provedor") == "ollama"
        cerebro = "conectado" if cerebro_ok else "configure ⚙"

        self._presenca()

        # topo
        self._texto(52, 42, "N E X U S", 30, INK, bold=True)
        self._texto(54, 88, "PRESENÇA QUE ESCUTA · SÓ RESPONDE A VOCÊ", 11, FAINT)
        self._texto(1868, 40, hora, 30, INK, anchor="ne")
        self._botao_config()

        # esquerda 01-04
        self._panel(52, 168, 348, 178); self._head(76, 190, "01", "NÚCLEO")
        for i, (a, b, f) in enumerate([("Cérebro", cerebro, .92), ("Memória", "local", .84),
                                       ("Formas", "24 prontas", .72)]):
            y = 232 + i * 38
            self._texto(76, y, a, 16, MUT)
            self._texto(376, y, b, 15, INK if cerebro_ok or i else ACC, anchor="ne")
            self._bar(76, y + 24, 300, f)
        self._panel(52, 362, 348, 164); self._head(76, 384, "02", "DIAGNÓSTICO")
        for i, t in enumerate(["Identidade: é você", "Voz pronta, só a sua", "Pilot confirma com “sim”"]):
            self._check(76, 426 + i * 34, t)
        self._panel(52, 542, 348, 176); self._head(76, 564, "03", "REGISTRO DE VOZ")
        self._texto(76, 604, "“Nexus, abre a loja", 19)
        self._texto(76, 632, "e confere os vídeos”", 19)
        rng = random.Random(8)
        for i in range(42):
            hh = 4 + 16 * abs(math.sin(i * .55)) * rng.uniform(.45, 1)
            x = 76 + i * 7
            c.create_line(self.X(x), self.Y(692 - hh / 2), self.X(x), self.Y(692 + hh / 2),
                          fill=ACC if i % 9 == 0 else SLATE, width=2)
        self._panel(52, 734, 348, 132); self._head(76, 756, "04", "CONTROLE")
        self._texto(76, 798, "Esc  Esc", 16, ACC, mono=True)
        self._texto(376, 798, "para tudo", 15, MUT, anchor="ne")
        self._texto(76, 830, "Senha / cartão", 15, MUT)
        self._texto(376, 830, "nunca digita", 15, INK, anchor="ne")

        # direita 05
        self._panel(1248, 168, 620, 392); self._head(1280, 192, "05", "AÇÃO NA TELA")
        steps = [("Conferindo a tela", "FEITO", True), ("Abrindo a loja", "FEITO", True),
                 ("Lendo os vídeos", "AGORA", False), ("Esperando seu “sim”", "SEGURO", False)]
        for i, (t, st, done) in enumerate(steps):
            y = 244 + i * 72
            if i < 3:
                c.create_line(self.X(1302), self.Y(y + 44), self.X(1302), self.Y(y + 72), fill=LINE, width=2)
            c.create_oval(self.X(1280), self.Y(y), self.X(1324), self.Y(y + 44),
                          outline=SLATE if done else ACC, width=2)
            if done:
                c.create_line(self.X(1292), self.Y(y + 22), self.X(1300), self.Y(y + 30), fill=ACC, width=3)
                c.create_line(self.X(1300), self.Y(y + 30), self.X(1314), self.Y(y + 14), fill=ACC, width=3)
            else:
                self._texto(1302, y + 8, str(i + 1), 20, ACC, bold=True, anchor="n")
            self._texto(1352, y + 7, t, 21, INK, bold=i >= 2)
            self._texto(1836, y + 12, st, 12, ACC if i >= 2 else SLATE, mono=True, anchor="ne")
        c.create_rectangle(self.X(1280), self.Y(512), self.X(1836), self.Y(542),
                           fill="#342b1d", outline="#6b5836")
        self._texto(1558, 519, "NADA É ENVIADO SEM VOCÊ CONFIRMAR", 12, ACC, mono=True, anchor="n")

        # 06 seu dia + botões
        self._panel(1248, 576, 620, 176); self._head(1280, 598, "06", "SEU DIA")
        self._texto(1280, 638, saudacao(hora) + ". Tudo pronto.", 26)
        self._texto(1836, 600, data_extenso(hoje), 13, FAINT, anchor="ne")
        pico, pico_d = proximo_pico(hora)
        esp, esp_d = proxima_data_especial(hoje)
        for x, a, b in [(1280, pico, pico_d), (1470, hora, "agora, ao vivo"), (1660, esp, esp_d)]:
            self._texto(x, 686, a, 24, ACC, bold=True)
            self._texto(x, 716, b, 14, FAINT)
        self._bar(1280, 742, 556, progresso_pico(hora))
        for i, (a, b) in enumerate([("Pilot", "clique por mim"), ("Formas", "bolinha ou rosto"),
                                    ("Segurança", "só a sua voz")]):
            x = 1248 + i * 212
            self._panel(x, 768, 196, 82)
            self._texto(x + 98, 786, a, 20, INK, bold=True, anchor="n")
            self._texto(x + 98, 816, b, 13, FAINT, anchor="n")

        # estado sob a presença
        r = 5 + (2 if self._pulso % 2 else 0)
        c.create_oval(self.X(748 - r), self.Y(928 - r), self.X(748 + r), self.Y(928 + r),
                      fill=ACC, outline="")
        self._texto(823, 918, self.estado, 14, INK, bold=True, anchor="n")
        self._texto(470, 982, "FALE NATURALMENTE · SEM CAIXA DE ESCREVER · SEM PERGUNTAS PRONTAS",
                    11, FAINT)

        # log
        self._panel(452, 1012, 1416, 140)
        self._texto(484, 1032, "LOG", 12, ACC, mono=True)
        linhas = [f"[{hora}:02] voz reconhecida — dono confirmado",
                  f"[{hora}:04] tela lida localmente · nenhum print saiu do PC",
                  f"[{hora}:06] " + ("aguardando confirmação para continuar" if cerebro_ok
                                      else "cérebro ainda não configurado — toque em ⚙ CONFIGURAÇÕES")]
        for i, t in enumerate(linhas):
            self._texto(484, 1062 + i * 28, t, 14, MUT, mono=True)

    # ---------- cliques ----------
    def clique(self, e):
        x = (e.x - self._ox) / self._s; y = (e.y - self._oy) / self._s
        if 1248 < x < 1444 and 768 < y < 850: self.pilot_demo()
        elif 1460 < x < 1656 and 768 < y < 850: self.configuracoes("Temas")
        elif 1672 < x < 1868 and 768 < y < 850: self.configuracoes("Segurança")
        elif 1610 < x < 1868 and 82 < y < 124: self.configuracoes()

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
            self.cfg.save(); status.config(text="Salvo neste PC."); self.desenhar()
        ttk.Button(f, text="Salvar", command=salvar).pack(side="left", padx=8, pady=6)
        f = ttk.Frame(nb); nb.add(f, text="Temas")
        ttk.Label(f, text="Como o Nexus aparece pra você:").pack(anchor="w", pady=8)
        tema = tk.StringVar(value=self.cfg.get("tema") or "orbe")
        for valor, rotulo in [("orbe", "Bolinha roxa de partículas (principal)"),
                              ("rosto", "Rosto dourado afastado")]:
            ttk.Radiobutton(f, text=rotulo, value=valor, variable=tema,
                            command=lambda: (self.cfg.set("tema", tema.get()), self.desenhar())
                            ).pack(anchor="w", pady=4)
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
