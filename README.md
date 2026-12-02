# Lógica Nebulosa: recomendação turística fuzzy com um banco vivo de destinos

Trabalho de graduação em Lógica Nebulosa. Parte do artigo de Khan et al. (2017), *Tourist Spot
Recommendation System Using Fuzzy Inference System*, e substitui o banco de 20 destinos compilados à
mão por um **banco vivo** de destinos brasileiros, em que cada valor tem fonte, data e grau de
confiança.

| Pasta | Conteúdo |
|---|---|
| `banco_vivo/` | O banco de destinos: `destinos/*.json`, a fila de coleta (`fila.csv`), os lotes (`lotes.csv`), os scripts reexecutáveis e o controle de qualidade. Contrato: `ESQUEMA.md`. Situação: `PROGRESSO.md` e `sessoes/`. |
| `modelo_fuzzy/` | O modelo do artigo, com chaves liga/desliga para as alterações do grupo, e os experimentos E1–E7. Ver `README.md` e `RESULTADOS.md`. |
| `prompts/` | Os prompts das sessões do Claude Code (coleta e modelo). |
| `relatorio/` | O relatório final da Parte 2 em formato de artigo (ABNT), `Relatorio_Parte2.pdf`, e o gerador que lê os números dos resultados e do banco. |
| `apresentacao/` | O gerador da apresentação final (`.pptx`, no estilo da Parte 1), que lê os números dos resultados e do banco. |
| `parte1/` | O artigo e a apresentação da Parte 1 (entregue). |
| `parte2_versao_completa/` | O protótipo anterior e as entregas da Parte 2 (só leitura). |

## Quero participar

Leia o **[CONTRIBUTING.md](CONTRIBUTING.md)**. Em resumo: pegue uma issue (para a coleta, uma
issue com a etiqueta `lote`), trabalhe num ramo próprio e entregue por PR.

## Rodar

```
python banco_vivo/scripts/validar.py                 # valida o banco contra o ESQUEMA
python banco_vivo/scripts/relatorio.py               # status da fila e cobertura por atributo
python banco_vivo/scripts/montar_lotes.py --listar   # andamento dos lotes
cd modelo_fuzzy && python testes/rodar_testes.py && python experimentos.py
```
