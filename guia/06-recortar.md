# Etapa 6 — Recortar

[← anterior](05-contar.md) · [índice](README.md) · [próxima: resultado final →](07-resultado-final.md)

## Objetivo

Guardar uma imagem de cada veículo contado.

## Conceito

Recortar uma imagem é **fatiar o array**: `quadro[y1:y2, x1:x2]` (linhas primeiro, depois colunas).
O pipeline chama a sua função no instante em que o veículo cruza a linha, quando ele está inteiro e
perto da câmera. Ele passa:

- o quadro **original** (1920×1080), não o reduzido, para o recorte ter boa resolução;
- a caixa do veículo já convertida para essas coordenadas (dividida pelo fator da etapa 1).

Três detalhes:

1. **Margem:** a caixa do YOLO costuma ficar justa e cortar retrovisores e para-choques. Amplie
   `margem × largura` para cada lado na horizontal e `margem × altura` na vertical
   (`margem_recorte = 0.1` em `parametros.py`).
2. **Bordas:** perto da borda, a caixa ampliada sai da imagem. Índices negativos em NumPy contam
   do fim do array, e o recorte sairia errado ou vazio. Limite `x` a `[0, largura]` e `y` a
   `[0, altura]`. Garanta pelo menos 1×1 pixel.
3. **Cópia:** a fatia é uma *visão* do quadro, que compartilha a mesma memória. Se o quadro for
   desenhado depois, o recorte muda junto. Devolva `.copy()`.

## O que implementar — `recortar(quadro, bbox, margem)` em `contador/recorte.py`

`bbox = (x, y, w, h)`, em `float`. Amplie pela margem, arredonde para fora (`floor` no início,
`ceil` no fim), limite às bordas e devolva a cópia do recorte.

## Teste

```bash
uv run pytest -q tests/test_recorte.py
```

## Confira na tela

```bash
uv run python ferramentas/ver_etapa.py --etapa 6 --video videos/dev01.mp4 --config configs/dev01.json
```

A cada veículo contado, abre-se uma janela `recorte` com a imagem dele, e o terminal mostra o id, o
tipo, o sentido e o tamanho do recorte. O veículo tem que aparecer inteiro e centralizado.
