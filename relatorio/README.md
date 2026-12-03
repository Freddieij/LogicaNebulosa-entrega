# Relatórios da Parte 2

`Relatorio_Parte2.pdf` é o relatório completo da Parte 2, em formato de artigo científico (ABNT NBR 6022): o
artigo de Khan et al. (2017), o protótipo da primeira etapa (M1–M4), o banco vivo coletado com LLM, o modelo fuzzy
com as 8 chaves, os experimentos E1–E7 e a avaliação às cegas (E6 e E6-V).

```
python relatorio/gerar_relatorio.py
```

O gerador lê os números de `modelo_fuzzy/resultados/` e de `banco_vivo/` (nada é digitado à mão), monta o HTML e
o converte em PDF com o Edge (ou o Chrome) sem interface. Se o banco ou os resultados mudarem, rode
`python experimentos.py` em `modelo_fuzzy/` e gere o relatório de novo.

O script para com erro se uma conclusão escrita no texto deixar de valer: o E6-V deixar de ser empate, as variantes
deixarem de superar o sorteio, o E1 deixar de reproduzir o M1, a correlação do E4 ficar positiva, ou um dos erros
citados na seção 8.7 sumir das notas dos juízes ou do banco. Nesses casos, o texto precisa ser reescrito.

Ficam fixos no código, com a origem ao lado: os números do protótipo da primeira etapa (do relatório em
`parte2_versao_completa/`), o número de decisões de método (40, das quais 17 abertas) e o de pessoas que coletaram.

Formatação: A4, margens de 3 cm (superior e esquerda) e 2 cm (inferior e direita), Times New Roman 12, espaço 1,5,
resumo e abstract com palavras-chave, seções numeradas (NBR 6024), legendas de tabelas e figuras acima, com a fonte
abaixo, e referências pela NBR 6023.

## Relatório resumido

`Relatorio_Resumido.pdf`, na raiz do repositório, é a versão curta (10 páginas, em LaTeX): o modelo, a coleta de dados
e os resultados. O mesmo texto é a página inicial do repositório (`README.md`).

```
python relatorio/gerar_resumo.py
```

O texto fica em dois modelos com o mesmo conteúdo, `resumo/modelo.tex` (o PDF) e `resumo/modelo.md` (o README): ao
mudar um, mude o outro. O gerador troca os marcadores pelos números lidos dos resultados e do banco, grava
`resumo/Relatorio_Resumido.tex` e compila o PDF com o [Tectonic](https://tectonic-typesetting.github.io) (ou com o
`latexmk`/`pdflatex`, se houver uma distribuição LaTeX). O `.tex` preenchido também compila no Overleaf, enviado junto
com as figuras de `modelo_fuzzy/resultados/figuras/`. Como o relatório completo, ele para com erro se uma conclusão do
texto deixar de valer.
