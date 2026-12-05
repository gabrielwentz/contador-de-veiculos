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
    d1 = lado_da_linha(p0, a, b)
    d2 = lado_da_linha(p1, a, b)
    d3 = lado_da_linha(a, p0, p1)
    d4 = lado_da_linha(b, p0, p1)

    if d1 == d2 == d3 == d4 == 0:
        # tudo na mesma reta: cruzam se as projeções se sobrepõem
        return (min(p0[0], p1[0]) <= max(a[0], b[0]) and min(a[0], b[0]) <= max(p0[0], p1[0])
                and min(p0[1], p1[1]) <= max(a[1], b[1]) and min(a[1], b[1]) <= max(p0[1], p1[1]))

    if d1 * d2 > 0 or d3 * d4 > 0:
        return False
    return True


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
        for t in trilhas:
            if not t.visivel:
                continue
            lado = lado_da_linha(t.centroide, self.a, self.b)
            if lado == 0:
                continue

            if (not t.contada
                    and t.lado_anterior != 0
                    and lado != t.lado_anterior
                    and t.idade >= self.p.idade_minima
                    and t.ponto_anterior is not None
                    and segmentos_se_cruzam(t.ponto_anterior, t.centroide, self.a, self.b)):
                sentido = "positivo" if lado > 0 else "negativo"
                ev = EventoContagem(frame, t.id, sentido, t.centroide)
                if not self._repetido(ev, novos):
                    novos.append(ev)
                t.contada = True

            t.lado_anterior = lado
            t.ponto_anterior = t.centroide
        for ev in novos:
            self.total += 1
            self.por_sentido[ev.sentido] += 1
        self.eventos.extend(novos)
        return novos

    def _repetido(self, ev: EventoContagem, novos: list[EventoContagem]) -> bool:
        """True se outra trilha acabou de contar no mesmo ponto e no mesmo sentido.

        Acontece quando o detector dá duas caixas para o mesmo veículo e o
        rastreador cria duas trilhas para ele: as duas cruzam a linha juntas.
        """
        raio = self.p.distancia_maxima / 2
        for outro in self.eventos[-10:] + novos:
            if (outro.sentido == ev.sentido
                    and ev.frame - outro.frame <= 3
                    and abs(ev.ponto[0] - outro.ponto[0]) < raio
                    and abs(ev.ponto[1] - outro.ponto[1]) < raio):
                return True
        return False
