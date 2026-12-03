# Relatório

`Relatorio_Resumido.pdf`, na raiz do repositório, é o relatório da Parte 2 (10 páginas, em LaTeX): o modelo, a
coleta de dados e os resultados. O mesmo texto é a página inicial do repositório (`README.md`).

```
python relatorio/gerar_resumo.py
```

O texto fica em dois modelos com o mesmo conteúdo, `resumo/modelo.tex` (o PDF) e `resumo/modelo.md` (o README): ao
mudar um, mude o outro. O gerador troca os marcadores pelos números lidos de `modelo_fuzzy/resultados/` e de
`banco_vivo/` (nada é digitado à mão), grava `resumo/Relatorio_Resumido.tex` e compila o PDF com o
[Tectonic](https://tectonic-typesetting.github.io) (ou com o `latexmk`/`pdflatex`, se houver uma distribuição LaTeX).
O `.tex` preenchido também compila no Overleaf, enviado junto com as figuras de `modelo_fuzzy/resultados/figuras/`.

O script para com erro se uma conclusão escrita no texto deixar de valer (por exemplo, o E6-V deixar de ser empate
ou as variantes deixarem de superar o sorteio). Nesse caso, o texto precisa ser reescrito.
