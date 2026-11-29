"""Configuração da cena: onde fica a linha de contagem em cada vídeo.

configs/<video>.json:

    {
      "linha": [[x1, y1], [x2, y2]],
      "sentidos": {"positivo": "descendo", "negativo": "subindo"}
    }

As coordenadas estão em pixels do vídeo ORIGINAL. O lado positivo é o lado
para onde aponta a seta desenhada na linha (com y para baixo, fica à direita
de quem anda de P1 para P2). Os rótulos de `sentidos` vão para veiculos.txt.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

Ponto = tuple[float, float]


@dataclass
class ConfigCena:
    linha: tuple[Ponto, Ponto]
    sentidos: dict[str, str]

    def escalada(self, fator: float) -> "ConfigCena":
        """Cópia com as coordenadas multiplicadas por `fator`."""
        (x1, y1), (x2, y2) = self.linha
        return ConfigCena(((x1 * fator, y1 * fator), (x2 * fator, y2 * fator)), dict(self.sentidos))


def carregar_config(caminho: str | Path) -> ConfigCena:
    dados = json.loads(Path(caminho).read_text(encoding="utf-8"))
    p1, p2 = (tuple(map(float, p)) for p in dados["linha"])
    return ConfigCena((p1, p2), dados["sentidos"])


def salvar_config(cfg: ConfigCena, caminho: str | Path) -> None:
    (x1, y1), (x2, y2) = cfg.linha
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    Path(caminho).write_text(
        "{\n"
        f'  "linha": [[{round(x1)}, {round(y1)}], [{round(x2)}, {round(y2)}]],\n'
        f'  "sentidos": {json.dumps(cfg.sentidos, ensure_ascii=False)}\n'
        "}\n",
        encoding="utf-8",
    )
