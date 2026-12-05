"""Contagem: detecta quando uma trilha cruza o segmento de contagem.

Geometria (revisão de produto vetorial 2D):
    Para a linha orientada A -> B e um ponto P,
        s(P) = (Bx - Ax) * (Py - Ay) - (By - Ay) * (Px - Ax)
    s > 0 e s < 0 indicam lados opostos; s = 0 indica P sobre a reta.

Um veículo cruzou quando o seu centroide trocou de lado E o deslocamento
entre as duas posições intercepta o SEGMENTO AB (não a reta infinita —
senão carros na outra pista, fora do trecho marcado, também contariam).

Interface que o pipeline espera (não mude as assinaturas):

    cont = ContadorLinha(a, b, parametros)
    eventos = cont.atualizar(trilhas, indice_quadro)   # -> lista de EventoContagem
    cont.total, cont.por_sentido
"""

from __future__ import annotations

from dataclasses import dataclass

from .parametros import Parametros
from .rastreamento import Trilha

Ponto = tuple[float, float]


@dataclass
class EventoContagem:
    frame: int
    id_trilha: int
    sentido: str           # "positivo" ou "negativo"
    ponto: Ponto           # centroide no momento da contagem


def lado_da_linha(p: Ponto, a: Ponto, b: Ponto, eps: float = 1e-9) -> int:
    """+1, -1 ou 0 conforme o lado de `p` em relação à reta orientada a -> b."""
    s = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    if s > eps:
        return 1
    if s < -eps:
        return -1
    return 0


def segmentos_se_cruzam(p0: Ponto, p1: Ponto, a: Ponto, b: Ponto) -> bool:
    """True se o segmento p0-p1 intercepta o segmento a-b (extremidades inclusas)."""
    # >>> TODO: dois segmentos se cruzam se os extremos de cada um estão em lados opostos (ou sobre) da reta do outro
    raise NotImplementedError("TODO — veja a instrução acima e o guia")
    # <<< TODO


class ContadorLinha:
    def __init__(self, a: Ponto, b: Ponto, parametros: Parametros):
        self.a, self.b = a, b
        self.p = parametros
        self.total = 0
        self.por_sentido = {"positivo": 0, "negativo": 0}
        self.eventos: list[EventoContagem] = []

    def atualizar(self, trilhas: list[Trilha], frame: int) -> list[EventoContagem]:
        """Verifica cada trilha visível e registra os cruzamentos deste quadro.

        Regras:
          * só considere trilhas visíveis neste quadro (trilha.visivel);
          * cada trilha conta no máximo uma vez (trilha.contada);
          * ignore trilhas com idade < self.p.idade_minima (ruído);
          * use trilha.lado_anterior / trilha.ponto_anterior para lembrar o
            último lado NÃO NULO e onde ele foi medido — assim um centroide
            que cai exatamente sobre a linha não faz o cruzamento escapar.
        """
        novos: list[EventoContagem] = []
        # >>> TODO: para cada trilha, compare o lado atual com trilha.lado_anterior e registre o evento quando houver troca de lado cruzando o segmento
        raise NotImplementedError("TODO — veja a instrução acima e o guia")
        # <<< TODO
        for ev in novos:
            self.total += 1
            self.por_sentido[ev.sentido] += 1
        self.eventos.extend(novos)
        return novos
