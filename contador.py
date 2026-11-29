#!/usr/bin/env python3
"""Contador de veículos. NÃO altere os argumentos: o professor roda exatamente

    python contador.py --video videos/dev01.mp4 --config configs/dev01.json --saida saidas/dev01

e confere saidas/dev01/veiculos.txt e saidas/dev01/recortes/. Por padrão abre uma
janela com o vídeo e as marcações (q encerra); --sem-janela roda sem mostrar.
"""

import argparse
import sys
from pathlib import Path

from contador.pipeline import executar


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Conta, classifica e recorta os veículos que cruzam a linha.")
    ap.add_argument("--video", required=True, help="arquivo de vídeo")
    ap.add_argument("--config", required=True, help="configs/<video>.json com a linha de contagem")
    ap.add_argument("--saida", required=True, help="pasta para veiculos.txt e recortes/")
    ap.add_argument("--salvar-video", action="store_true", help="também grava anotado.mp4")
    ap.add_argument("--sem-janela", action="store_true", help="não mostra o vídeo (servidor, correção em lote)")
    a = ap.parse_args(argv)

    veiculos = executar(a.video, a.config, a.saida, salvar_video=a.salvar_video, mostrar=not a.sem_janela)
    print(f"{Path(a.video).name}: {len(veiculos)} veículos -> {Path(a.saida) / 'veiculos.txt'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
