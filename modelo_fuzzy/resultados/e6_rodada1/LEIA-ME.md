# E6, rodada 1 (arquivo histórico)

Primeira avaliação cega do E6, em 2026-11-28 (issue #77). Ela rodou **antes** de cinco correções:

- **#80:** praia fluvial com teto 4 em `tipo.praia`;
- **#81:** tipo composto pelo mínimo (`tipo_min`), no lugar da média;
- **#84:** veto fuzzy do tipo (`tipo_veto`);
- **#86:** serra pede clima de montanha (teto 4 em `tipo.serra` quando o mês mais frio tem 20 °C ou mais);
- **#88:** veto de luxo (`luxo_veto`): quem pede luxo não recebe destino sem oferta de luxo.

As rodadas intermediárias (sem #86, e depois sem #88) ficaram só no histórico do git (PR #79).

Esses arquivos não são lidos pelo código. A rodada atual fica em `resultados/e6/`.

| Avaliador | Top-5 ajustado | Top-5 artigo | Sorteados | ajustado − artigo |
|---|---|---|---|---|
| Haiku | 3,70 | 3,52 | 1,77 | +0,17 (4/8 personas; p = 0,44) |
| Sonnet | 3,25 | 3,08 | 1,45 | +0,18 (3/8 personas; p = 0,44) |

Os erros que levaram às correções:

- **Barra do Garças (MT):** ficou no top-5 de praia da Juliana, por causa das praias do Araguaia, que tinham nota 7.
- **Chapada dos Guimarães:** ficou no top-5 da Helena, que pediu praia e natureza. Com a média, praia 0 e natureza 10 davam déficit 5.
- **Barra do Garças, de novo:** ficou em 1º lugar no top-5 de serra do Rafael, pela Serra Azul (`tipo.serra` = 9), com o mês mais frio a 24,3 °C.
- **Paulo (serra de luxo):** ficou com Santa Bárbara (MG) no top-5. Lá não há luxo distinto do moderado, e o "luxo barato" deixava sobrar orçamento.
- **Ouro Preto:** depois do `tipo_min`, entrou no top-5 da Helena com praia 0, porque a soma dos pesos compensava o tipo errado.
