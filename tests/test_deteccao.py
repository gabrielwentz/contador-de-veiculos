"""Testes do detector YOLO (Etapa 3).  Rode com:  pytest -q tests/test_deteccao.py"""

import cv2
import pytest

from contador.deteccao import DetectorYOLO
from contador.parametros import Parametros


@pytest.fixture(scope="module")
def imagem_onibus():
    from ultralytics.utils import ASSETS

    img = cv2.imread(str(ASSETS / "bus.jpg"))   # foto de exemplo do ultralytics: um ônibus e pessoas
    assert img is not None
    return img


def test_detecta_onibus_e_ignora_pessoas(imagem_onibus):
    deteccoes = DetectorYOLO(Parametros(area_minima=0)).detectar(imagem_onibus)
    assert len(deteccoes) >= 1
    assert all(d.classe in {"carro", "moto", "onibus", "caminhao"} for d in deteccoes)
    assert any(d.classe == "onibus" for d in deteccoes)


def test_caixa_e_centroide(imagem_onibus):
    for d in DetectorYOLO(Parametros(area_minima=0)).detectar(imagem_onibus):
        x, y, w, h = d.bbox
        assert all(isinstance(v, int) for v in d.bbox) and w > 0 and h > 0
        cx, cy = d.centroide
        assert x <= cx <= x + w and y <= cy <= y + h


def test_area_minima_descarta_caixas(imagem_onibus):
    assert DetectorYOLO(Parametros(area_minima=10**9)).detectar(imagem_onibus) == []
