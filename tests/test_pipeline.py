"""Teste de ponta a ponta (Etapa 7): veiculos.txt e recortes/.

Usa um vídeo minúsculo gerado na hora e um detector falso que "vê" um carro
descendo e uma moto subindo, para não depender do YOLO.
"""

import json

import cv2
import numpy as np

from contador import pipeline
from contador.deteccao import Deteccao
from contador.parametros import Parametros


class DetectorFalso:
    """Carro (x=40) descendo e moto (x=120) subindo, 6 px por quadro."""

    def __init__(self, parametros):
        self.frame = -1

    def detectar(self, quadro):
        self.frame += 1
        y_carro, y_moto = 10 + 6 * self.frame, 170 - 6 * self.frame
        return [Deteccao(bbox=(30, y_carro - 10, 20, 20), centroide=(40.0, float(y_carro)), classe="carro"),
                Deteccao(bbox=(115, y_moto - 8, 10, 16), centroide=(120.0, float(y_moto)), classe="moto")]


def test_grava_txt_e_recortes(tmp_path, monkeypatch):
    video = tmp_path / "mini.mp4"
    w = cv2.VideoWriter(str(video), cv2.VideoWriter_fourcc(*"mp4v"), 10, (160, 180))
    for _ in range(30):
        w.write(np.full((180, 160, 3), 60, np.uint8))
    w.release()
    config = tmp_path / "mini.json"
    config.write_text(json.dumps({"linha": [[0, 90], [160, 90]],
                                  "sentidos": {"positivo": "descendo", "negativo": "subindo"}}))
    monkeypatch.setattr(pipeline, "DetectorYOLO", DetectorFalso)

    saida = tmp_path / "saida"
    p = Parametros(largura_processamento=0, distancia_maxima=20, idade_minima=2)
    veiculos = pipeline.executar(video, config, saida, parametros=p)

    assert len(veiculos) == 2
    linhas = (saida / "veiculos.txt").read_text(encoding="utf-8").splitlines()
    assert linhas[0] == "id;tipo;sentido"
    registros = sorted(tuple(l.split(";")) for l in linhas[1:])
    assert [(tipo, sentido) for _, tipo, sentido in registros] == [("carro", "descendo"), ("moto", "subindo")]
    for id_, _, _ in registros:
        img = cv2.imread(str(saida / "recortes" / f"{id_}.jpg"))
        assert img is not None and img.size > 0
