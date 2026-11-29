"""Junta as etapas e grava as saídas. NÃO ALTERE: o professor corrige a partir delas.

Saídas em <saida>/:
    veiculos.txt        id;tipo;sentido — uma linha por veículo contado
    recortes/<id>.jpg   imagem de cada veículo, no instante em que cruzou a linha
    anotado.mp4         vídeo com as marcações (só com salvar_video=True)

Com mostrar=True, abre uma janela com o vídeo e as marcações enquanto processa
(q ou Esc encerra antes do fim, gravando o que já foi contado).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import cv2

from .config import carregar_config
from .contagem import ContadorLinha
from .deteccao import DetectorYOLO
from .parametros import Parametros
from .rastreamento import RastreadorCentroides
from .recorte import recortar
from .video import abrir_video, criar_escritor, redimensionar
from .visualizacao import desenhar_quadro


JANELA = "contador  [q: encerrar]"   # sem acentos: o backend Qt do OpenCV não acha janelas com acento


def executar(video, config, saida, salvar_video: bool = False, mostrar: bool = False,
             parametros: Parametros | None = None) -> list[dict]:
    """Processa o vídeo e devolve a lista de veículos contados ({id, tipo, sentido})."""
    p = parametros or Parametros()
    if mostrar and sys.platform.startswith("linux") and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        print("aviso: sem tela disponível; seguindo sem mostrar o vídeo")
        mostrar = False
    saida = Path(saida)
    pasta_recortes = saida / "recortes"
    pasta_recortes.mkdir(parents=True, exist_ok=True)
    for antigo in pasta_recortes.glob("*.jpg"):   # não mistura com recortes de uma execução anterior
        antigo.unlink()

    cap, info = abrir_video(video)
    cfg_original = carregar_config(config)
    detector = DetectorYOLO(p)
    rastreador = RastreadorCentroides(p)
    escritor = None
    cfg = contador = None
    recorte_pronto = True   # vira False se recortar() ainda levantar NotImplementedError (antes da etapa 6)
    veiculos: list[dict] = []
    frame = -1
    try:
        while True:
            ok, original = cap.read()
            if not ok:
                break
            frame += 1
            quadro, fator = redimensionar(original, p.largura_processamento)
            if contador is None:   # primeiro quadro: escala a linha para a resolução de processamento
                cfg = cfg_original.escalada(fator)
                contador = ContadorLinha(cfg.linha[0], cfg.linha[1], p)
                if salvar_video:
                    escritor = criar_escritor(saida / "anotado.mp4", info.fps, quadro.shape[1], quadro.shape[0])

            trilhas = rastreador.atualizar(detector.detectar(quadro))
            novos = contador.atualizar(trilhas, frame)

            por_id = {t.id: t for t in trilhas}
            for ev in novos:
                trilha = por_id[ev.id_trilha]
                veiculos.append({"id": trilha.id, "tipo": trilha.classe, "sentido": cfg.sentidos[ev.sentido]})
                if recorte_pronto:
                    try:
                        img = recortar(original, tuple(v / fator for v in trilha.bbox), p.margem_recorte)
                    except NotImplementedError:
                        recorte_pronto = False
                        print("aviso: recortar() ainda não implementado (etapa 6); recortes não serão salvos")
                    else:
                        cv2.imwrite(str(pasta_recortes / f"{trilha.id}.jpg"), img)

            if escritor is not None or mostrar:
                anotado = desenhar_quadro(quadro, cfg, trilhas, contador, frame, bool(novos))
                if escritor is not None:
                    escritor.write(anotado)
                if mostrar:
                    try:
                        cv2.imshow(JANELA, anotado)
                        if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
                            print("encerrado pelo usuário")
                            break
                    except cv2.error:   # sem tela (servidor, WSL): segue sem janela
                        mostrar = False
                        print("aviso: não foi possível abrir a janela; seguindo sem mostrar o vídeo")
            if frame % 300 == 0 and frame > 0:
                print(f"  quadro {frame}/{info.total_frames}: {len(veiculos)} veículos", flush=True)
    finally:
        cap.release()
        if escritor is not None:
            escritor.release()
        if mostrar:
            cv2.destroyAllWindows()

    with open(saida / "veiculos.txt", "w", encoding="utf-8") as f:
        f.write("id;tipo;sentido\n")
        for v in veiculos:
            f.write(f"{v['id']};{v['tipo']};{v['sentido']}\n")
    return veiculos
