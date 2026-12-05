"""Rastreamento: liga as detecções de um quadro às do quadro seguinte.

Sem rastreamento não há contagem confiável: um mesmo carro aparece em dezenas
de quadros e precisa ser contado uma vez só. Cada veículo vira uma `Trilha`
com um id estável ao longo do tempo.

O ponto de partida sugerido é o rastreador por centroides (vizinho mais
próximo com limite de distância). Melhorias possíveis, discutidas no
Szeliski: predição de movimento com filtro de Kalman (Seção 7.3, "Dynamic
snakes and CONDENSATION"), associação ótima (algoritmo húngaro,
scipy.optimize.linear_sum_assignment), IoU entre bboxes, fluxo óptico
(Seção 9.3) ou "tracking by detection" (Seção 9.4.4).

Interface que o pipeline espera (não mude as assinaturas):

    rast = RastreadorCentroides(parametros)
    trilhas = rast.atualizar(deteccoes)   # -> lista de Trilha ativas
"""

from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass, field

import numpy as np

from .deteccao import Deteccao
from .parametros import Parametros


@dataclass
class Trilha:
    id: int
    centroide: tuple[float, float]
    bbox: tuple[int, int, int, int]
    idade: int = 1                     # nº de quadros em que a trilha foi vista
    frames_perdido: int = 0            # quadros consecutivos sem detecção associada
    historico: deque = field(default_factory=lambda: deque(maxlen=50))
    votos_classe: Counter = field(default_factory=Counter)  # classe de cada detecção associada
    # estado usado pela contagem (contagem.py):
    contada: bool = False
    lado_anterior: int = 0             # último lado não nulo da linha (+1 / -1)
    ponto_anterior: tuple[float, float] | None = None  # centroide em que lado_anterior foi medido

    def __post_init__(self):
        self.historico.append(self.centroide)

    @property
    def classe(self) -> str:
        """Tipo do veículo: a classe mais frequente entre as detecções da trilha.

        Votar ao longo dos quadros é mais estável do que confiar na classe de um
        quadro só (o YOLO às vezes troca carro por caminhão em um quadro isolado).
        """
        if not self.votos_classe:
            return "veiculo"
        return self.votos_classe.most_common(1)[0][0]

    @property
    def visivel(self) -> bool:
        """True se a trilha foi associada a uma detecção NESTE quadro."""
        return self.frames_perdido == 0


class RastreadorCentroides:
    def __init__(self, parametros: Parametros):
        self.p = parametros
        self.trilhas: dict[int, Trilha] = {}
        self.proximo_id = 1

    @staticmethod
    def _posicao_prevista(t: Trilha) -> tuple[float, float]:
        """Onde a trilha deve estar neste quadro, supondo velocidade constante.

        Usa o deslocamento entre as duas últimas posições vistas. Se a trilha
        ficou alguns quadros sem detecção, anda proporcionalmente mais.
        """
        if len(t.historico) < 2:
            return t.centroide
        (x0, y0), (x1, y1) = t.historico[-2], t.historico[-1]
        passos = t.frames_perdido + 1
        return (x1 + (x1 - x0) * passos, y1 + (y1 - y0) * passos)

    def _nova_trilha(self, det: Deteccao) -> None:
        self.trilhas[self.proximo_id] = Trilha(
            id=self.proximo_id, centroide=det.centroide, bbox=det.bbox
        )
        self.trilhas[self.proximo_id].votos_classe[det.classe] += 1
        self.proximo_id += 1

    def atualizar(self, deteccoes: list[Deteccao]) -> list[Trilha]:
        """Associa as detecções do quadro atual às trilhas existentes.

        Ao final:
          * trilhas associadas: centroide/bbox atualizados, idade += 1,
            frames_perdido = 0, centroide acrescentado ao histórico e um voto
            para a classe da detecção (trilha.votos_classe[det.classe] += 1);
          * trilhas não associadas: frames_perdido += 1, e são removidas
            quando passarem de self.p.max_frames_perdido;
          * detecções não associadas: viram trilhas novas.
        Retorna a lista de trilhas ainda ativas.
        """
        ids = list(self.trilhas.keys())
        trilhas_usadas: set[int] = set()
        dets_usadas: set[int] = set()

        if ids and deteccoes:
            # distância até a última posição vista e até a posição prevista;
            # vale a menor. A previsão segura veículos rápidos (ou vídeos com
            # poucos FPS), e a última posição segura caixas que tremem (motos)
            cd = np.array([d.centroide for d in deteccoes], dtype=float)
            dist = None
            for pos in (lambda t: t.centroide, self._posicao_prevista):
                ct = np.array([pos(self.trilhas[i]) for i in ids], dtype=float)
                d = np.linalg.norm(ct[:, None, :] - cd[None, :, :], axis=2)
                dist = d if dist is None else np.minimum(dist, d)

            # pares em ordem crescente de distância (associação gulosa)
            for k in np.argsort(dist, axis=None):
                i, j = np.unravel_index(k, dist.shape)
                if dist[i, j] > self.p.distancia_maxima:
                    break
                if i in trilhas_usadas or j in dets_usadas:
                    continue
                trilhas_usadas.add(i)
                dets_usadas.add(j)

                t = self.trilhas[ids[i]]
                d = deteccoes[j]
                t.centroide = d.centroide
                t.bbox = d.bbox
                t.idade += 1
                t.frames_perdido = 0
                t.historico.append(d.centroide)
                t.votos_classe[d.classe] += 1

        for i, tid in enumerate(ids):
            if i in trilhas_usadas:
                continue
            t = self.trilhas[tid]
            t.frames_perdido += 1
            if t.frames_perdido > self.p.max_frames_perdido:
                del self.trilhas[tid]

        for j, d in enumerate(deteccoes):
            if j not in dets_usadas:
                self._nova_trilha(d)

        return list(self.trilhas.values())
