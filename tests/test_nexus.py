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
    assert scene('rosto').size==(1600,1000);assert scene('orbe').size==(1600,1000)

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
