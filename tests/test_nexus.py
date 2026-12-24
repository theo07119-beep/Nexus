import sys;sys.path.insert(0,'src')
from nexus.pilot import Pilot
from nexus.config import Config
from nexus.render import scene,saudacao,data_extenso
import datetime
def test_pilot_exige_sim():
    p=Pilot();assert p.propor('abrir loja');assert p.confirmar('talvez') is None;assert p.confirmar('sim')
def test_pilot_recusa_senha():
    assert not Pilot().propor('digitar senha')
def test_config_preserva(tmp_path):
    c=Config(tmp_path/'c.json');c.set('tema','orbe');assert Config(tmp_path/'c.json').get('tema')=='orbe'
def test_saudacao_pelo_horario():
    assert saudacao('08:00')=='Bom dia';assert saudacao('11:59')=='Bom dia'
    assert saudacao('12:00')=='Boa tarde';assert saudacao('17:59')=='Boa tarde'
    assert saudacao('18:00')=='Boa noite';assert saudacao('23:30')=='Boa noite';assert saudacao('03:00')=='Boa noite'
def test_data_extenso():
    assert data_extenso(datetime.date(2026,12,22))=='terça-feira, 22 de dezembro'
    assert data_extenso(datetime.date(2027,1,1))=='sexta-feira, 1 de janeiro'
def test_cenas():
    assert scene('rosto').size==(1920,1200);assert scene('orbe').size==(1920,1200)

from nexus.funcoes import interpretar,calcular,backup_sem_segredos
def test_funcoes_locais():
    assert interpretar('que horas são')[0]=='hora'
    assert interpretar('que dia é hoje')[0]=='data'
    assert calcular('12 x 8')==96 and calcular('(2+3)*4')==20
    assert interpretar('quanto é 10/4')[1]=='Dá 2.5.'
    assert interpretar('me lembra de postar o vídeo às 14h')[0]=='lembrete'
    assert interpretar('temporizador de 5 minutos')[0]=='temporizador'
def test_backup_sem_chave(tmp_path):
    c=Config(tmp_path/'c.json');c.set('chave','segredo')
    assert 'chave' not in backup_sem_segredos(c)

def test_ferramentas_100():
    assert interpretar('20% de 150')[1]=='20% de 150 é 30.'
    assert 'milhas' in interpretar('converte 10 km para milhas')[1]
    assert interpretar('tabuada do 7')[1].startswith('7x1=7')
    assert interpretar('17 é primo')[1]=='17 é primo.'
    assert interpretar('fatorial de 5')[1]=='5! = 120'
    assert interpretar('média de 8, 9 e 10')[1]=='A média é 9.'
    assert interpretar('ajuda')[0]=='ajuda'
    assert interpretar('desconto de 10% em 200')[1].endswith('180.')

from nexus.render import proximo_pico
def test_proximo_pico():
    assert proximo_pico('09:30')==('10:00','próximo pico · em 30 min')
    assert proximo_pico('10:18')==('12:00','próximo pico · em 1h42')
    assert proximo_pico('17:00')==('17:30','próximo pico · em 30 min')
    assert proximo_pico('20:00')[0]=='10:00' and 'amanhã' in proximo_pico('20:00')[1]

from nexus.render import proxima_data_especial, progresso_pico
def test_data_especial_e_progresso():
    assert proxima_data_especial(datetime.date(2026,12,24))==('Natal','amanhã')
    assert proxima_data_especial(datetime.date(2026,12,25))==('Natal','é hoje')
    assert proxima_data_especial(datetime.date(2026,12,26))==('Ano Novo','em 6 dias')
    assert proxima_data_especial(datetime.date(2027,1,2))==('Aniversário','em 43 dias')
    assert progresso_pico('11:00')==0.5 and progresso_pico('10:00')==0.0
    assert 0 < progresso_pico('21:00') < 1
    assert interpretar('quantos dias faltam para o natal', datetime.datetime(2026,12,24,10,0))[1]=='Para o natal: é amanhã!'
