"""Nexus 1.0.11 — igual à foto aprovada, sem travar.

Correções do julgamento do Theo na 1.0.8 ("tá horrível, tudo travado,
sem tela de entrada, interface feia e cortada, config feia, bolinha
feia, rosto feio, sem ícone, não responde fechado, não troca a voz"):

- Cada tela é UMA imagem pré-renderizada (render.py) em cache. Nada de
  redesenhar 1.400 itens do Canvas a cada pulso (era isso que travava).
  A animação mexe só num anel e num ponto: custo quase zero.
- Tela de entrada cinematográfica: partículas se formando, anel de
  carregamento, NEXUS surgindo, e entra na interface.
- Janela sempre cabe na tela (limitada à resolução, centrada, margem).
- Bolinha roxa densa e rosto afastado nos estilos aprovados; padrão é
  a bolinha, rosto só se ele escolher em Configurações → Temas.
- Configurações desenhadas no mesmo nível (Cérebro · Temas · Vozes ·
  Segurança · Atualizar), sem formulário feio do sistema.
- Ícone de verdade: janela/taskbar + menu de aplicativos (instalador).
- Fica acordado em segundo plano (autostart + atalho Ctrl+Alt+N +
  instância única): fechar a janela não mata o Nexus. Wake word por
  voz só com motor de reconhecimento local — sem ele, não finge ouvir.
- Voz trocável com amostras locais grátis; atualização pelo próprio app.
"""
import datetime, os, queue, socket, subprocess, sys, threading, time, traceback, webbrowser
import tkinter as tk
from pathlib import Path

from PIL import Image, ImageTk

from . import leve, render, updater, voice
from .brain import PROVEDORES, testar
from .config import Config, data_dir
from .pilot import Pilot

PORTA = 47821
BG = "#07060d"
PROVEDOR_INFO = [("gemini", "Gemini", "grátis"), ("openai", "OpenAI", "pago"),
                 ("groq", "Groq", "grátis"), ("openrouter", "OpenRouter", "grátis/pago"),
                 ("ollama", "Ollama local", "offline · opcional"),
                 ("compativel", "Outro compatível", "API")]


def enviar_acordar():
    """Se já há um Nexus acordado, manda ele abrir a janela."""
    try:
        with socket.create_connection(("127.0.0.1", PORTA), timeout=1.5) as s:
            s.sendall(b"acordar")
        return True
    except Exception:
        return False


def aplicar_autostart(ligado):
    """Iniciar com o PC (serviço leve em segundo plano)."""
    exe = sys.executable
    args = "--servico" if getattr(sys, "frozen", False) else "-m nexus --servico"
    try:
        if sys.platform.startswith("linux"):
            destino = Path.home() / ".config/autostart/nexus.desktop"
            if ligado:
                destino.parent.mkdir(parents=True, exist_ok=True)
                icone = Path.home() / ".local/share/icons/nexus.png"
                destino.write_text(
                    "[Desktop Entry]\nType=Application\nName=Nexus\n"
                    "Comment=Presença que escuta, só responde a você\n"
                    f"Exec={exe} {args}\nIcon={icone}\nTerminal=false\n"
                    "X-GNOME-Autostart-enabled=true\n", encoding="utf-8")
            elif destino.exists():
                destino.unlink()
        elif sys.platform == "darwin":
            destino = Path.home() / "Library/LaunchAgents/com.nexus.app.plist"
            if ligado:
                destino.parent.mkdir(parents=True, exist_ok=True)
                destino.write_text(
                    '<?xml version="1.0" encoding="UTF-8"?>\n'
                    '<plist version="1.0"><dict><key>Label</key><string>com.nexus.app</string>'
                    f"<key>ProgramArguments</key><array><string>{exe}</string>"
                    "<string>--servico</string></array><key>RunAtLoad</key><true/>"
                    "</dict></plist>", encoding="utf-8")
            elif destino.exists():
                destino.unlink()
        elif os.name == "nt":
            pasta = Path(os.environ.get("APPDATA", Path.home())) / \
                "Microsoft/Windows/Start Menu/Programs/Startup"
            destino = pasta / "Nexus.bat"
            if ligado:
                pasta.mkdir(parents=True, exist_ok=True)
                destino.write_text(f'@start "" "{exe}" {args}\n', encoding="utf-8")
            elif destino.exists():
                destino.unlink()
        return True
    except Exception:
        return False


def aplicar_atalho():
    """Ctrl+Alt+N acorda o Nexus (GNOME; outros ambientes usam o ícone)."""
    if not sys.platform.startswith("linux"):
        return
    try:
        base = "org.gnome.settings-daemon.plugins.media-keys"
        caminho = "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/nexus/"
        exe = sys.executable
        comando = f"{exe} --acordar" if getattr(sys, "frozen", False) else f"{exe} -m nexus --acordar"
        for args in (["gsettings", "set", base, "custom-keybindings", f"['{caminho}']"],
                     ["gsettings", "set", f"{base}.custom-keybinding:{caminho}", "name", "Acordar o Nexus"],
                     ["gsettings", "set", f"{base}.custom-keybinding:{caminho}", "command", comando],
                     ["gsettings", "set", f"{base}.custom-keybinding:{caminho}", "binding", "<Control><Alt>n"]):
            subprocess.run(args, timeout=5, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


class Nexus(tk.Tk):
    def __init__(self, servico=False, sem_entrada=False):
        super().__init__()
        self._t0 = time.perf_counter()
        self.title("Nexus")
        self.configure(bg=BG)
        self.cfg = Config()
        self.pilot = Pilot()
        self.estado = "OUVINDO"
        self.tela = "entrada"
        self.aba = "Cérebro"
        self.status_config = ""
        self.update_info = {}
        self.update_progresso = None
        self.fila = queue.Queue()
        self._cache = {}
        self._config_cache = {}
        self._regioes = {}
        self._entries = {}
        self._foto = None
        self._escala = 1.0
        self._ox = self._oy = 0
        self._resize_job = None
        self._pulso = 0
        self.tempos_entrada = []
        self.tempo_abertura = None

        # janela sempre cabendo na tela, centrada, com margem
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        w, h = min(1440, sw - 24), min(900, sh - 72)
        w, h = max(w, 860), max(h, 540)
        self.geometry(f"{w}x{h}+{max(0, (sw - w) // 2)}+{max(0, (sh - h) // 2)}")
        self.minsize(860, 540)
        try:
            self._icone = ImageTk.PhotoImage(render.icone(128))
            self.iconphoto(True, self._icone)
        except Exception:
            pass

        self.canvas = tk.Canvas(self, highlightthickness=0, bg=BG)
        self.canvas.pack(fill="both", expand=True)
        self._img_item = self.canvas.create_image(0, 0, anchor="nw")
        self._anel = self.canvas.create_oval(0, 0, 0, 0, outline="", width=1)
        self._ponto = self.canvas.create_oval(0, 0, 0, 0, fill="", outline="")
        self.canvas.bind("<Configure>", self._ao_redimensionar)
        self.canvas.bind("<Button-1>", self._clique)
        self.bind("<Escape>", self._esc)
        self.protocol("WM_DELETE_WINDOW", self._fechar_janela)

        self._servidor()
        if self.cfg.get("autostart"):
            aplicar_autostart(True)
            aplicar_atalho()
        self.after(90, self._poll)
        self.after(120, self._pulsar)
        self.after(5000, self._relogio)
        self._preaquecido = False
        self._com_foco = True
        self.bind("<FocusIn>", lambda _e: setattr(self, "_com_foco", True))
        self.bind("<FocusOut>", lambda _e: setattr(self, "_com_foco", False))
        if servico:
            self.withdraw()
            self.tela = "principal"
        elif sem_entrada:
            self.after(30, self.mostrar_principal)
        else:
            self.after(30, self._entrada_inicio)

    def _preaquecer(self):
        try:
            self._cena_principal()  # só a principal; config nasce sob demanda
        except Exception:
            pass

    # ---------------------------------------------------------- servidor
    def _servidor(self):
        def ouvir():
            try:
                srv = socket.socket()
                srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                srv.bind(("127.0.0.1", PORTA)); srv.listen(4)
            except Exception:
                return
            while True:
                try:
                    conn, _ = srv.accept()
                    dados = conn.recv(64); conn.close()
                    if b"acordar" in dados:
                        self.fila.put(("acordar", None))
                except Exception:
                    break
        threading.Thread(target=ouvir, daemon=True).start()

    def acordar(self):
        self.deiconify(); self.lift(); self.focus_force()
        if self.tela in ("entrada",):
            return
        self.mostrar_principal()
        ok, _ = voice.falar("Estou aqui.", self.cfg.get("voz") or "faber")

    # ---------------------------------------------------------- imagem
    def _mostrar(self, img, base=(1920, 1200)):
        cw = max(self.canvas.winfo_width(), 320)
        ch = max(self.canvas.winfo_height(), 200)
        escala = min(cw / base[0], ch / base[1])
        nw, nh = max(1, int(base[0] * escala)), max(1, int(base[1] * escala))
        if img.size != (nw, nh):
            img = img.resize((nw, nh), Image.LANCZOS)
        self._foto = ImageTk.PhotoImage(img)
        self._escala = escala
        self._ox, self._oy = (cw - nw) // 2, (ch - nh) // 2
        self.canvas.itemconfigure(self._img_item, image=self._foto)
        self.canvas.coords(self._img_item, self._ox, self._oy)
        self._posicionar_entries()

    def _ao_redimensionar(self, _e=None):
        if self._resize_job:
            self.after_cancel(self._resize_job)
        self._resize_job = self.after(160, self._redesenhar)

    def _redesenhar(self):
        self._resize_job = None
        if self.tela == "principal":
            self.mostrar_principal(forcar=True)
        elif self.tela == "config":
            self.mostrar_config()
        elif self.tela == "pilot":
            self.mostrar_pilot()

    # ---------------------------------------------------------- entrada
    def _entrada_inicio(self):
        self.tela = "entrada"
        self._entrada_t0 = time.perf_counter()
        self._entrada_frame()

    def _entrada_frame(self):
        if self.tela != "entrada":
            return
        try:
            self._entrada_frame_inner()
        except Exception:
            # entrada nunca pode travar o Nexus: vai direto pra interface
            render._ENTRADA_FUNDO.clear()
            self.mostrar_principal()

    def _entrada_frame_inner(self):
        t = (time.perf_counter() - self._entrada_t0) / 2.4
        inicio = time.perf_counter()
        cw = max(self.canvas.winfo_width(), 860)
        ch = max(self.canvas.winfo_height(), 540)
        escala = min(1.0, cw / 1920, ch / 1200)
        img = render.entrada(min(t, 1.0), self.cfg.get("tema") or "orbe", escala)
        if t > 0.88:  # dissolve pra interface, sem corte seco
            principal = self._cena_principal()
            alvo = principal.resize(img.size, Image.LANCZOS)
            img = Image.blend(img, alvo, min(1.0, (t - 0.88) / 0.12))
        self._mostrar(img)
        self.tempos_entrada.append((time.perf_counter() - inicio) * 1000)
        if t >= 1.0:
            self.tempo_abertura = time.perf_counter() - self._t0
            render._ENTRADA_FUNDO.clear()  # libera a memória da entrada
            self.mostrar_principal()
            return
        q = leve.qualidade(cw, ch)
        self.after(int(1000 / q["fps_entrada"]), self._entrada_frame)

    # ---------------------------------------------------------- principal
    def _cena_principal(self):
        hora = time.strftime("%H:%M")
        cerebro_ok = bool(self.cfg.get("chave")) or self.cfg.get("provedor") == "ollama"
        chave = (self.cfg.get("tema"), self.estado, hora, cerebro_ok)
        if chave not in self._cache:
            self._cache = {chave: render.scene(
                self.cfg.get("tema") or "orbe", self.estado, hora,
                "conectado" if cerebro_ok else "configure",
                render.data_extenso(datetime.date.today()), datetime.date.today())}
        return self._cache[chave]

    def mostrar_principal(self, forcar=False):
        if not self._preaquecido:
            self._preaquecido = True
            threading.Thread(target=self._preaquecer, daemon=True).start()
        self.tela = "principal"
        self._regioes = render.REGIOES_PRINCIPAL
        self._limpar_entries()
        self._mostrar(self._cena_principal())

    def estado_set(self, estado):
        self.estado = estado
        if self.tela == "principal":
            self.mostrar_principal()

    def _pulsar(self):
        # só anel + ponto; sem foco/minimizado, pausa e quase não gasta nada
        self._pulso += 1
        if self.tela == "principal" and self._com_foco and self.state() != "withdrawn":
            e, ox, oy = self._escala, self._ox, self._oy
            fase = (self._pulso % 24) / 24
            r = (368 + 10 * fase) * e
            cor = "#3b2a6e" if (self.cfg.get("tema") or "orbe") == "orbe" else "#4a3a20"
            self.canvas.coords(self._anel, ox + 815 * e - r, oy + 500 * e - r,
                               ox + 815 * e + r, oy + 500 * e + r)
            self.canvas.itemconfigure(self._anel, outline=cor)
            pr = (4 + (2 if self._pulso % 8 < 4 else 0)) * e
            acento = "#a78bfa" if (self.cfg.get("tema") or "orbe") == "orbe" else "#c4a46e"
            self.canvas.coords(self._ponto, ox + 748 * e - pr, oy + 928 * e - pr,
                               ox + 748 * e + pr, oy + 928 * e + pr)
            self.canvas.itemconfigure(self._ponto, fill=acento)
        elif self.tela != "principal":
            self.canvas.itemconfigure(self._anel, outline="")
            self.canvas.itemconfigure(self._ponto, fill="")
        q = leve.qualidade(max(self.canvas.winfo_width(), 320),
                           max(self.canvas.winfo_height(), 200))
        self.after(q["pulso_ms"] if self._com_foco else 1000, self._pulsar)

    def _relogio(self):
        if self.tela == "principal" and self.state() != "withdrawn":
            self.mostrar_principal()
        self.after(5000, self._relogio)

    # ---------------------------------------------------------- config
    def _config_chave(self, aba):
        c = self.cfg.d
        return (aba, c.get("tema"), c.get("provedor"), c.get("voz"),
                c.get("autostart"), c.get("segundo_plano"), c.get("voice_id"),
                self.status_config, self.update_progresso)

    def mostrar_config(self, aba=None):
        if aba:
            self.aba = aba
        self.tela = "config"
        chave = self._config_chave(self.aba)
        if len(self._config_cache) > 2:
            self._config_cache.clear()
        if chave not in self._config_cache:
            self._config_cache[chave] = render.config_scene(
                self.aba, self.cfg.d, self.status_config, updater.VERSAO,
                PROVEDOR_INFO, voice.VOZES, self.update_progresso)
        img, regioes = self._config_cache[chave]
        self._regioes = regioes
        self._mostrar(img)
        self._montar_entries()

    def _limpar_entries(self):
        for entry in self._entries.values():
            entry.destroy()
        self._entries = {}

    def _montar_entries(self):
        self._limpar_entries()
        if self.tela != "config" or self.aba != "Cérebro":
            return
        for nome, mostrar in (("chave", "•"), ("modelo", "")):
            var = tk.StringVar(value=self.cfg.get(nome) or "")
            entry = tk.Entry(self.canvas, textvariable=var, show=mostrar,
                             bg="#0a0b11", fg="#e8eaef", insertbackground="#a78bfa",
                             relief="flat", font=("DejaVu Sans", 13),
                             highlightthickness=0, bd=0)
            entry._var = var
            self._entries[nome] = entry
        self._posicionar_entries()

    def _posicionar_entries(self):
        for nome, entry in self._entries.items():
            regiao = self._regioes.get(f"campo:{nome}")
            if not regiao:
                continue
            x0, y0, x1, y1 = regiao
            entry.place(x=self._ox + x0 * self._escala, y=self._oy + y0 * self._escala,
                        width=(x1 - x0) * self._escala, height=(y1 - y0) * self._escala)

    def _salvar_cerebro(self):
        for nome, entry in self._entries.items():
            self.cfg.d[nome] = entry._var.get()
        self.cfg.save()
        self._cache = {}
        self._config_cache = {}
        self.status_config = "Salvo neste PC."
        self.mostrar_config()

    # ---------------------------------------------------------- pilot
    def mostrar_pilot(self):
        self.tela = "pilot"
        img, regioes = render.modal_pilot("abrir a loja e conferir os vídeos",
                                          self.cfg.get("tema") or "orbe")
        self._regioes = regioes
        self._limpar_entries()
        self._mostrar(img)

    def pilot_demo(self):
        if self.pilot.propor("abrir a loja e conferir os vídeos"):
            self.estado = "ESPERANDO SEU SIM"
            self.mostrar_pilot()

    # ---------------------------------------------------------- cliques
    def _clique(self, e):
        if self.tela == "entrada":
            self.tela = "principal"
            self.mostrar_principal()
            return
        x = (e.x - self._ox) / max(self._escala, 0.01)
        y = (e.y - self._oy) / max(self._escala, 0.01)
        for nome, (x0, y0, x1, y1) in self._regioes.items():
            if x0 <= x <= x1 and y0 <= y <= y1:
                self._acao(nome)
                return

    def _acao(self, nome):
        if self.tela == "principal":
            if nome == "config":
                self.status_config = ""; self.mostrar_config("Cérebro")
            elif nome == "pilot":
                self.pilot_demo()
            elif nome == "formas":
                self.status_config = ""; self.mostrar_config("Temas")
            elif nome == "seguranca":
                self.status_config = ""; self.mostrar_config("Segurança")
            return
        if self.tela == "pilot":
            if nome == "sim":
                self.pilot.confirmar("sim")
                self.estado = "FAZENDO"
                webbrowser.open("https://loja-do-theo.pages.dev")
            else:
                self.pilot.parar()
                self.estado = "OUVINDO"
            self.mostrar_principal()
            return
        # config
        if nome == "voltar":
            self.status_config = ""
            self.mostrar_principal()
        elif nome.startswith("aba:"):
            self.status_config = ""
            self.mostrar_config(nome[4:])
        elif nome.startswith("provedor:"):
            self.cfg.d["provedor"] = nome[9:]
            self._salvar_cerebro()
        elif nome == "salvar":
            self._salvar_cerebro()
        elif nome == "testar":
            self._salvar_cerebro()
            self.status_config = "Testando…"
            self.mostrar_config()
            prov, chave, modelo = (self.cfg.get("provedor"), self.cfg.get("chave"),
                                   self.cfg.get("modelo"))
            def _testar():
                ok, msg = testar(prov, chave, modelo)
                self.fila.put(("status", ("✓ " if ok else "✗ ") + msg))
            threading.Thread(target=_testar, daemon=True).start()
        elif nome.startswith("tema:"):
            self.cfg.set("tema", nome[5:])
            self._cache = {}
            self._config_cache = {}
            self.status_config = "Tema trocado e salvo."
            self.mostrar_config()
        elif nome.startswith("voz:"):
            self.cfg.set("voz", nome[4:])
            self.status_config = "Voz escolhida e salva."
            self.mostrar_config()
        elif nome.startswith("ouvir:"):
            ok, msg = voice.ouvir_amostra(nome[6:])
            self.status_config = msg
            self.mostrar_config()
        elif nome.startswith("toggle:"):
            chave = nome[7:]
            novo = not bool(self.cfg.get(chave))
            self.cfg.set(chave, novo)
            if chave == "autostart":
                aplicar_autostart(novo)
                if novo:
                    aplicar_atalho()
            self.mostrar_config()
        elif nome == "encerrar":
            self.destroy()
        elif nome == "verificar":
            if self.update_info:
                self._baixar_update()
            else:
                self.status_config = "Verificando…"
                self.mostrar_config()
                threading.Thread(target=lambda: self.fila.put(
                    ("update_check", updater.verificar())), daemon=True).start()

    def _baixar_update(self):
        info = self.update_info
        self.update_progresso = 0.0
        self.status_config = f"Baixando a versão {info['versao']}…"
        self.mostrar_config()

        def run():
            try:
                pacote = updater.baixar(
                    info, lambda f: self.fila.put(("update_prog", f)))
                self.fila.put(("update_pronto", pacote))
            except Exception:
                self.fila.put(("status", "O download falhou. Confira a internet e tente de novo."))

        threading.Thread(target=run, daemon=True).start()

    # ---------------------------------------------------------- fila/geral
    def _poll(self):
        try:
            while True:
                tipo, dados = self.fila.get_nowait()
                if tipo == "acordar":
                    self.acordar()
                elif tipo == "status":
                    self.status_config = dados
                    self.update_progresso = None
                    if self.tela == "config":
                        self.mostrar_config()
                elif tipo == "update_check":
                    tem, msg, info = dados
                    self.status_config = msg
                    self.update_info = info if tem else {}
                    if self.tela == "config":
                        self.mostrar_config()
                elif tipo == "update_prog":
                    self.update_progresso = dados
                    if self.tela == "config" and self.aba == "Atualizar":
                        self.mostrar_config()
                elif tipo == "update_pronto":
                    self.update_progresso = None
                    ok, msg = updater.instalar_e_reabrir(dados)
                    self.status_config = msg
                    if ok:
                        self.after(600, self.destroy)
                    elif self.tela == "config":
                        self.mostrar_config()
        except queue.Empty:
            pass
        self.after(90, self._poll)

    def _esc(self, _e=None):
        self.pilot.parar()
        if self.tela in ("config", "pilot"):
            self.estado = "OUVINDO"
            self.mostrar_principal()
        else:
            self.estado_set("PARADO")

    def _fechar_janela(self):
        # fechar não mata: fica acordado em segundo plano (atalho/ícone)
        if self.cfg.get("segundo_plano"):
            self.withdraw()
        else:
            self.destroy()


def main(servico=False, sem_entrada=False):
    if not servico and enviar_acordar():
        return  # já tinha um Nexus acordado: ele abriu a janela
    Nexus(servico=servico, sem_entrada=sem_entrada).mainloop()
