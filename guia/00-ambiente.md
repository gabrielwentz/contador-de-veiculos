# Etapa 0 — Ambiente

[← índice](README.md) · [próxima: abrir o vídeo →](01-abrir-video.md)

## Objetivo

Ter o projeto instalado e os testes rodando.

## Passos

1. Instale o [uv](https://docs.astral.sh/uv/getting-started/installation/). Ele baixa o Python certo e
   cria o ambiente do projeto sozinho.
2. Clone o seu repositório e instale as dependências:

   ```bash
   git clone <url-do-seu-repositorio> contador-veiculos
   cd contador-veiculos
   uv sync
   ```

   O `uv sync` instala OpenCV, NumPy, o YOLO (`ultralytics`) e o PyTorch para CPU (~1 GB, demora um
   pouco na primeira vez).

3. Coloque os vídeos de desenvolvimento distribuídos pelo professor em `videos/`
   (`videos/dev01.mp4`, `videos/dev02.mp4`). As configurações deles já estão em `configs/`.

4. Rode os testes:

   ```bash
   uv run pytest -q
   ```

   **Quase todos falham com `NotImplementedError`, e é isso mesmo:** são as partes que você vai
   implementar. Se aparecer outro erro (por exemplo `ModuleNotFoundError`), o ambiente não foi
   instalado direito: rode `uv sync` de novo.

## Como rodar os comandos

Todo comando Python do guia começa com `uv run`, que usa o ambiente do projeto sem você precisar
ativá-lo. Se preferir ativar uma vez (`source .venv/bin/activate`; no Windows
`.venv\Scripts\activate`), pode omitir o `uv run`.

## O mapa do código

```
contador.py               ponto de entrada: python contador.py --video ... --config ... --saida ...
contador/
  video.py                ler o vídeo                              ← etapa 1
  contagem.py             lado da linha (etapa 2) e contagem       ← etapas 2 e 5
  deteccao.py             detectar veículos e o tipo (YOLO)        ← etapa 3
  rastreamento.py         id estável para cada veículo             ← etapa 4
  recorte.py              imagem de cada veículo                   ← etapa 6
  parametros.py           todos os parâmetros ajustáveis
  config.py               lê configs/<video>.json (linha de contagem)
  visualizacao.py         desenhos na tela (pronto)
  pipeline.py             junta tudo e grava as saídas (não altere)
ferramentas/
  ver_etapa.py            mostra o resultado de cada etapa
  marcar_linha.py         cria a configuração de um vídeo novo
tests/                    um arquivo de teste por módulo
```

Abra cada arquivo quando chegar a etapa dele. O comentário no topo explica a interface, e o `TODO`
diz o que falta.
