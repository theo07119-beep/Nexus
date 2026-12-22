import sys,time,datetime
from .datas import data_extenso
def main():
    if "--screenshot" in sys.argv:
        tema="rosto" if "--rosto" in sys.argv else "orbe"
        saida=sys.argv[sys.argv.index("--screenshot")+1]
        from .render import scene
        scene(tema,hora=time.strftime("%H:%M"),data=data_extenso(datetime.date.today())).save(saida);print(saida)
    elif "--comando" in sys.argv:
        from .funcoes import interpretar
        tipo,resposta=interpretar(sys.argv[sys.argv.index("--comando")+1])
        print(resposta or "Isso eu pergunto ao cérebro configurado.")
    else:
        from .app import main as abrir;abrir()
if __name__=="__main__":main()
