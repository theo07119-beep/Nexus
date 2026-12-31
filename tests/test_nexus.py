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

from nexus.render import entrada, config_scene, icone
from nexus import updater, voice
def test_entrada_e_config():
    assert entrada(0.5, 'orbe').size == (1920, 1200)
    assert entrada(0.5, 'rosto', 0.5).size == (960, 600)
    img, regioes = config_scene('Vozes', {'tema': 'orbe', 'voz': 'faber'},
                                vozes=voice.VOZES)
    assert img.size == (1920, 1200) and 'ouvir:faber' in regioes
    img, regioes = config_scene('Atualizar', {'tema': 'orbe'})
    assert 'verificar' in regioes
    assert icone(256).size == (256, 256)
def test_vozes_locais():
    assert [v[0] for v in voice.VOZES] == ['faber', 'cadu', 'faber-leve', 'cadu-calmo']
    assert all(v[0] in voice.AMOSTRAS for v in voice.VOZES)
def test_updater_versao():
    assert updater.VERSAO == '1.0.12'
    assert updater._versao_maior('1.0.13') and not updater._versao_maior('1.0.12')
    assert not updater._versao_maior('1.0.8')

def test_ferramentas_2026_12_26():
    assert interpretar('raiz quadrada de 144')[1]=='A raiz quadrada de 144 é 12.'
    assert interpretar('2 elevado a 10')[1]=='2 elevado a 10 é 1024.'
    assert interpretar('9 ao quadrado')[1]=='9 ao quadrado é 81.'
    assert interpretar('5 ao cubo')[1]=='5 ao cubo é 125.'
    assert '120 minutos' in interpretar('converte 2 horas para minutos')[1]
    assert 'raiz quadrada' in interpretar('ajuda')[1]

def test_calendario_2026_12_27():
    agora=datetime.datetime(2026,12,27,10,18)  # domingo
    assert interpretar('que dia da semana é 31/12/2026',agora)[1]=='31/12/2026 cai numa quinta-feira.'
    assert interpretar('que dia da semana é 27/12/2026',agora)[1]=='27/12/2026 cai num domingo.'
    assert interpretar('daqui a 5 dias',agora)[1]=='Daqui a 5 dias vai ser sexta-feira, 1 de janeiro de 2027.'
    assert interpretar('há 2 semanas atrás',agora)[1]=='Há 2 semanas atrás foi domingo, 13 de dezembro de 2026.'
    assert interpretar('quantos dias tem fevereiro de 2028',agora)[1]=='Fevereiro de 2028 tem 29 dias.'
    assert interpretar('quantos dias tem dezembro',agora)[1]=='Dezembro de 2026 tem 31 dias.'
    assert 'dia da semana' in interpretar('ajuda')[1]

def test_mmc_mdc_2026_12_28():
    assert interpretar('mmc de 4 e 6')[1]=='O MMC de 4 e 6 é 12.'
    assert interpretar('mdc de 12 e 18')[1]=='O MDC de 12 e 18 é 6.'
    assert interpretar('mmc de 2, 3 e 5')[1]=='O MMC de 2, 3 e 5 é 30.'
    assert 'MMC e MDC' in interpretar('ajuda')[1]

def test_reforco_2026_12_28():
    assert interpretar('simplifica 12/18')[1]=='12/18 simplificada é 2/3.'
    assert interpretar('divisores de 12')[1]=='Os divisores de 12 são: 1, 2, 3, 4, 6, 12.'
    assert interpretar('área do quadrado lado 5')[1]=='A área do quadrado de lado 5 é 25.'
    assert interpretar('área do retângulo 3 por 4')[1]=='A área do retângulo 3 por 4 é 12.'
    assert interpretar('área do triângulo base 6 altura 4')[1]=='A área do triângulo de base 6 e altura 4 é 12.'
    assert interpretar('perímetro do retângulo 3 por 4')[1]=='O perímetro do retângulo 3 por 4 é 14.'
    assert 'área e perímetro' in interpretar('ajuda')[1]

def test_geometria_2026_12_29():
    assert interpretar('hipotenusa catetos 3 e 4')[1]=='Com catetos 3 e 4, a hipotenusa é 5.'
    assert interpretar('cateto hipotenusa 5 e cateto 3')[1]=='Com hipotenusa 5 e cateto 3, o outro cateto é 4.'
    assert interpretar('volume do cubo lado 3')[1]=='O volume do cubo de lado 3 é 27.'
    assert interpretar('volume da caixa 2 por 3 por 4')[1]=='O volume da caixa 2 por 3 por 4 é 24.'
    assert '113,0973' in interpretar('volume do cilindro raio 3 altura 4')[1]
    assert interpretar('regra de três: 2 está para 10 assim como 5 está para quanto')[1]=='Se 2 está para 10, então 5 está para 25.'
    assert 'Pitágoras' in interpretar('ajuda')[1]

def test_matematica_2026_12_30():
    assert interpretar('bhaskara a 1 b -5 c 6')[1]=='Delta 1: x1 = 3 e x2 = 2.'
    assert 'não tem raiz real' in interpretar('equação do segundo grau a 1 b 0 c 1')[1]
    assert interpretar('juros simples de 1000 a 2% por mês por 3 meses')[1]=='Juros simples: 60 de juros, total 1060.'
    assert interpretar('juros compostos de 1000 a 10% por mês por 2 meses')[1]=='Juros compostos: 210 de juros, total 1210.'
    assert interpretar('velocidade média de 120 km em 2 horas')[1]=='A velocidade média é 60 km/h.'
    assert 'Bhaskara' in interpretar('ajuda')[1]


def test_leve_e_webcam_1_0_11():
    from nexus import leve, webcam
    from nexus.render import logo
    q = leve.qualidade(3840, 2160, cpus=8)
    assert q["escala"] <= 1600/1920 and q["fps_entrada"] <= 24  # sem exigir 4K
    q2 = leve.qualidade(1024, 600, cpus=2)
    assert q2["fraco"] and q2["fps_entrada"] == 15 and q2["pulso_ms"] == 400
    ok, msg = webcam.capturar_leve()  # sem câmera/cv2: aviso gracioso, nunca quebra
    assert isinstance(ok, bool) and msg
    assert logo(128).size == (128, 128)
    assert interpretar('tira foto da webcam')[0] == 'webcam'


def test_matematica_2026_12_31():
    assert interpretar('resolve 2x + 4 = 10')[1]=='x = 3.'
    assert interpretar('resolve x - 5 = 12')[1]=='x = 17.'
    assert interpretar('resolve 3x = 15')[1]=='x = 5.'
    assert interpretar('seno de 30 graus')[1]=='O seno de 30 graus é 0,5.'
    assert interpretar('cosseno de 60 graus')[1]=='O cosseno de 60 graus é 0,5.'
    assert interpretar('tangente de 45 graus')[1]=='A tangente de 45 graus é 1.'
    assert 'não existe' in interpretar('tangente de 90 graus')[1]
    assert interpretar('log de 100')[1]=='O log de 100 na base 10 é 2.'
    assert interpretar('log de 8 na base 2')[1]=='O log de 8 na base 2 é 3.'
    assert 'equação do primeiro grau' in interpretar('ajuda')[1]
