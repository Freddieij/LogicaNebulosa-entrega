# Resultados do modelo fuzzy

Gerado por `python experimentos.py` em 2026-11-14. Banco usado: **banco vivo (banco_vivo/destinos/)**, com **88 destinos** nos rankings (9 incompletos, com algum dado imputado) e 3 excluídos (lista em `resultados/excluidos.csv`).

Os perfis de teste (4) são **inventados**, e os 100 perfis sorteados são sintéticos. Os valores do banco vivo são em parte **estimativas** (ver `metodo` e `confianca` em cada atributo). Nada aqui é uma verdade sobre os destinos: é o comportamento do modelo com esses dados.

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

**E3:** cada alteração do grupo ligada sozinha, comparada com a variante "artigo" (104 perfis: 4 de teste + 100 sorteados; 88 destinos). Mede **quanto** cada chave muda o ranking, não se ela o melhora: não há gabarito (a única checagem de qualidade é a avaliação humana do E6).

| Variante | Regras | Mesmo 1º lugar | Top-3 em comum | τ médio | Empates |
|---|---|---|---|---|---|
| artigo | 1215 | 100% | 100% | 1,00 | 3578 |
| artigo + pelo_menos | 1215 | 45% | 43% | 0,62 | 5345 |
| artigo + orcamento_pct | 1215 | 87% | 87% | 0,95 | 3578 |
| artigo + tipo_media | 1215 | 75% | 75% | 0,87 | 3712 |
| artigo + clima | 3645 | 42% | 48% | 0,70 | 4125 |
| artigo + incerteza | 1215 | 38% | 44% | 0,67 | 327 |
| artigo + hierarquia | 60 | 39% | 37% | 0,66 | 3901 |
| ajustado (6 chaves) | 78 | 22% | 27% | 0,41 | 1315 |

"Empates" = pares vizinhos no ranking com o mesmo score (até a 3ª casa), somados em todos os perfis; foram resolvidos pela maior confiança média e, depois, pela ordem alfabética.

## O que depende do banco

- **E2 (banco manual × banco vivo):** mesmo modelo (ajustado, sem clima), mesmos 20 destinos e os 4 perfis de teste. Mesmo 1º lugar em **0 de 4** perfis; top-3 em comum 42%; τ médio 0,31.
  Atributos com maior diferença média (|vivo − inventado|, pontos de 0 a 10): transporte 2,2; seguranca 1,2; tipo.cidade 1,1; atividade.radical 0,9; acomodacao 0,9.
  Custos (diferença média em %): custo.economico.baixa 63%; custo.moderado.baixa 57%; custo.luxo.baixa 52%.
  Maiores diferenças individuais: Jericoacoara / seguranca: 8,0 → 4,0; Chapada Diamantina / transporte: 4,0 → 7,7; Arraial do Cabo / transporte: 5,0 → 8,7; Bonito / transporte: 5,0 → 8,3; Monte Verde / transporte: 4,0 → 7,3.
  Lista completa em `resultados/e2_diferencas_atributos.csv`.
- **E4 (incerteza):** ligar a chave `incerteza` (com as outras 5 ligadas) mantém o mesmo 1º lugar em 46% dos perfis (τ médio 0,64); o score muda em média 1,05 ponto. Correlação entre a confiança média do destino e a variação do score: -0,11.
  Mais sobe: Macaé (13,44 posição em média, confiança 0,49). Mais desce: Lençóis Maranhenses (-9,99, confiança 0,62).
  Variação média do score (com − sem): -0,60. Mecanismo esperado: um dado incerto vira um número fuzzy largo, que "encosta" em termos vizinhos; mais regras disparam e o centróide vai para o meio da escala (10). Sem a incerteza, 96% dos scores ficam acima de 10; para esses, o esperado é que a incerteza baixe mais o score dos destinos de menor confiança (aqui isso NÃO aparece: a correlação não é positiva).
- **E5 (banco ao longo do tempo):** há 1 snapshot(s); são precisos 2.
- **E6 (avaliação humana):** planilhas `resultados/avaliacao_<membro>.csv` com o top-5 de cada perfil; depois de preenchidas, `python experimentos.py resumo_avaliacao`.

## O custo da hierarquia

**E7:** modelo ajustado com as outras 5 chaves iguais; 104 perfis × 88 destinos.

| Sistema | Regras | ms/destino (enumerando as regras) | ms/destino (convolução max-min) |
|---|---|---|---|
| único (hierarquia desligada) | 3645 | 11,00 | 1,03 |
| hierárquico (ligada) | 78 | 1,36 | 1,27 |

- Mesmo 1º lugar: **44%** dos perfis; top-3 em comum: **50%**; τ de Kendall médio: **0,66**.
- Os scores não são iguais: diferença média de 0,61 ponto (média 14,41 no único × 14,28 no hierárquico; correlação 0,89). Por isso o que se compara é a **ordem**.
- O tempo "enumerando" é o de um motor Mamdani comum, que percorre todas as regras (amostra de 80 pares). Com a convolução max-min, o sistema único também fica rápido: o ganho da hierarquia é **legibilidade** (78 regras que dá para ler e explicar), não velocidade.
- **O que se perde:** só há interação entre variáveis do mesmo grupo (não dá para escrever "segurança baixa E orçamento folgado…"); o agrupamento foi escolha do grupo; e cada etapa intermediária resume a informação em 3 níveis, além de o centróide nunca chegar às pontas da escala.

## Limitações

- As regras do artigo são **inferidas**; a replicação mostra que reproduzimos o nosso modelo anterior, não os números publicados.
- Perfis **inventados** (4) e **sintéticos** (100); a avaliação humana (E6) ainda não foi feita.
- Parte dos valores do banco vivo é **estimada** por LLM, seguindo rubricas; as conversões (log das hospedagens, 300 km do aeroporto, homicídios/10) são escolhas nossas, documentadas no README.
- Dado ausente vira a mediana do banco, com confiança 0; destinos com mais de 2 atributos imputados saem dos rankings.
- Custo em dólar com câmbio fixo (R$ 5,50) na variante artigo; temporada sim/não.
- As alterações (E3) mudam o ranking; sem gabarito, não dá para dizer que o melhoram.
