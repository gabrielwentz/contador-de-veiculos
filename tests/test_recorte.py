"""Testes do recorte de veículos.  Rode com:  pytest -q"""

import numpy as np

from contador.recorte import recortar


def quadro():
    img = np.zeros((100, 200, 3), np.uint8)
    img[40:60, 50:90] = 255          # "veículo" branco em x 50..89, y 40..59
    return img


def test_sem_margem_devolve_a_caixa():
    r = recortar(quadro(), (50, 40, 40, 20), margem=0.0)
    assert r.shape == (20, 40, 3)
    assert r.min() == 255


def test_margem_amplia_dos_dois_lados():
    r = recortar(quadro(), (50, 40, 40, 20), margem=0.1)   # +4 px em x, +2 px em y de cada lado
    assert r.shape == (24, 48, 3)


def test_caixa_na_borda_e_limitada():
    img = quadro()
    r = recortar(img, (-10, 90, 30, 30), margem=0.1)
    assert r.shape[0] >= 1 and r.shape[1] >= 1
    assert r.shape[0] <= img.shape[0] and r.shape[1] <= img.shape[1]


def test_caixa_fora_da_imagem_nao_fica_vazia():
    r = recortar(quadro(), (500, 500, 10, 10), margem=0.0)
    assert r.size > 0


def test_devolve_copia():
    img = quadro()
    r = recortar(img, (50, 40, 40, 20), margem=0.0)
    img[:] = 0
    assert r.min() == 255
