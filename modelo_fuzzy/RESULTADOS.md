# Resultados do modelo fuzzy

Gerado por `python experimentos.py` em 2026-11-28. Banco usado: **banco vivo (banco_vivo/destinos/)**, com **422 destinos** nos rankings (18 incompletos, com algum dado imputado) e 12 excluídos (lista em `resultados/excluidos.csv`).

As 8 personas de teste são **fictícias** (`dados/perfis_teste.json`), e os 100 perfis sorteados são sintéticos. Os valores do banco vivo são em parte **estimativas** (ver `metodo` e `confianca` em cada atributo). Nada aqui é uma verdade sobre os destinos: é o comportamento do modelo com esses dados.

## O que vale para o artigo

- **E1 (replicação):** com as mesmas entradas publicadas, nossa variante "artigo" reproduz o modelo M1 da versão anterior em **8 de 8 casos** (±0,05). Isso testa o nosso código, não o artigo: as 1215 regras **não são publicadas**, e as nossas são **inferidas** (soma dos pesos em 5 faixas).
- Contra os scores **publicados**: RMSE = 2,15 ponto, cerca de 11% da escala (escala de 0 a 20). Concordância da ordem com a do artigo (τ-b de Kendall, que trata empates): experimento 1 = 0,91, com 1 par(es) empatado(s) no nosso modelo; experimento 2 = 0,71, com 3 par(es) empatado(s). Nosso modelo dá muitos valores redondos (12, 14, 16): com essas entradas inteiras, as regras mais fortes disparam com força 1, e o centróide cai sempre nos mesmos pontos.
- **Contradição do artigo:** Bandarban tem a mesma entrada nos dois experimentos e recebeu 11,54 e 9,47. Nenhum sistema determinístico produz os dois números; nós damos 14,00 nos dois. Não tentamos corrigir.

| Caso | Artigo | Nosso |
|---|---|---|
| E1 Cox's Bazar | 15,06 | 15,87 |
| E1 Goa | 14,38 | 14,00 |
| E1 Bandarban | 11,54 | 14,00 |
| E1 Kuakata | 11,10 | 12,00 |
| E2 Cox's Bazar | 17,60 | 16,00 |
| E2 Goa | 16,08 | 16,00 |
| E2 Kuakata | 13,53 | 16,00 |
| E2 Bandarban | 9,47 | 14,00 |

## O que vale para nossa leitura dele

**E3:** cada alteração do grupo ligada sozinha, comparada com a variante "artigo" (108 perfis: 8 personas + 100 sorteados; 422 destinos). Mede **quanto** cada chave muda o ranking, não se ela o melhora: não há gabarito (quem responde isso é a avaliação cega do E6, logo abaixo).

| Variante | Regras | Mesmo 1º lugar | Top-3 em comum | τ médio | Empates |
|---|---|---|---|---|---|
| artigo | 1215 | 100% | 100% | 1,00 | 21588 |
| artigo + pelo_menos | 1215 | 37% | 43% | 0,67 | 31001 |
| artigo + orcamento_pct | 1215 | 83% | 90% | 0,94 | 21808 |
| artigo + tipo_min | 1215 | 78% | 83% | 0,93 | 22019 |
| artigo + tipo_veto | 1216 | 89% | 84% | 0,51 | 37650 |
| artigo + luxo_veto | 1216 | 74% | 73% | 0,71 | 27560 |
| artigo + clima | 3645 | 39% | 44% | 0,70 | 24671 |
| artigo + incerteza | 1215 | 28% | 35% | 0,65 | 5094 |
| artigo + hierarquia | 60 | 27% | 34% | 0,68 | 22887 |
| ajustado (8 chaves) | 80 | 19% | 21% | 0,34 | 33486 |

"Empates" = pares vizinhos no ranking com o mesmo score (até a 3ª casa), somados em todos os perfis; foram resolvidos pela maior confiança média e, depois, pela ordem alfabética.
Com os vetos (`tipo_veto` e `luxo_veto`), os destinos vetados caem todos no score 4 e empatam: por isso os empates sobem, e o τ passa a comparar também a ordem desse bloco, que só o desempate define. O 1º lugar e o top-3 são as medidas mais limpas.

**E6 (avaliação cega por LLM):** para cada uma das 8 personas, uma lista embaralhada com o top-5 do ajustado, o top-5 do artigo e 5 destinos sorteados (104 itens; um destino nos dois tops aparece uma vez). O avaliador vê só a persona, o nome e a UF, e dá uma nota de 1 a 5. **Personas de ajuste** (`dados/perfis_teste.json`): as correções #80, #81, #84, #86 e #88 foram motivadas por erros vistos nelas, então o ganho do ajustado aqui está **inflado**. O número sem esse viés é o do E6-V, logo abaixo.

| Avaliador | Top-5 ajustado | Top-5 artigo | Sorteados | ajustado − sorteado | artigo − sorteado | ajustado − artigo |
|---|---|---|---|---|---|---|
| haiku | 4,08 | 3,67 | 1,55 | +2,52 (8/8; p = 0,008) | +2,12 (8/8; p = 0,008) | +0,40 (7/8; p = 0,039) |
| sonnet | 3,52 | 3,02 | 1,32 | +2,20 (8/8; p = 0,008) | +1,70 (8/8; p = 0,008) | +0,50 (7/8; p = 0,016) |
| média dos avaliadores | 3,80 | 3,35 | 1,44 | +2,36 (8/8; p = 0,008) | +1,91 (8/8; p = 0,008) | +0,45 (7/8; p = 0,016) |

Nas diferenças: média por persona, quantas personas a favor e o p de um teste de permutação exato (troca de sinal entre as personas). Com 8 personas, o menor p possível é 0,008.
- **A ordem do modelo acompanha a nota?** τ-b de Kendall médio, dentro de cada persona, entre a posição no ranking e a nota: haiku: ajustado 0,67, artigo 0,49; sonnet: ajustado 0,66, artigo 0,45; média dos avaliadores: ajustado 0,67, artigo 0,48.
- **Concordância entre avaliadores** (haiku × sonnet, 104 itens): κ quadrático 0,85; nota igual em 48% e diferença de até 1 ponto em 96%.
- **Quanto o avaliador conhece os destinos** (bem / pouco / não): haiku: 57 / 47 / 0; sonnet: 77 / 27 / 0.
- **Cuidado:** o avaliador é um LLM, não uma pessoa. Parte das notas do banco também foi estimada por LLM, então a concordância pode sair inflada (o juiz e o banco podem compartilhar o mesmo viés). O juiz não vê os dados do banco nem os scores.

**E6-V (avaliação cega por LLM):** para cada uma das 8 personas, uma lista embaralhada com o top-5 do ajustado, o top-5 do artigo e 5 destinos sorteados (113 itens; um destino nos dois tops aparece uma vez). O avaliador vê só a persona, o nome e a UF, e dá uma nota de 1 a 5. **Personas de validação** (`dados/personas_validacao.json`, gravadas no commit 2f5f33b antes de o modelo rodar com elas; nada do modelo ou do banco foi ajustado com base nelas). **É o número para apresentar.**

| Avaliador | Top-5 ajustado | Top-5 artigo | Sorteados | ajustado − sorteado | artigo − sorteado | ajustado − artigo |
|---|---|---|---|---|---|---|
| haiku | 3,35 | 3,52 | 1,60 | +1,75 (8/8; p = 0,008) | +1,92 (8/8; p = 0,008) | -0,17 (4/8; p = 0,617) |
| sonnet | 3,23 | 3,12 | 1,38 | +1,85 (8/8; p = 0,008) | +1,75 (8/8; p = 0,008) | +0,10 (4/8; p = 0,812) |
| média dos avaliadores | 3,29 | 3,33 | 1,49 | +1,80 (8/8; p = 0,008) | +1,84 (8/8; p = 0,008) | -0,04 (4/8; p = 0,930) |

Nas diferenças: média por persona, quantas personas a favor e o p de um teste de permutação exato (troca de sinal entre as personas). Com 8 personas, o menor p possível é 0,008.
- **A ordem do modelo acompanha a nota?** τ-b de Kendall médio, dentro de cada persona, entre a posição no ranking e a nota: haiku: ajustado 0,45, artigo 0,46; sonnet: ajustado 0,49, artigo 0,47; média dos avaliadores: ajustado 0,47, artigo 0,46.
- **Concordância entre avaliadores** (haiku × sonnet, 113 itens): κ quadrático 0,84; nota igual em 61% e diferença de até 1 ponto em 96%.
- **Quanto o avaliador conhece os destinos** (bem / pouco / não): haiku: 50 / 63 / 0; sonnet: 58 / 55 / 0.
- **Cuidado:** o avaliador é um LLM, não uma pessoa. Parte das notas do banco também foi estimada por LLM, então a concordância pode sair inflada (o juiz e o banco podem compartilhar o mesmo viés). O juiz não vê os dados do banco nem os scores.

## O que depende do banco

- **E2 (banco manual × banco vivo):** mesmo modelo (ajustado, sem clima), mesmos 20 destinos e as 8 personas. Mesmo 1º lugar em **2 de 8** perfis; top-3 em comum 29%; τ médio 0,32.
  Atributos com maior diferença média (|vivo − inventado|, pontos de 0 a 10): transporte 2,2; seguranca 1,2; tipo.cidade 1,1; atividade.radical 0,9; acomodacao 0,9.
  Custos (diferença média em %): custo.economico.baixa 92%; custo.economico.alta 58%; custo.moderado.baixa 52%.
  Maiores diferenças individuais: Jericoacoara / seguranca: 8,0 → 4,0; Chapada Diamantina / tipo.serra: 8,0 → 4,0; Chapada Diamantina / transporte: 4,0 → 7,7; Arraial do Cabo / transporte: 5,0 → 8,7; Bonito / transporte: 5,0 → 8,3.
  Lista completa em `resultados/e2_diferencas_atributos.csv`.
- **E4 (incerteza):** ligar a chave `incerteza` (com as outras 7 ligadas) mantém o mesmo 1º lugar em 40% dos perfis (τ médio 0,90); o score muda em média 1,04 ponto. Correlação entre a confiança média do destino e a variação do score: -0,21.
  Mais sobe: Jundiaí (34,19 posição em média, confiança 0,49). Mais desce: Sabará (-40,93, confiança 0,56).
  Variação média do score (com − sem): -0,99. Mecanismo esperado: um dado incerto vira um número fuzzy largo, que "encosta" em termos vizinhos; mais regras disparam e o centróide vai para o meio da escala (10). Sem a incerteza, 32% dos scores ficam acima de 10; para esses, o esperado é que a incerteza baixe mais o score dos destinos de menor confiança (aqui isso NÃO aparece: a correlação não é positiva).
- **E5 (banco ao longo do tempo):** 2026-11-28 → 2026-11-28b: 0 destinos novos, 0 removidos, 49 valores alterados nos 422 comuns. Mesmo 1º lugar em 94% dos perfis.

## O custo da hierarquia

**E7:** modelo ajustado com as outras 5 chaves iguais; 108 perfis × 422 destinos.

| Sistema | Regras | ms/destino (enumerando as regras) | ms/destino (convolução max-min) |
|---|---|---|---|
| único (hierarquia desligada) | 3647 | 10,61 | 1,07 |
| hierárquico (ligada) | 80 | 1,25 | 1,24 |

- Mesmo 1º lugar: **53%** dos perfis; top-3 em comum: **65%**; τ de Kendall médio: **0,97**.
- Os scores não são iguais: diferença média de 0,13 ponto (média 6,81 no único × 6,77 no hierárquico; correlação 1,00). Por isso o que se compara é a **ordem**.
- **Cuidado com o τ e a correlação:** 65% dos pares destino-perfil caem no veto (score 4 nos dois sistemas). Eles empatam e ficam na mesma ordem no fim dos dois rankings, o que infla o τ e a correlação; sem esses pares, a correlação é 0,98. Compare pelo 1º lugar e pelo top-3.
- O tempo "enumerando" é o de um motor Mamdani comum, que percorre todas as regras (amostra de 160 pares). Com a convolução max-min, o sistema único também fica rápido: o ganho da hierarquia é **legibilidade** (80 regras que dá para ler e explicar), não velocidade.
- **O que se perde:** só há interação entre variáveis do mesmo grupo (não dá para escrever "segurança baixa E orçamento folgado…"); o agrupamento foi escolha do grupo; e cada etapa intermediária resume a informação em 3 níveis, além de o centróide nunca chegar às pontas da escala.

## Limitações

- As regras do artigo são **inferidas**; a replicação mostra que reproduzimos o nosso modelo anterior, não os números publicados.
- Personas **fictícias** (8 de ajuste e 8 de validação) e perfis **sintéticos** (100). A avaliação do E6 e do E6-V é feita por **LLM**, não por pessoas; ainda não há avaliação humana.
- Parte dos valores do banco vivo é **estimada** por LLM, seguindo rubricas; as conversões (log das hospedagens, 300 km do aeroporto, homicídios/10) são escolhas nossas, documentadas no README.
- Dado ausente vira a mediana do banco, com confiança 0; destinos com mais de 2 atributos imputados saem dos rankings.
- Custo em dólar com câmbio fixo (R$ 5,50) na variante artigo; temporada sim/não.
- O E3 mede quanto as alterações mudam o ranking; se elas o melhoram, só o E6-V responde sem o viés do ajuste, e com um juiz LLM.
