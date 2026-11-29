# Etapa 1 — Abrir o vídeo

[← anterior](00-ambiente.md) · [índice](README.md) · [próxima: linha de contagem →](02-linha-de-contagem.md)

## Objetivo

Ler o vídeo quadro a quadro, saber o tamanho e a taxa de quadros dele, e reduzir cada quadro para
processar mais rápido.

## Conceito

Para o OpenCV, um vídeo é uma sequência de imagens. Cada quadro é um array NumPy de forma
`(altura, largura, 3)`, com as cores na ordem **BGR** (não RGB). O `cv2.VideoCapture` abre o arquivo e
entrega um quadro por vez:

```python
cap = cv2.VideoCapture("videos/dev01.mp4")
ok, quadro = cap.read()          # ok = False quando o vídeo acaba
fps = cap.get(cv2.CAP_PROP_FPS)  # outros: CAP_PROP_FRAME_WIDTH, _HEIGHT, _COUNT
```

Os vídeos são Full HD (1920×1080). Processar todos esses pixels é lento e desnecessário: reduzimos
cada quadro para 960 px de largura (`largura_processamento` em `parametros.py`). Para reduzir sem
distorcer, a altura cai na mesma proporção, o **fator de escala** `fator = 960 / 1920 = 0,5`. Guarde
esse fator: tudo o que for medido na imagem pequena (caixas, pontos) precisa ser dividido por ele para
voltar às coordenadas do vídeo original.

Leitura: Szeliski, Seção 3.5 (interpolação e decimação: ampliar e reduzir imagens).

## O que implementar — `contador/video.py`

1. **`abrir_video(caminho)`**
   - abra com `cv2.VideoCapture`; se `cap.isOpened()` for falso, levante `RuntimeError`;
   - leia FPS, largura, altura e número de quadros com `cap.get(...)`;
   - alguns arquivos informam FPS 0 ou absurdo: nesse caso use 30;
   - devolva `cap` e um `InfoVideo` preenchido (largura, altura e total como `int`, fps como `float`).

2. **`redimensionar(quadro, largura)`**
   - se `largura <= 0` ou já for a largura do quadro, devolva o próprio quadro e `1.0`;
   - senão calcule o fator e a nova altura (arredondada) e use `cv2.resize`. Passe
     `interpolation=cv2.INTER_AREA` ao reduzir (evita serrilhado) e `cv2.INTER_LINEAR` ao ampliar;
   - devolva `(quadro_novo, fator)`. Atenção: `cv2.resize` recebe o tamanho como `(largura, altura)`,
     ao contrário de `shape`, que é `(altura, largura, canais)`.

## Teste

```bash
uv run pytest -q tests/test_video.py
```

## Confira na tela

```bash
uv run python ferramentas/ver_etapa.py --etapa 1 --video videos/dev01.mp4
```

Deve aparecer o vídeo com o número do quadro, o FPS e `1920x1080 -> 960x540 (fator 0.500)`.

**O vídeo aparece todo preto?** Vídeos gravados em HDR (padrão em iPhones recentes) usam um espaço de
cor que o OpenCV não converte. Converta uma vez com o ffmpeg:

```bash
ffmpeg -i original.mp4 -vf "colorspace=all=bt709:iall=bt2020:fast=1,format=yuv420p" -c:v libx264 -crf 20 -an videos/meu.mp4
```
