# Etapa 4 — Rastrear

[← anterior](03-detectar-com-yolo.md) · [índice](README.md) · [próxima: contar →](05-contar.md)

## Objetivo

Dar a cada veículo um **id que não muda** enquanto ele atravessa a cena, e decidir o **tipo** dele
juntando o que o detector disse em todos os quadros.

## Conceito

O detector trabalha quadro a quadro e não sabe que a caixa do quadro 101 é o mesmo carro da caixa do
quadro 100. Sem essa ligação, um carro visível por 60 quadros seria contado 60 vezes.

Cada veículo vira uma **trilha** (`Trilha`): um id, a posição atual e o histórico de posições. A
cada quadro, o rastreador **associa** as detecções novas às trilhas existentes. A ideia mais simples
funciona bem a 30 quadros/s, porque um veículo anda pouco entre dois quadros:

1. calcule a distância entre o centroide de cada trilha e o de cada detecção (uma matriz trilhas ×
   detecções);
2. percorra os pares **da menor para a maior distância**. Associe o par se nem a trilha nem a
   detecção já foram usadas e se a distância for no máximo `distancia_maxima`;
3. trilhas que ficaram sem detecção estão "perdidas" neste quadro (o detector pode falhar por um ou
   dois quadros). Depois de `max_frames_perdido` quadros seguidos sem detecção, remova a trilha;
4. detecções que sobraram são veículos novos: viram trilhas novas.

Esse método é a **associação gulosa por vizinho mais próximo**.

**Tipo por votação:** cada detecção associada a uma trilha dá um voto para a sua classe
(`trilha.votos_classe[d.classe] += 1`). O tipo da trilha (`trilha.classe`, já pronto) é a classe mais
votada. Um erro isolado do detector não muda o tipo do veículo.

Leitura: Szeliski, Seção 9.4.4 (*tracking by detection*). Melhorias possíveis: algoritmo húngaro
(`scipy.optimize.linear_sum_assignment`) para a associação ótima; filtro de Kalman para prever onde o
veículo estará (Seção 7.3).

## O que implementar — `RastreadorCentroides.atualizar` em `contador/rastreamento.py`

Para cada trilha associada a uma detecção:

- atualize `centroide` e `bbox` com os da detecção;
- `idade += 1` e `frames_perdido = 0`;
- acrescente o centroide em `historico`;
- registre o voto: `votos_classe[d.classe] += 1`.

Para as trilhas não associadas: `frames_perdido += 1` e remova-a de `self.trilhas` se passar de
`self.p.max_frames_perdido`. Para as detecções não associadas: `self._nova_trilha(d)` (já pronto).
Devolva `list(self.trilhas.values())`.

Dica: `np.linalg.norm(ct[:, None, :] - cd[None, :, :], axis=2)` calcula a matriz de distâncias de
uma vez, e `np.argsort(dist, axis=None)` ordena todos os pares.

## Teste

```bash
uv run pytest -q tests/test_rastreamento.py
```

## Confira na tela

```bash
uv run python ferramentas/ver_etapa.py --etapa 4 --video videos/dev01.mp4 --config configs/dev01.json
```

Cada veículo tem uma cor, um `#id` com o tipo e um rastro da trajetória. O id **não pode mudar**
enquanto o veículo atravessa a imagem. Use espaço para avançar quadro a quadro onde houver dúvida.

- **O id troca quando dois veículos passam perto:** `distancia_maxima` está grande demais.
- **O veículo ganha um id novo a cada poucos quadros:** `distancia_maxima` está pequena demais, ou o
  detector está falhando em quadros seguidos (aumente `max_frames_perdido`).
