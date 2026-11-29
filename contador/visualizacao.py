"""Desenhos sobre o quadro: linha de contagem, trilhas e placar."""

from __future__ import annotations

import colorsys

import cv2
import numpy as np

from .config import ConfigCena

AMARELO = (0, 255, 255)
VERDE = (0, 200, 0)
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)


def cor_id(i: int) -> tuple[int, int, int]:
    """Uma cor diferente e estável para cada id."""
    r, g, b = colorsys.hsv_to_rgb((i * 0.61803398875) % 1.0, 0.85, 1.0)
    return int(b * 255), int(g * 255), int(r * 255)


def _pt(p) -> tuple[int, int]:
    return int(round(p[0])), int(round(p[1]))


def texto(img: np.ndarray, linhas: list[str], y0: int = 24) -> None:
    """Escreve linhas de texto no canto superior esquerdo, com contorno para ler em qualquer fundo."""
    for i, t in enumerate(linhas):
        org = (10, y0 + i * 24)
        cv2.putText(img, t, org, cv2.FONT_HERSHEY_SIMPLEX, 0.6, PRETO, 4, cv2.LINE_AA)
        cv2.putText(img, t, org, cv2.FONT_HERSHEY_SIMPLEX, 0.6, BRANCO, 1, cv2.LINE_AA)


def desenhar_cena(img: np.ndarray, cfg: ConfigCena, espessura: int = 2) -> np.ndarray:
    """Desenha a linha de contagem e uma seta apontando para o lado positivo."""
    a, b = cfg.linha
    cv2.line(img, _pt(a), _pt(b), AMARELO, espessura, cv2.LINE_AA)
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = np.hypot(dx, dy) or 1.0
    nx, ny = -dy / n, dx / n          # normal que aponta para o lado positivo (y para baixo)
    comp = max(25.0, 0.08 * n)
    ponta = (mx + nx * comp, my + ny * comp)
    cv2.arrowedLine(img, _pt((mx, my)), _pt(ponta), AMARELO, espessura, cv2.LINE_AA, tipLength=0.3)
    cv2.putText(img, f"+ {cfg.sentidos['positivo']}", _pt((ponta[0] + 5, ponta[1] + 5)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, AMARELO, 1, cv2.LINE_AA)
    return img


def desenhar_trilhas(img: np.ndarray, trilhas) -> None:
    """Caixa, id, tipo e trajetória de cada trilha visível (verde depois de contada)."""
    for t in trilhas:
        if not t.visivel:
            continue
        cor = VERDE if t.contada else cor_id(t.id)
        x, y, w, h = t.bbox
        cv2.rectangle(img, (x, y), (x + w, y + h), cor, 2)
        hist = np.round(np.array(t.historico)).astype(np.int32)
        if len(hist) > 1:
            cv2.polylines(img, [hist], False, cor, 2, cv2.LINE_AA)
        cv2.putText(img, f"#{t.id} {t.classe}", (x, max(12, y - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, cor, 1,
                    cv2.LINE_AA)


def desenhar_quadro(quadro, cfg: ConfigCena, trilhas, contador, frame: int, houve_contagem: bool = False):
    """Quadro completo: linha, trilhas e placar por sentido."""
    img = quadro.copy()
    desenhar_cena(img, cfg, espessura=4 if houve_contagem else 2)
    desenhar_trilhas(img, trilhas)
    rp, rn = cfg.sentidos["positivo"], cfg.sentidos["negativo"]
    texto(img, [f"TOTAL: {contador.total}",
                f"{rp}: {contador.por_sentido['positivo']}   {rn}: {contador.por_sentido['negativo']}",
                f"quadro {frame}"])
    return img
