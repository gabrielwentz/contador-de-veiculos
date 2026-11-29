#!/usr/bin/env python3
"""Roda contador.py em todos os vídeos de uma pasta: videos/<nome> + configs/<nome>.json -> saidas/<nome>/.

    python ferramentas/rodar_lote.py
    python ferramentas/rodar_lote.py --repo entregas/maria --videos teste/videos --configs teste/configs \\
        --saidas teste/saidas/maria                                   # professor, na correção

Uma falha em um vídeo não interrompe os demais; o log de cada um fica em <saida>/log.txt.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=RAIZ, type=Path, help="repositório cujo contador.py será usado")
    ap.add_argument("--videos", default=RAIZ / "videos", type=Path)
    ap.add_argument("--configs", default=RAIZ / "configs", type=Path)
    ap.add_argument("--saidas", default=RAIZ / "saidas", type=Path)
    ap.add_argument("--salvar-video", action="store_true")
    a = ap.parse_args(argv)

    falhas = 0
    for video in sorted(a.videos.glob("*.mp4")):
        config, saida = a.configs / f"{video.stem}.json", a.saidas / video.stem
        if not config.exists():
            print(f"[pulado] {video.name}: falta {config}")
            continue
        saida.mkdir(parents=True, exist_ok=True)
        cmd = [sys.executable, "contador.py", "--video", str(video.resolve()), "--config", str(config.resolve()),
               "--saida", str(saida.resolve()), "--sem-janela"] + (["--salvar-video"] if a.salvar_video else [])
        print(f"[rodando] {video.name} ...", flush=True)
        proc = subprocess.run(cmd, cwd=a.repo, capture_output=True, text=True)
        (saida / "log.txt").write_text(proc.stdout + "\n--- stderr ---\n" + proc.stderr, encoding="utf-8")
        if proc.returncode == 0:
            print("   " + proc.stdout.strip().splitlines()[-1])
        else:
            falhas += 1
            print(f"   ERRO: {(proc.stderr.strip().splitlines() or ['?'])[-1]}  (veja {saida / 'log.txt'})")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
