"""Detecção de veículos com YOLO (Etapa 3 do guia).

O YOLO é uma rede neural pré-treinada no conjunto COCO. Além da caixa de cada
veículo, ela dá o TIPO (carro, moto, onibus, caminhao), que vai para
`veiculos.txt`. Os pesos (`yolo11n.pt`, ~5 MB) são baixados para `modelos/`
na primeira execução; façam commit desse arquivo.

Leitura: Szeliski, Seção 6.3 (detectores de objetos; família YOLO).

Interface que o restante do pipeline espera (não mude as assinaturas):

    det = DetectorYOLO(parametros)
    deteccoes = det.detectar(quadro_bgr)      # -> lista de Deteccao
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .parametros import Parametros

RAIZ = Path(__file__).resolve().parents[1]

# classes de veículo no COCO -> nosso tipo
CLASSES_VEICULO = {2: "carro", 3: "moto", 5: "onibus", 7: "caminhao"}


@dataclass
class Deteccao:
    bbox: tuple[int, int, int, int]      # (x, y, largura, altura)
    centroide: tuple[float, float]       # (cx, cy)
    classe: str = "veiculo"              # carro, moto, onibus ou caminhao


class DetectorYOLO:
    def __init__(self, parametros: Parametros):
        from ultralytics import YOLO

        self.p = parametros
        pesos = RAIZ / "modelos" / parametros.modelo_yolo
        pesos.parent.mkdir(exist_ok=True)
        self.modelo = YOLO(str(pesos))

    def detectar(self, quadro: np.ndarray) -> list[Deteccao]:
        # >>> TODO: rode self.modelo no quadro (conf=self.p.confianca_minima, imgsz=self.p.tamanho_yolo, classes=list(CLASSES_VEICULO), verbose=False); converta cada caixa (xyxy) em Deteccao com bbox (x, y, w, h) inteiros, centroide e classe; descarte caixas com w * h < self.p.area_minima
        raise NotImplementedError("TODO — veja a instrução acima e o guia")
        # <<< TODO
