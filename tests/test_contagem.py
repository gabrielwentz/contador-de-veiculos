"""Testes da geometria e da lógica de contagem.  Rode com:  pytest -q"""

from contador.contagem import ContadorLinha, lado_da_linha, segmentos_se_cruzam
from contador.parametros import Parametros
from contador.rastreamento import Trilha

A, B = (0.0, 10.0), (100.0, 10.0)   # linha horizontal em y = 10, orientada para a direita


def test_lado_da_linha():
    assert lado_da_linha((50, 20), A, B) == 1      # abaixo (y maior) = lado positivo
    assert lado_da_linha((50, 0), A, B) == -1
    assert lado_da_linha((50, 10), A, B) == 0
    assert lado_da_linha((50, 20), B, A) == -1     # inverter a orientação troca o sinal


def test_segmentos_se_cruzam():
    assert segmentos_se_cruzam((50, 0), (50, 20), A, B)
    assert not segmentos_se_cruzam((150, 0), (150, 20), A, B)   # cruza a RETA, mas fora do segmento
    assert not segmentos_se_cruzam((50, 0), (50, 5), A, B)      # não chega na linha
    assert segmentos_se_cruzam((50, 0), (50, 10), A, B)         # toca a linha
    assert segmentos_se_cruzam((0, 0), (0, 20), A, B)           # passa pela extremidade


def _trilha_passando(ys, x=50.0, tid=1):
    """Simula uma trilha visível cujos centroides percorrem `ys`."""
    t = Trilha(id=tid, centroide=(x, ys[0]), bbox=(0, 0, 1, 1))
    for i, y in enumerate(ys):
        t.centroide = (x, y)
        t.idade = i + 1
        t.frames_perdido = 0
        yield t


def _rodar(cont, ys, x=50.0, tid=1):
    for f, t in enumerate(_trilha_passando(ys, x, tid)):
        cont.atualizar([t], f)


def test_conta_uma_vez_no_sentido_certo():
    cont = ContadorLinha(A, B, Parametros(idade_minima=1))
    _rodar(cont, [0, 4, 8, 12, 16, 20, 8, 20])   # desce, volta e desce de novo
    assert cont.total == 1
    assert cont.por_sentido == {"positivo": 1, "negativo": 0}


def test_sentido_negativo():
    cont = ContadorLinha(A, B, Parametros(idade_minima=1))
    _rodar(cont, [20, 15, 5, 0])
    assert cont.por_sentido == {"positivo": 0, "negativo": 1}


def test_centroide_exatamente_sobre_a_linha():
    cont = ContadorLinha(A, B, Parametros(idade_minima=1))
    _rodar(cont, [0, 5, 10, 10, 15])
    assert cont.total == 1


def test_fora_do_segmento_nao_conta():
    cont = ContadorLinha(A, B, Parametros(idade_minima=1))
    _rodar(cont, [0, 5, 15, 20], x=150.0)
    assert cont.total == 0


def test_trilha_jovem_nao_conta():
    cont = ContadorLinha(A, B, Parametros(idade_minima=5))
    _rodar(cont, [5, 15])            # só 2 quadros de vida
    assert cont.total == 0


def test_trilha_invisivel_e_ignorada():
    cont = ContadorLinha(A, B, Parametros(idade_minima=1))
    t = Trilha(id=1, centroide=(50, 0), bbox=(0, 0, 1, 1))
    cont.atualizar([t], 0)
    t.centroide, t.idade, t.frames_perdido = (50, 20), 2, 1   # posição "prevista", sem detecção
    cont.atualizar([t], 1)
    assert cont.total == 0


def test_eventos_registrados():
    cont = ContadorLinha(A, B, Parametros(idade_minima=1))
    _rodar(cont, [0, 20], tid=7)
    assert len(cont.eventos) == 1
    ev = cont.eventos[0]
    assert ev.id_trilha == 7 and ev.sentido == "positivo" and ev.frame == 1


def test_duas_trilhas_no_mesmo_veiculo_contam_uma_vez():
    cont = ContadorLinha(A, B, Parametros(idade_minima=1))
    a = Trilha(id=1, centroide=(50, 0), bbox=(0, 0, 1, 1))
    b = Trilha(id=2, centroide=(55, 2), bbox=(0, 0, 1, 1))
    cont.atualizar([a, b], 0)
    a.centroide, b.centroide = (50, 20), (55, 18)
    a.idade = b.idade = 2
    cont.atualizar([a, b], 1)
    assert cont.total == 1
