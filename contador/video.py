"""Leitura e escrita de vídeo com OpenCV (Etapa 1 do guia).

Um vídeo é uma sequência de quadros (imagens BGR, arrays NumPy de forma
altura x largura x 3). O `cv2.VideoCapture` entrega um quadro por vez com
`cap.read()` e informa os metadados com `cap.get(cv2.CAP_PROP_...)`.

Interface que o restante do pipeline espera (não mude as assinaturas):

    cap, info = abrir_video(caminho)           # info.largura, info.altura, info.fps, info.total_frames
    menor, fator = redimensionar(quadro, 960)  # fator = nova_largura / largura_original
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np


@dataclass
class InfoVideo:
    caminho: str
    largura: int
    altura: int
    fps: float
    total_frames: int   # estimativa do container; pode ser 0 ou impreciso

    @property
    def duracao_s(self) -> float:
        return self.total_frames / self.fps if self.fps > 0 else 0.0


def abrir_video(caminho: str | Path) -> tuple[cv2.VideoCapture, InfoVideo]:
    caminho = str(caminho)
    if not Path(caminho).exists():
        raise FileNotFoundError(caminho)
    # >>> TODO: abra com cv2.VideoCapture (erro RuntimeError se não abrir); leia FPS, largura, altura e nº de quadros com cap.get(cv2.CAP_PROP_...); use 30 quando o FPS vier <= 0 ou > 240
    raise NotImplementedError("TODO — veja a instrução acima e o guia")
    # <<< TODO


def ler_quadro(caminho: str | Path, indice: int = 0) -> np.ndarray:
    """Lê um único quadro (usado pelas ferramentas)."""
    cap, _ = abrir_video(caminho)
    try:
        cap.set(cv2.CAP_PROP_POS_FRAMES, indice)
        ok, quadro = cap.read()
        if not ok:
            raise RuntimeError(f"Não foi possível ler o quadro {indice} de {caminho}")
        return quadro
    finally:
        cap.release()


def redimensionar(quadro: np.ndarray, largura: int) -> tuple[np.ndarray, float]:
    """Redimensiona mantendo a proporção. Retorna (quadro, fator de escala).

    `largura <= 0` ou igual à atual: devolve o próprio quadro e fator 1.0.
    """
    # >>> TODO: calcule fator = largura / largura_atual e a nova altura (arredondada); use cv2.resize com INTER_AREA para reduzir e INTER_LINEAR para ampliar
    raise NotImplementedError("TODO — veja a instrução acima e o guia")
    # <<< TODO


def criar_escritor(caminho: str | Path, fps: float, largura: int, altura: int) -> cv2.VideoWriter:
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    escritor = cv2.VideoWriter(str(caminho), fourcc, fps, (largura, altura))
    if not escritor.isOpened():
        raise RuntimeError(f"Não foi possível criar o vídeo de saída {caminho}")
    return escritor
