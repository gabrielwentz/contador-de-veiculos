# Etapa 5 — Contar

[← anterior](04-rastrear.md) · [índice](README.md) · [próxima: recortar →](06-recortar.md)

## Objetivo

Contar cada veículo **uma única vez**, no momento em que ele cruza a linha, e registrar o **sentido**.

## Conceito

Você já sabe o lado de um ponto (etapa 2) e tem um id estável por veículo (etapa 4). Um veículo
cruzou a linha quando o lado do seu centroide **troca** de um quadro para o outro: de −1 para +1 é o
sentido positivo, de +1 para −1 é o negativo.

Três cuidados transformam essa ideia numa contagem confiável:

1. **Segmento, não reta.** A troca de lado vale para a reta infinita que passa por A e B. Um veículo
   na outra pista, fora do trecho marcado, também trocaria de lado. Por isso exija também que o
   deslocamento do centroide (do ponto anterior ao atual) **intercepte o segmento** AB.
   Dois segmentos se cruzam quando os extremos de cada um ficam em lados opostos da reta do outro, o
   que dá para testar com a própria `lado_da_linha`.
2. **Uma vez por trilha.** Marque `trilha.contada = True` ao contar e nunca conte de novo.
3. **Centroide sobre a linha.** Se o centroide cair exatamente sobre a linha (lado 0) num quadro, a
   troca −1 → 0 → +1 não pode escapar. Guarde o último lado **não nulo** em `trilha.lado_anterior`, e
   o ponto em que ele foi medido em `trilha.ponto_anterior`.

Ignore também trilhas muito novas (`idade < idade_minima`): costumam ser ruído do detector.

## O que implementar — `contador/contagem.py`

1. **`segmentos_se_cruzam(p0, p1, a, b)`**: True se o segmento p0–p1 toca o segmento a–b, incluindo as
   pontas. Calcule os quatro lados (p0 e p1 em relação a a–b; a e b em relação a p0–p1). Se algum
   par estiver estritamente do mesmo lado, não cruzam. O caso dos quatro colineares é especial (veja
   o teste).
2. **`ContadorLinha.atualizar(trilhas, frame)`**: para cada trilha **visível**:
   - calcule o lado atual; se for 0, pule (não atualize nada);
   - conte se: não foi contada, `lado_anterior != 0`, o lado mudou, `idade >= idade_minima` e
     `segmentos_se_cruzam(ponto_anterior, centroide, a, b)`. O evento é
     `EventoContagem(frame, trilha.id, "positivo" ou "negativo", trilha.centroide)`;
   - atualize `lado_anterior` e `ponto_anterior`.

   O acúmulo em `self.total` e `self.por_sentido` já está pronto, depois do bloco TODO.

## Teste

```bash
uv run pytest -q tests/test_contagem.py
```

## Confira na tela

```bash
uv run python ferramentas/ver_etapa.py --etapa 5 --video videos/dev01.mp4 --config configs/dev01.json
```

O placar no canto mostra o total e cada sentido. A linha engrossa no quadro em que alguém é contado,
e o veículo contado fica verde. Ao fechar, o total é impresso no terminal.

## Confira contando você mesmo

O `dev01` é curto (13 s) e tem poucos veículos. Assista ao vídeo, anote quantos passam em cada sentido
e compare com o placar. Use espaço para avançar quadro a quadro no momento de cada contagem: o
veículo deve ficar verde **uma vez só**, quando o centro dele passa pela linha.
