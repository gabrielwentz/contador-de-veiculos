# Etapa 7 — Resultado final

[← anterior](06-recortar.md) · [índice](README.md)

## Objetivo

Rodar o programa completo, do jeito que o professor vai rodar, e conferir as saídas.

## Rodar

```bash
uv run python contador.py --video videos/dev01.mp4 --config configs/dev01.json --saida saidas/dev01
```

Abre uma janela com o vídeo e as marcações enquanto ele é processado (`q` encerra antes do fim;
`--sem-janela` roda sem mostrar). O `contador.py` usa as mesmas partes que você implementou. O `pipeline.py` (pronto) junta tudo e grava
em `saidas/dev01/`:

| arquivo | conteúdo |
|---|---|
| `veiculos.txt` | `id;tipo;sentido`, uma linha por veículo contado |
| `recortes/<id>.jpg` | a imagem de cada veículo de `veiculos.txt` |
| `anotado.mp4` | o vídeo com as marcações (só com `--salvar-video`) |

Para rodar todos os vídeos de `videos/` de uma vez:

```bash
uv run python ferramentas/rodar_lote.py
```

## Conferir

1. Abra `veiculos.txt` e a pasta `recortes/` lado a lado. Cada linha deve ter um recorte com o mesmo
   id, e o tipo e o sentido devem bater com a imagem.
2. Assista ao vídeo e conte você mesmo. Para rever as marcações com calma, gere o vídeo anotado:

   ```bash
   uv run python contador.py --video videos/dev01.mp4 --config configs/dev01.json --saida saidas/dev01 --salvar-video
   ```

3. Procure os erros típicos e ajuste `contador/parametros.py`:

| sintoma | causa provável | o que tentar |
|---|---|---|
| dois recortes do mesmo veículo | a trilha perdeu o id perto da linha e contou de novo | `max_frames_perdido` maior; `distancia_maxima` adequada à velocidade |
| veículo que passou e não foi contado | o detector falhou perto da linha, ou a trilha era nova demais | `confianca_minima` menor; `idade_minima` menor; linha onde o veículo aparece grande |
| tipo errado (van como caminhão, moto como carro) | limite do modelo COCO para vista de cima | `tamanho_yolo` maior; modelo maior (`yolo11s.pt`) |
| recorte cortando o veículo | caixa justa | `margem_recorte` maior |

Lembre que os vídeos de **teste** do professor são diferentes dos de desenvolvimento: prefira
parâmetros que funcionem bem nos dois vídeos `dev` em vez de valores ajustados para um só.

## Checklist de entrega

- [ ] `uv run pytest -q` passa sem falhas.
- [ ] `uv run python contador.py --video ... --config ... --saida ...` roda nos dois vídeos `dev` sem
      erro e gera `veiculos.txt` e `recortes/`.
- [ ] O `veiculos.txt` tem o cabeçalho `id;tipo;sentido` e o separador `;`.
- [ ] `contador/pipeline.py` e os argumentos de `contador.py` não foram alterados.
- [ ] O arquivo de pesos do YOLO (`modelos/yolo11n.pt`, ou o modelo que você usou) está no commit:
      a correção pode rodar sem internet.
- [ ] Tudo foi enviado (`git push`) até o prazo.
