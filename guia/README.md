# Guia do trabalho final — contador de veículos

Ao final deste guia você terá um programa que **abre um vídeo de uma via, marca cada veículo, descobre
o tipo dele e o sentido em que ele passou**, e entrega:

- `veiculos.txt`, com uma linha por veículo:

  ```
  id;tipo;sentido
  3;carro;descendo
  7;moto;subindo
  ```

- `recortes/<id>.jpg`, a imagem de cada veículo listado.

Você não começa do zero: o repositório já tem a estrutura pronta (leitura de configuração, desenho na
tela, gravação das saídas). Em cada etapa você implementa **uma parte**, marcada no código com
`# >>> TODO` … `# <<< TODO`, e confere se ela funciona antes de seguir.

## As etapas

| etapa | você implementa | e passa a ver |
|---|---|---|
| [0. Ambiente](00-ambiente.md) | nada; só instala e roda os testes | os testes falhando (é o esperado) |
| [1. Abrir o vídeo](01-abrir-video.md) | `contador/video.py` | o vídeo na tela, com nº do quadro |
| [2. Linha de contagem](02-linha-de-contagem.md) | `lado_da_linha` em `contador/contagem.py` | os dois lados da linha pintados |
| [3. Detectar com YOLO](03-detectar-com-yolo.md) | `contador/deteccao.py` | uma caixa com o tipo em cada veículo |
| [4. Rastrear](04-rastrear.md) | `contador/rastreamento.py` | um id fixo e a trajetória de cada veículo |
| [5. Contar](05-contar.md) | o restante de `contador/contagem.py` | o placar subindo/descendo |
| [6. Recortar](06-recortar.md) | `contador/recorte.py` | a imagem de cada veículo contado |
| [7. Resultado final](07-resultado-final.md) | nada novo; junta tudo | `veiculos.txt` e `recortes/` |

## Como cada etapa funciona

Toda etapa tem as mesmas partes:

1. **Objetivo:** o que vai funcionar no fim.
2. **Conceito:** a ideia por trás, em poucas linhas, com indicação de leitura (Szeliski, *Computer
   Vision: Algorithms and Applications*, 2ª ed.).
3. **O que implementar:** arquivo, função e regras. A instrução também está no comentário `TODO`.
4. **Teste:** um comando `pytest` que tem que passar.
5. **Confira na tela:** um comando que mostra o resultado no vídeo:

   ```bash
   uv run python ferramentas/ver_etapa.py --etapa N --video videos/dev01.mp4 --config configs/dev01.json
   ```

   Teclas: **espaço** pausa e avança um quadro por vez; **q** sai. Sem janela (WSL, servidor),
   acrescente `--salvar etapaN.mp4` e abra o arquivo depois.

Faça as etapas **na ordem**: cada uma usa as anteriores. Se o teste não passa, não avance; o erro só
fica mais difícil de achar depois.

## Regras

- Não altere `contador/pipeline.py` nem os argumentos de `contador.py`: é com eles que o professor
  roda o seu trabalho.
- Mantenha os nomes e assinaturas das funções e classes descritos no topo de cada módulo. Por dentro,
  você pode fazer diferente do sugerido (outro rastreador, outro critério), desde que os testes
  continuem passando.
- Faça commits ao longo do caminho (um por etapa é um bom ritmo).

## Entrega

O repositório com o código. O professor vai rodar, para cada vídeo de teste:

```bash
uv run python contador.py --video <video> --config <config> --saida <pasta> --sem-janela
```

e conferir `veiculos.txt` e `recortes/` na pasta de saída. A lista do que conferir antes de entregar
está na [etapa 7](07-resultado-final.md#checklist-de-entrega).
