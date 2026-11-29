# Contador de veículos — trabalho final de COAP230024

Trabalho final de **Aplicações em Computação Gráfica**. Você vai construir, etapa por etapa, um
programa que abre o vídeo de uma via, marca cada veículo, identifica o **tipo** e o **sentido** dele e
entrega:

- `veiculos.txt`, com uma linha `id;tipo;sentido` por veículo:

  ```
  id;tipo;sentido
  3;carro;descendo
  7;moto;subindo
  ```

- `recortes/<id>.jpg`, a imagem de cada veículo listado.

## Comece pelo guia

**[guia/README.md](guia/README.md)**: oito etapas curtas. Cada uma explica o conceito, diz o que
implementar, tem um teste e um comando para conferir o resultado na tela.

| etapa | assunto |
|---|---|
| [0](guia/00-ambiente.md) | ambiente (uv, testes) |
| [1](guia/01-abrir-video.md) | abrir o vídeo |
| [2](guia/02-linha-de-contagem.md) | linha de contagem (produto vetorial) |
| [3](guia/03-detectar-com-yolo.md) | detectar veículos e o tipo com YOLO |
| [4](guia/04-rastrear.md) | rastrear: um id por veículo |
| [5](guia/05-contar.md) | contar e definir o sentido |
| [6](guia/06-recortar.md) | recortar a imagem do veículo |
| [7](guia/07-resultado-final.md) | resultado final e checklist de entrega |

## Resumo dos comandos

```bash
uv sync                                    # instala tudo (Python, OpenCV, YOLO/PyTorch para CPU)
uv run pytest -q                           # testes
uv run python ferramentas/ver_etapa.py --etapa N --video videos/dev01.mp4 --config configs/dev01.json
uv run python contador.py --video videos/dev01.mp4 --config configs/dev01.json --saida saidas/dev01
```

O `contador.py` abre uma janela com o vídeo e as marcações enquanto processa (`q` encerra). Para rodar
sem janela (servidor, WSL), acrescente `--sem-janela`.

Sem o uv (Python 3.10 ou superior): `python -m venv .venv`, ative o ambiente
(`source .venv/bin/activate`; no Windows `.venv\Scripts\activate`), rode
`pip install -r requirements.txt` e use os mesmos comandos sem o `uv run`.

## Regras

- **Não altere** `contador/pipeline.py` nem os argumentos de `contador.py`. O professor roda
  exatamente:

  ```bash
  python contador.py --video <video> --config <config> --saida <pasta> --sem-janela
  ```

- Mantenha os nomes e assinaturas descritos no topo de cada módulo. Por dentro, implemente como
  quiser.
- Faça commit dos pesos do YOLO que usar (`modelos/yolo11n.pt`).

## Estrutura

```
contador.py               ponto de entrada (não altere a interface)
contador/
  video.py                ler o vídeo                              ← etapa 1
  contagem.py             lado da linha e contagem                 ← etapas 2 e 5
  deteccao.py             detectar veículos e o tipo (YOLO)        ← etapa 3
  rastreamento.py         id estável para cada veículo             ← etapa 4
  recorte.py              imagem de cada veículo                   ← etapa 6
  parametros.py           parâmetros ajustáveis
  config.py               leitura de configs/<video>.json
  visualizacao.py         desenhos na tela
  pipeline.py             junta tudo e grava as saídas (não altere)
guia/                     o passo a passo
ferramentas/
  ver_etapa.py            mostra na tela o resultado de cada etapa
  marcar_linha.py         cria configs/<video>.json para um vídeo seu
  rodar_lote.py           roda todos os vídeos de videos/
configs/                  linha de contagem de cada vídeo
tests/                    testes automáticos (pytest)
modelos/                  pesos do YOLO
videos/  saidas/          fora do git
```
