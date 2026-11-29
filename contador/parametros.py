"""Parâmetros do algoritmo. Ajuste os valores padrão para os vídeos de desenvolvimento.

Os mesmos valores serão usados nos vídeos de teste (que você não verá): prefira
valores que funcionem bem em todos os vídeos a valores ajustados para um só.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Parametros:
    # vídeo
    largura_processamento: int = 960   # quadros são reduzidos para esta largura (0 = não reduz)

    # detecção (YOLO)
    modelo_yolo: str = "yolo11n.pt"    # arquivo de pesos em modelos/
    confianca_minima: float = 0.30     # descarta detecções com confiança menor
    tamanho_yolo: int = 640            # lado da imagem de entrada da rede (múltiplo de 32)
    area_minima: int = 600             # px², na resolução de processamento

    # rastreamento
    distancia_maxima: float = 80.0     # px entre centroides em quadros consecutivos
    max_frames_perdido: int = 10       # quadros sem detecção antes de descartar a trilha

    # contagem
    idade_minima: int = 3              # trilhas mais novas que isso não são contadas

    # recorte
    margem_recorte: float = 0.1        # fração da caixa acrescentada em volta de cada recorte
