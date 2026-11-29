#!/usr/bin/env python3
"""Mostra na tela o resultado do pipeline até a etapa N do guia.

    python ferramentas/ver_etapa.py --etapa 1 --video videos/dev01.mp4
    python ferramentas/ver_etapa.py --etapa 3 --video videos/dev01.mp4 --config configs/dev01.json

    1  vídeo reduzido, com nº do quadro               (video.py)
    2  os dois lados da linha de contagem             (+ lado_da_linha)
    3  caixas do detector com o tipo                  (+ deteccao.py)
    4  ids e trajetórias                              (+ rastreamento.py)
    5  placar por sentido                             (+ contagem.py)
    6  recorte de cada veículo contado                (+ recorte.py)

Teclas: espaço pausa/avança um quadro, q sai. Sem janela (WSL, servidor):
--salvar arquivo.mp4 (.png na etapa 2).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from contador.config import carregar_config  # noqa: E402
from contador.parametros import Parametros  # noqa: E402
from contador.video import abrir_video, criar_escritor, redimensionar  # noqa: E402
from contador.visualizacao import desenhar_cena, desenhar_quadro, desenhar_trilhas, texto  # noqa: E402

JANELA = "ver etapa  [espaco: pausa | q: sair]"   # sem acentos: o backend Qt não acha janelas com acento


def lados_da_linha(quadro, cfg):
    """Etapa 2: pontos verdes no lado positivo, vermelhos no negativo."""
    from contador.contagem import lado_da_linha

    img = quadro.copy()
    passo = max(12, quadro.shape[1] // 60)
    for y in range(passo // 2, quadro.shape[0], passo):
        for x in range(passo // 2, quadro.shape[1], passo):
            lado = lado_da_linha((x, y), *cfg.linha)
            if lado:
                cv2.circle(img, (x, y), 3, (0, 200, 0) if lado > 0 else (0, 0, 255), -1)
    desenhar_cena(img, cfg, espessura=3)
    texto(img, [f"verde: lado positivo ({cfg.sentidos['positivo']})",
                f"vermelho: lado negativo ({cfg.sentidos['negativo']})",
                "a seta deve apontar para o lado verde"])
    return img


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--etapa", type=int, required=True, choices=range(1, 7))
    ap.add_argument("--video", required=True)
    ap.add_argument("--config", help="configs/<video>.json (a partir da etapa 2)")
    ap.add_argument("--salvar", help="grava em arquivo em vez de abrir janela")
    ap.add_argument("--max-frames", type=int)
    a = ap.parse_args(argv)
    if a.etapa >= 2 and not a.config:
        ap.error(f"a etapa {a.etapa} precisa de --config")

    p = Parametros()
    cap, info = abrir_video(a.video)
    print(f"{Path(a.video).name}: {info.largura}x{info.altura}, {info.fps:.2f} quadros/s, {info.total_frames} quadros")
    ok, original = cap.read()
    quadro, fator = redimensionar(original, p.largura_processamento)
    cfg = carregar_config(a.config).escalada(fator) if a.config else None

    if a.etapa == 2:
        img = lados_da_linha(quadro, cfg)
        if a.salvar:
            cv2.imwrite(a.salvar, img)
        else:
            cv2.imshow(JANELA, img)
            while cv2.waitKey(50) & 0xFF not in (ord("q"), 27):
                pass
        return 0

    if a.etapa >= 3:
        from contador.deteccao import DetectorYOLO
        detector = DetectorYOLO(p)
    if a.etapa >= 4:
        from contador.rastreamento import RastreadorCentroides
        rastreador = RastreadorCentroides(p)
    if a.etapa >= 5:
        from contador.contagem import ContadorLinha
        contador = ContadorLinha(*cfg.linha, p)
    if a.etapa >= 6:
        from contador.recorte import recortar

    escritor = criar_escritor(a.salvar, info.fps, quadro.shape[1], quadro.shape[0]) if a.salvar else None
    frame, pausado = 0, False
    while ok and (a.max_frames is None or frame < a.max_frames):
        quadro, _ = redimensionar(original, p.largura_processamento)
        info_linhas = [f"quadro {frame}/{info.total_frames}",
                       f"{info.largura}x{info.altura} -> {quadro.shape[1]}x{quadro.shape[0]} (fator {fator:.3f})"]
        if a.etapa == 1:
            img = quadro.copy()
        elif a.etapa == 3:
            img = desenhar_cena(quadro.copy(), cfg)
            for d in detector.detectar(quadro):
                x, y, w, h = d.bbox
                cv2.rectangle(img, (x, y), (x + w, y + h), (255, 200, 0), 2)
                cv2.putText(img, d.classe, (x, max(12, y - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 200, 0), 1)
        elif a.etapa == 4:
            img = desenhar_cena(quadro.copy(), cfg)
            desenhar_trilhas(img, rastreador.atualizar(detector.detectar(quadro)))
        else:
            trilhas = rastreador.atualizar(detector.detectar(quadro))
            novos = contador.atualizar(trilhas, frame)
            img = desenhar_quadro(quadro, cfg, trilhas, contador, frame, bool(novos))
            info_linhas = []
            if a.etapa >= 6:
                por_id = {t.id: t for t in trilhas}
                for ev in novos:
                    t = por_id[ev.id_trilha]
                    rec = recortar(original, tuple(v / fator for v in t.bbox), p.margem_recorte)
                    print(f"  #{t.id} {t.classe} {cfg.sentidos[ev.sentido]}: recorte {rec.shape[1]}x{rec.shape[0]}")
                    if escritor is None:
                        cv2.imshow("recorte", rec)
        texto(img, info_linhas, y0=quadro.shape[0] - 40)

        if escritor is not None:
            escritor.write(img)
        else:
            cv2.imshow(JANELA, img)
            tecla = cv2.waitKey(0 if pausado else 1) & 0xFF
            if tecla in (ord("q"), 27):
                break
            if tecla == ord(" "):
                pausado = not pausado
        ok, original = cap.read()
        frame += 1

    cap.release()
    if escritor is not None:
        escritor.release()
    if a.etapa >= 5:
        print(f"total: {contador.total}  ({cfg.sentidos['positivo']}: {contador.por_sentido['positivo']}, "
              f"{cfg.sentidos['negativo']}: {contador.por_sentido['negativo']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
