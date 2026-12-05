"""Recorte (imagem) de cada veículo contado.

Quando um veículo cruza a linha, o pipeline chama `recortar` com o quadro na
resolução ORIGINAL do vídeo e a caixa do veículo já convertida para essas
coordenadas, e grava o resultado em <saida>/recortes/<id>.jpg.

Cuidados:
  * a caixa pode encostar ou passar da borda da imagem: limite as coordenadas
    a [0, largura] e [0, altura] antes de fatiar o array;
  * uma pequena margem em volta da caixa deixa o recorte mais fácil de
    conferir (o YOLO costuma cortar retrovisores e para-choques);
  * fatiar um array do NumPy devolve uma *visão* do quadro: devolva uma cópia,
    senão o recorte muda se o quadro for desenhado depois.

Interface que o pipeline espera (não mude a assinatura):

    img = recortar(quadro_bgr, (x, y, largura, altura), margem)
"""

from __future__ import annotations

import math

import numpy as np


def recortar(quadro: np.ndarray, bbox: tuple[float, float, float, float], margem: float = 0.1) -> np.ndarray:
    """Devolve uma cópia da região `bbox` de `quadro`, ampliada por `margem`.

    `margem` é uma fração do tamanho da caixa acrescentada a cada lado
    (0.1 = 10% da largura à esquerda e à direita, 10% da altura em cima e
    embaixo). O resultado nunca sai da imagem e nunca é vazio: a caixa tem
    pelo menos 1x1 pixel.
    """
    altura, largura = quadro.shape[:2]
    x, y, w, h = bbox
    mx, my = margem * w, margem * h

    x1 = math.floor(x - mx)
    y1 = math.floor(y - my)
    x2 = math.ceil(x + w + mx)
    y2 = math.ceil(y + h + my)

    # limita às bordas, garantindo pelo menos 1x1 pixel
    x1 = min(max(x1, 0), largura - 1)
    y1 = min(max(y1, 0), altura - 1)
    x2 = min(max(x2, x1 + 1), largura)
    y2 = min(max(y2, y1 + 1), altura)

    return quadro[y1:y2, x1:x2].copy()
