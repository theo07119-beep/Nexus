import sys, time, datetime
from .datas import data_extenso

def main():
    args = sys.argv[1:]
    if "--screenshot" in args:
        saida = args[args.index("--screenshot") + 1]
        from . import render
        from .config import Config
        cfg = Config()
        if "--config" in args:
            from .app import PROVEDOR_INFO
            from . import updater, voice
            aba = args[args.index("--config") + 1] if len(args) > args.index("--config") + 1 else "Cérebro"
            img, _ = render.config_scene(aba, cfg.d, "", updater.VERSAO, PROVEDOR_INFO, voice.VOZES)
        elif "--entrada" in args:
            img = render.entrada(0.85, cfg.get("tema") or "orbe")
        else:
            tema = "rosto" if "--rosto" in args else (cfg.get("tema") or "orbe")
            img = render.scene(tema, hora=time.strftime("%H:%M"),
                               data=data_extenso(datetime.date.today()),
                               hoje=datetime.date.today())
        img.save(saida); print(saida)
    elif "--comando" in args:
        from .funcoes import interpretar
        tipo, resposta = interpretar(args[args.index("--comando") + 1])
        print(resposta or "Isso eu pergunto ao cérebro configurado.")
    elif "--acordar" in args:
        from .app import enviar_acordar, main as abrir
        if not enviar_acordar():
            abrir()
    else:
        from .app import main as abrir
        abrir(servico="--servico" in args, sem_entrada="--sem-entrada" in args)

if __name__ == "__main__":
    main()
