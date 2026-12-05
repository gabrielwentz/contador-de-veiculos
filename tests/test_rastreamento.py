"""Testes do rastreador.  Rode com:  pytest -q"""

from contador.deteccao import Deteccao
from contador.parametros import Parametros
from contador.rastreamento import RastreadorCentroides


def det(x, y):
    return Deteccao(bbox=(int(x) - 5, int(y) - 5, 10, 10), centroide=(float(x), float(y)))


def ids_por_x(trilhas):
    return {round(t.centroide[0]): t.id for t in trilhas if t.visivel}


def test_ids_estaveis_com_dois_objetos():
    r = RastreadorCentroides(Parametros(distancia_maxima=30))
    r.atualizar([det(10, 10), det(100, 10)])
    ids0 = ids_por_x(r.trilhas.values())
    for passo in range(1, 6):
        r.atualizar([det(100, 10 + 8 * passo), det(10, 10 + 8 * passo)])   # ordem trocada de propósito
    ids = ids_por_x(r.trilhas.values())
    assert ids[10] == ids0[10] and ids[100] == ids0[100]
    assert len(r.trilhas) == 2


def test_objetos_que_se_aproximam_nao_trocam_id():
    r = RastreadorCentroides(Parametros(distancia_maxima=40))
    r.atualizar([det(0, 0), det(60, 0)])
    a, b = sorted(r.trilhas.values(), key=lambda t: t.centroide[0])
    r.atualizar([det(12, 0), det(48, 0)])
    a2, b2 = sorted(r.trilhas.values(), key=lambda t: t.centroide[0])
    assert (a.id, b.id) == (a2.id, b2.id)


def test_salto_grande_cria_nova_trilha():
    r = RastreadorCentroides(Parametros(distancia_maxima=20, max_frames_perdido=5))
    r.atualizar([det(0, 0)])
    r.atualizar([det(200, 0)])
    assert len(r.trilhas) == 2
    perdida = [t for t in r.trilhas.values() if not t.visivel]
    assert len(perdida) == 1 and perdida[0].frames_perdido == 1


def test_trilha_removida_apos_max_frames_perdido():
    r = RastreadorCentroides(Parametros(max_frames_perdido=3))
    r.atualizar([det(0, 0)])
    for _ in range(3):
        r.atualizar([])
    assert len(r.trilhas) == 1          # ainda tolerada
    r.atualizar([])
    assert len(r.trilhas) == 0


def test_idade_e_historico():
    r = RastreadorCentroides(Parametros())
    for i in range(4):
        r.atualizar([det(10 + 5 * i, 10)])
    (t,) = r.trilhas.values()
    assert t.idade == 4
    assert len(t.historico) == 4
    assert t.centroide == (25.0, 10.0)


def test_reaparece_depois_de_perdida():
    r = RastreadorCentroides(Parametros(distancia_maxima=30, max_frames_perdido=5))
    r.atualizar([det(0, 0)])
    tid = next(iter(r.trilhas))
    r.atualizar([])                      # oclusão de um quadro
    r.atualizar([det(10, 0)])
    assert list(r.trilhas) == [tid]
    assert r.trilhas[tid].frames_perdido == 0


def det_classe(x, y, classe):
    d = det(x, y)
    d.classe = classe
    return d


def test_classe_da_trilha_e_a_mais_votada():
    r = RastreadorCentroides(Parametros(distancia_maxima=30))
    for passo, classe in enumerate(["carro", "caminhao", "carro", "carro", "caminhao"]):
        r.atualizar([det_classe(10, 10 + 5 * passo, classe)])
    (t,) = r.trilhas.values()
    assert t.votos_classe["carro"] == 3 and t.votos_classe["caminhao"] == 2
    assert t.classe == "carro"


def test_veiculo_rapido_mantem_id():
    # anda 30 px por quadro, mais que distancia_maxima: só a previsão pela velocidade segura o id
    r = RastreadorCentroides(Parametros(distancia_maxima=25))
    r.atualizar([det(0, 0)])
    r.atualizar([det(0, 20)])
    for passo in range(1, 5):
        r.atualizar([det(0, 20 + 30 * passo)])
    assert len(r.trilhas) == 1
