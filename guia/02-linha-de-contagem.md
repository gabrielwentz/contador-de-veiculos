# Etapa 2 — Linha de contagem

[← anterior](01-abrir-video.md) · [índice](README.md) · [próxima: detectar com YOLO →](03-detectar-com-yolo.md)

## Objetivo

Saber, para qualquer ponto da imagem, de que lado da linha de contagem ele está. É isso que vai dizer
depois **se** um veículo cruzou a linha e **em que sentido**.

## Conceito

A linha de contagem de cada vídeo está em `configs/<video>.json`:

```json
{
  "linha": [[100, 700], [1820, 700]],
  "sentidos": {"positivo": "descendo", "negativo": "subindo"}
}
```

Ela é um segmento **orientado**, do ponto A para o ponto B. Para saber de que lado um ponto P está,
use o **produto vetorial 2D** entre o vetor da linha (B − A) e o vetor até o ponto (P − A):

```
s(P) = (Bx − Ax)·(Py − Ay) − (By − Ay)·(Px − Ax)
```

- `s > 0`: P está do lado **positivo**;
- `s < 0`: P está do lado **negativo**;
- `s = 0`: P está exatamente sobre a reta.

Na imagem, o eixo y cresce **para baixo**. Com A à esquerda e B à direita, o lado positivo é o de
baixo. Por isso, no config acima, quem vai do lado negativo para o positivo está **descendo** na
imagem. Inverter A e B troca o sinal de todos os pontos.

Quando um veículo passa de um lado para o outro, o sinal de `s` no centro dele muda. O sentido da
troca (− → + ou + → −) é o sentido do veículo. Você vai usar isso na etapa 5.

Leitura: Szeliski, Seção 2.1.1 (primitivas geométricas 2D: retas em coordenadas homogêneas; o produto
vetorial também aparece ali).

## O que implementar — `lado_da_linha` em `contador/contagem.py`

Só a primeira função do arquivo. As outras ficam para a etapa 5.

- Calcule `s(P)` com a fórmula acima.
- Devolva `1` se `s > eps`, `-1` se `s < -eps` e `0` caso contrário. O `eps` evita que erros de
  arredondamento decidam o lado de um ponto que está praticamente sobre a linha.

## Teste

```bash
uv run pytest -q tests/test_contagem.py -k lado
```

## Confira na tela

```bash
uv run python ferramentas/ver_etapa.py --etapa 2 --video videos/dev01.mp4 --config configs/dev01.json
```

A imagem fica coberta por pontos: **verdes** do lado positivo e **vermelhos** do lado negativo. A seta
amarela, desenhada pelo código pronto, deve apontar para o lado verde. Se as cores estiverem
invertidas em relação à seta, o sinal da sua fórmula está trocado.

## Para um vídeo seu

Os vídeos do professor já vêm com config. Para criar a de um vídeo seu:

```bash
uv run python ferramentas/marcar_linha.py --video videos/meu.mp4 --positivo descendo --negativo subindo
```

Clique nos dois pontos da linha. A seta indica o lado positivo; a tecla `i` inverte. Marque a linha
numa altura em que os veículos já aparecem inteiros e atravessando só as faixas que devem ser
contadas.
