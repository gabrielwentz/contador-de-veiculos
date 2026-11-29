"""Testes da leitura de vídeo (Etapa 1).  Rode com:  pytest -q tests/test_video.py"""

import cv2
import numpy as np
import pytest

from contador.video import abrir_video, redimensionar


@pytest.fixture
def video_pequeno(tmp_path):
    caminho = tmp_path / "pequeno.mp4"
    w = cv2.VideoWriter(str(caminho), cv2.VideoWriter_fourcc(*"mp4v"), 12, (64, 48))
    for i in range(10):
        w.write(np.full((48, 64, 3), i * 20, np.uint8))
    w.release()
    return caminho


def test_abrir_video_le_metadados(video_pequeno):
    cap, info = abrir_video(video_pequeno)
    try:
        assert (info.largura, info.altura) == (64, 48)
        assert info.fps == pytest.approx(12, abs=0.5)
        assert info.total_frames == 10
        ok, quadro = cap.read()
        assert ok and quadro.shape == (48, 64, 3)
    finally:
        cap.release()


def test_abrir_video_inexistente(tmp_path):
    with pytest.raises(FileNotFoundError):
        abrir_video(tmp_path / "nao_existe.mp4")


def test_redimensionar_mantem_proporcao():
    q = np.zeros((1080, 1920, 3), np.uint8)
    menor, fator = redimensionar(q, 960)
    assert menor.shape == (540, 960, 3)
    assert fator == pytest.approx(0.5)


def test_redimensionar_largura_zero_nao_muda():
    q = np.zeros((100, 200, 3), np.uint8)
    mesmo, fator = redimensionar(q, 0)
    assert mesmo is q and fator == 1.0
