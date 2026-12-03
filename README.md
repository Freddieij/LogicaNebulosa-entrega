# Recomendação turística com lógica fuzzy e um banco vivo de destinos brasileiros

### 📄 [Relatório resumido (PDF)](Relatorio_Resumido.pdf): estrutura do modelo, coleta de dados e resultados, em 7 páginas

Trabalho da disciplina de Lógica Nebulosa, Parte 2. Frederico José Poli Antunes, Guilherme Pacheco Mendonça,
Luiz Henrique Gomes de Oliveira e Maurício Pollis Davis, dezembro de 2026.

Partimos do recomendador fuzzy de Khan et al. (2017), *Tourist Spot Recommendation System Using Fuzzy Inference
System*. Reimplementamos o modelo, trocamos os 20 destinos com notas inventadas por um **banco de 534 destinos
brasileiros reais**, em que cada valor tem fonte, data e grau de confiança, e testamos oito ajustes ao modelo numa
avaliação às cegas. O modelo recomenda bem acima do sorteio, mas os nossos ajustes empataram com o modelo original.

Outros documentos:

- [Relatório completo](relatorio/Relatorio_Parte2.pdf), em formato de artigo (ABNT, 23 páginas)
- [Slides da apresentação final](apresentacao/Apresentacao_Final.pdf)

## Organização

| Pasta | Conteúdo |
|---|---|
| [`banco_vivo/`](banco_vivo/) | O banco de destinos (`destinos/*.json`), a fila de coleta, os scripts de coleta e validação, o controle de qualidade, as fotografias datadas do banco (`snapshots/`) e o cache das fontes (`brutos/`). Contrato do formato: [`ESQUEMA.md`](banco_vivo/ESQUEMA.md) |
| [`modelo_fuzzy/`](modelo_fuzzy/) | O motor Mamdani, o modelo do artigo com as 8 chaves liga/desliga, os experimentos E1–E7, os testes e os resultados. Ver [`README.md`](modelo_fuzzy/README.md) e [`RESULTADOS.md`](modelo_fuzzy/RESULTADOS.md) |
| [`frontend/`](frontend/) | Interface web: simulador, painel dos experimentos e explorador do banco com mapa |
| [`relatorio/`](relatorio/) | O relatório completo e os geradores dos dois relatórios |
| [`apresentacao/`](apresentacao/) | Os slides da apresentação final |
| [`prompts/`](prompts/) | O prompt fixo usado na coleta |
| [`parte1/`](parte1/), [`parte2_versao_completa/`](parte2_versao_completa/) | Entregas anteriores: o artigo, os slides e o protótipo M1–M4 |

## Como rodar

Python 3.12 ou mais novo, com numpy e matplotlib (`pip install numpy matplotlib`).

```
python frontend/servidor.py                 # interface em http://127.0.0.1:8000
python banco_vivo/scripts/validar.py        # valida o banco contra o ESQUEMA
python banco_vivo/scripts/relatorio.py      # status da fila e cobertura por atributo
cd modelo_fuzzy
python testes/rodar_testes.py               # testes do modelo
python experimentos.py                      # E1 a E7: CSVs, figuras e RESULTADOS.md
```
