DIAS=("segunda-feira","terça-feira","quarta-feira","quinta-feira","sexta-feira","sábado","domingo")
MESES=("janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro")
def data_extenso(dt):return f"{DIAS[dt.weekday()]}, {dt.day} de {MESES[dt.month-1]}"
def saudacao(hora):
    try:h=int(str(hora).split(":")[0])
    except Exception:h=12
    return "Bom dia" if 5<=h<12 else "Boa tarde" if 12<=h<18 else "Boa noite"
