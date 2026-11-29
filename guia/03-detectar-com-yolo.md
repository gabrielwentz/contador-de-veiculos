# Etapa 3 — Detectar veículos com YOLO

[← anterior](02-linha-de-contagem.md) · [índice](README.md) · [próxima: rastrear →](04-rastrear.md)

## Objetivo

Em cada quadro, encontrar os veículos: uma **caixa** em volta de cada um e o **tipo** (carro, moto,
ônibus ou caminhão).

## Conceito

O YOLO (*You Only Look Once*) é uma rede neural que recebe a imagem inteira e devolve, de uma vez,
caixas, classes e confianças. Usamos um modelo já treinado no conjunto COCO, que tem 80 classes; quatro
delas são veículos:

| classe COCO | id | nosso tipo |
|---|---|---|
| car | 2 | `carro` |
| motorcycle | 3 | `moto` |
| bus | 5 | `onibus` |
| truck | 7 | `caminhao` |

Esse mapeamento já está em `CLASSES_VEICULO`. O modelo `yolo11n.pt` (a versão "nano", a menor) é
baixado para `modelos/` na primeira execução.

Com o pacote `ultralytics`, a chamada e a leitura do resultado ficam assim:

```python
r = self.modelo(quadro, conf=..., imgsz=..., classes=[2, 3, 5, 7], verbose=False)[0]
r.boxes.xyxy   # caixas como (x1, y1, x2, y2): cantos superior esquerdo e inferior direito
r.boxes.cls    # id da classe de cada caixa
r.boxes.conf   # confiança de cada caixa (0 a 1)
```

São tensores do PyTorch: converta com `.cpu().numpy()`.

O restante do pipeline usa outro formato de caixa, `(x, y, largura, altura)`, e o **centroide**
(centro da caixa). É o centroide que vai cruzar a linha.

Leitura: Szeliski, Seção 6.3 (detecção de objetos; detectores de um estágio como o YOLO).

## O que implementar — `DetectorYOLO.detectar` em `contador/deteccao.py`

1. Rode `self.modelo` no quadro com `conf=self.p.confianca_minima`, `imgsz=self.p.tamanho_yolo`,
   `verbose=False`, pedindo só as classes de `CLASSES_VEICULO`.
2. Para cada caixa:
   - converta para `(x, y, w, h)` inteiros e descarte caixas com `w * h < self.p.area_minima`
     (veículos muito pequenos, ao longe);
   - calcule o centroide `((x1 + x2) / 2, (y1 + y2) / 2)` como `float`;
   - crie `Deteccao(bbox=..., centroide=..., classe=CLASSES_VEICULO[id])`.
3. Devolva a lista de detecções.

## Teste

```bash
uv run pytest -q tests/test_deteccao.py
```

O teste usa uma foto de exemplo do próprio ultralytics, com um ônibus e pessoas: ele exige que o
ônibus seja detectado como `onibus` e que as pessoas sejam ignoradas.

## Confira na tela

```bash
uv run python ferramentas/ver_etapa.py --etapa 3 --video videos/dev01.mp4 --config configs/dev01.json
```

Cada veículo deve ter uma caixa com o tipo escrito em cima. Observe:

- **Veículos ao longe** (no alto da imagem) aparecem e somem: são pequenos demais para a rede. Não
  tem problema, a contagem acontece perto da linha.
- **O tipo às vezes troca** de um quadro para outro (carro ↔ caminhão numa van, por exemplo). A
  etapa 4 resolve isso.
- **Parâmetros:** `confianca_minima` mais baixa encontra mais veículos, mas também mais caixas falsas;
  `tamanho_yolo` maior (ex.: 960) acha veículos menores, mas fica mais lento.
