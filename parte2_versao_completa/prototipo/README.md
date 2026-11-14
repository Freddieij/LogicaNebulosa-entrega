# Protótipo — Recomendação turística fuzzy (Parte 2)

Requisitos: Python 3 com `numpy` e `matplotlib`. O PDF é impresso pelo Edge ou pelo Chrome.

```bash
python experimentos.py               # roda tudo e gera resultados/ e as figuras
python gerar_relatorio.py            # relatório curto para a equipe  -> ../Relatorio_Prototipo_Fuzzy.pdf
python gerar_relatorio_academico.py  # trabalho para o professor      -> ../Trabalho_Logica_Nebulosa_Parte2.pdf
node gerar_slides.js                 # apresentação (.pptx)           -> ../Apresentacao_Parte2.pptx
```

Para levar a apresentação ao Google Slides: abra a apresentação e use *Arquivo → Importar slides*, enviando o `.pptx`.
Os slides usam as fontes Space Grotesk e Inter, que já existem no Google Slides.

Para usar as preferências reais do grupo, edite `dados/preferencias.json` e rode os dois comandos de novo.
Os destinos ficam em `dados/destinos.json` (dados ilustrativos).

| Arquivo | O que faz |
|---|---|
| `fuzzy.py` | Motor Mamdani feito do zero: pertinências, regras (E = mín), agregação (máx), centróide |
| `modelo_original.py` | M1: sistema do artigo com **regras inferidas** (as 1215 regras não foram publicadas; hipótese = soma dos pesos) |
| `replicacao.py` | A1: roda as entradas publicadas no artigo e testa 3876 variações da hipótese de regras |
| `modelo_melhorado.py` | M4 (A2 + A3): entradas corrigidas, 4 sistemas encadeados (54 regras), média ponderada (desempate) e filtro sim/não |
| `modelos_ablacao.py` | M2 (entradas corrigidas + regras do M1) e M3 (mesmo conhecimento do M4 num sistema único de 729 regras) |
| `experimentos.py` | Todos os testes, a ablação com 300 usuários simulados, as figuras e `resultados/scores_membros.csv` |
| `gerar_relatorio.py` | Monta o relatório HTML e imprime o PDF |
