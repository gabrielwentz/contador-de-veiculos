#!/usr/bin/env python3
"""Marca a linha de contagem de um vídeo e salva configs/<video>.json.

Com janela:
    python ferramentas/marcar_linha.py --video videos/dev01.mp4

    clique   marca os dois pontos da linha
    i        inverte a seta (troca o lado positivo)
    r        recomeça
    s/Enter  salva          q/Esc  sai sem salvar

Sem janela:
    python ferramentas/marcar_linha.py --video videos/dev01.mp4 --linha 100 700 1820 700 --previa cena.png

A seta aponta para o lado positivo (--positivo, padrão "descendo").
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from contador.config import ConfigCena, salvar_config  # noqa: E402
from contador.video import ler_quadro  # noqa: E402
from contador.visualizacao import desenhar_cena  # noqa: E402

JANELA = "marcar linha  [clique: pontos | i: inverter | r: recomecar | s: salvar | q: sair]"  # sem acento (Qt)


def interativo(quadro, sentidos) -> ConfigCena | None:
    escala = min(1.0, 1280 / quadro.shape[1], 800 / quadro.shape[0])
    pts: list[tuple[float, float]] = []

    def ao_clicar(evento, x, y, *_):
        if evento == cv2.EVENT_LBUTTONDOWN and len(pts) < 2:
            pts.append((x / escala, y / escala))

    cv2.namedWindow(JANELA)
    cv2.setMouseCallback(JANELA, ao_clicar)
    while True:
        img = quadro.copy()
        for p in pts:
            cv2.circle(img, (int(p[0]), int(p[1])), 6, (0, 0, 255), -1)
        if len(pts) == 2:
            desenhar_cena(img, ConfigCena((pts[0], pts[1]), sentidos), espessura=3)
        cv2.imshow(JANELA, cv2.resize(img, None, fx=escala, fy=escala))
        k = cv2.waitKey(30) & 0xFF
        if k in (ord("q"), 27):
            cv2.destroyAllWindows()
            return None
        if k == ord("r"):
            pts.clear()
        if k == ord("i") and len(pts) == 2:
            pts.reverse()
        if k in (ord("s"), 13) and len(pts) == 2:
            cv2.destroyAllWindows()
            return ConfigCena((pts[0], pts[1]), sentidos)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--video", required=True)
    ap.add_argument("--saida", help="JSON de saída (padrão: configs/<nome do vídeo>.json)")
    ap.add_argument("--quadro", type=int, default=0, help="quadro mostrado")
    ap.add_argument("--linha", type=float, nargs=4, metavar=("X1", "Y1", "X2", "Y2"), help="define a linha sem janela")
    ap.add_argument("--positivo", default="descendo", help="rótulo do lado para onde a seta aponta")
    ap.add_argument("--negativo", default="subindo", help="rótulo do outro lado")
    ap.add_argument("--previa", help="salva uma imagem com a linha desenhada")
    a = ap.parse_args(argv)

    saida = Path(a.saida) if a.saida else RAIZ / "configs" / f"{Path(a.video).stem}.json"
    quadro = ler_quadro(a.video, a.quadro)
    sentidos = {"positivo": a.positivo, "negativo": a.negativo}
    if a.linha:
        x1, y1, x2, y2 = a.linha
        cfg = ConfigCena(((x1, y1), (x2, y2)), sentidos)
    else:
        cfg = interativo(quadro, sentidos)
        if cfg is None:
            print("Cancelado; nada foi salvo.")
            return 1

    salvar_config(cfg, saida)
    print(f"Configuração salva em {saida}")
    if a.previa:
        cv2.imwrite(a.previa, desenhar_cena(quadro.copy(), cfg, espessura=3))
        print(f"Prévia salva em {a.previa}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
