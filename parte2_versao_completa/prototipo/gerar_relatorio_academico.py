"""Gera a versão ACADÊMICA do relatório (entrega ao professor) a partir de resultados/resultados.json.

Uso:  python experimentos.py
      python gerar_relatorio_academico.py
"""
import json
import subprocess
from pathlib import Path

from gerar_relatorio import (DIAGRAMA, MESES, NAVEGADORES, NOMES_ATIV, NOMES_ESTILO, NOMES_PASSEIO,
                             NOMES_TIPO, num, reais)

AQUI = Path(__file__).parent
RES = AQUI / "resultados"
PDF = AQUI.parent / "Trabalho_Logica_Nebulosa_Parte2.pdf"
ANO = 2026
AUTORES = ["Frederico José Poli Antunes", "Guilherme Pacheco Mendonça",
           "Luiz Henrique Gomes de Oliveira", "Maurício Pollis Davis"]

CSS = """
@page { size: A4; margin: 30mm 20mm 20mm 30mm;
        @bottom-right { content: counter(page); font-family: "Times New Roman", serif; font-size: 10pt; color: #444; } }
@page :first { @bottom-right { content: none; } }
body { font-family: "Times New Roman", Times, serif; font-size: 11.5pt; line-height: 1.45; color: #111; margin: 0; }
p { text-align: justify; margin: 0 0 7px; text-indent: 1.25cm; }
p.sem { text-indent: 0; }
h1 { font-size: 12.5pt; text-transform: uppercase; margin: 20px 0 8px; break-after: avoid; }
h2 { font-size: 11.5pt; margin: 14px 0 6px; break-after: avoid; }
.quebra { break-before: page; }
.capa { height: 247mm; display: flex; flex-direction: column; justify-content: space-between; text-align: center; }
.capa .topo { font-size: 12pt; text-transform: uppercase; line-height: 1.6; }
.capa .titulo { font-size: 15pt; font-weight: bold; text-transform: uppercase; line-height: 1.4; }
.capa .subtitulo { font-size: 12.5pt; margin-top: 8px; }
.capa .natureza { width: 55%; margin-left: 45%; text-align: justify; font-size: 10.5pt; line-height: 1.35; }
.resumo p { text-indent: 0; }
.pc { margin-top: 8px; text-indent: 0; }
.legenda { font-size: 10pt; text-align: center; margin: 12px 0 4px; break-after: avoid; }
.fonte { font-size: 9.5pt; text-align: center; margin: 3px 0 12px; color: #333; }
figure { margin: 0; break-inside: avoid; }
figure img, figure svg { display: block; margin: 0 auto; max-width: 100%; }
table { border-collapse: collapse; margin: 0 auto; font-size: 9.6pt; break-inside: avoid; }
th, td { padding: 3px 7px; text-align: left; vertical-align: top; }
thead th { border-top: 1.2px solid #000; border-bottom: 0.8px solid #000; }
tbody tr:last-child td { border-bottom: 1.2px solid #000; }
td.n, th.n { text-align: right; }
.eq { text-indent: 0; text-align: center; margin: 6px 0; font-style: italic; }
ul, ol { margin: 4px 0 8px 1.25cm; padding: 0; text-align: justify; }
li { margin: 2px 0; }
.ref p { text-indent: 0; text-align: left; margin-bottom: 9px; }
.grade3 { display: flex; gap: 14px; justify-content: center; }
.grade3 table { margin: 0; }
"""


def legenda(tipo, n, texto):
    return f'<div class="legenda"><b>{tipo} {n}</b> – {texto}</div>'


FONTE = f'<div class="fonte">Fonte: elaborado pelos autores ({ANO}).</div>'


def figura(n, texto, img, largura="100%"):
    return f'<figure>{legenda("Figura", n, texto)}<img src="figuras/{img}" style="width:{largura}">{FONTE}</figure>'


def tabela_regras(titulo, linhas_nome, colunas_nome, tabela, chaves_l, chaves_c):
    cab = "".join(f"<th>{c}</th>" for c in colunas_nome)
    corpo = ""
    for kl, nl in zip(chaves_l, linhas_nome):
        corpo += f"<tr><td><b>{nl}</b></td>" + "".join(f"<td>{tabela[(kl, kc)]}</td>" for kc in chaves_c) + "</tr>"
    return f'<table><thead><tr><th colspan="4" style="text-align:center">{titulo}</th></tr>' \
           f'<tr><th></th>{cab}</tr></thead><tbody>{corpo}</tbody></table>'


def montar_html(r):
    from modelo_melhorado import TABELA_ATRATIVIDADE, TABELA_BEMESTAR, TABELA_VIABILIDADE
    rep = r["replicacao"]
    h = rep["hipoteses"][0]
    inc = rep["inconsistencia_bandarban"]
    rt = r["regras_tempo"]
    exc = r["excedente"]
    orc = r["orcamento"]
    sup = r["superficie"]
    sim = r["simulados"]
    tr = sim["transicoes"]
    mo = sim["modelos"]
    membros = r["membros"]
    n = len(membros)
    sem_filtro = sum(1 for m in membros if not m["filtro_sobreviventes"])
    pior = max(membros, key=lambda m: m["empate_M1"])
    pc = lambda x: num(x * 100, 0) + "%"

    capa = f"""
<section class="capa">
  <div class="topo">{'<br>'.join(AUTORES)}</div>
  <div>
    <div class="titulo">Sistema de recomendação turística baseado em lógica fuzzy:<br>replicação, correção e simplificação hierárquica</div>
    <div class="subtitulo">Parte 2 – Protótipo</div>
  </div>
  <div class="natureza">Trabalho apresentado à disciplina de Lógica Nebulosa como segunda parte da avaliação,
  consistindo no desenvolvimento de um protótipo que aplica lógica fuzzy a partir do artigo estudado na primeira parte.</div>
  <div class="topo">{ANO}</div>
</section>"""

    resumo = f"""
<section class="quebra resumo">
  <h1 style="text-align:center">Resumo</h1>
  <p>Este trabalho desenvolve um protótipo de sistema de recomendação turística baseado em inferência fuzzy, tomando como
  referência o sistema proposto por Khan et al. (2017). O protótipo foi implementado em Python, com um motor de inferência
  Mamdani escrito sem bibliotecas especializadas, e organizado em três etapas. Na primeira, tentou-se replicar o sistema
  original. Como o artigo não publica sua base de 1215 regras, as regras foram inferidas a partir dos pesos descritos no texto,
  e foram avaliadas 3876 variações dessa hipótese; nenhuma reproduziu exatamente os valores publicados, e identificou-se
  uma inconsistência interna nos resultados do artigo (uma mesma entrada associada a dois escores distintos, {num(inc['score_exp1'], 2)} e
  {num(inc['score_exp2'], 2)}). Na segunda etapa, foram corrigidas quatro equações de entrada cujo comportamento independe da base de regras:
  a penalização de destinos que superam o requisito do usuário, a medida absoluta de orçamento, a escala do tipo de local
  composto e o tratamento binário da temporada. Na terceira etapa, propôs-se um sistema hierárquico com três subsistemas e uma
  etapa final, totalizando {rt['regras']['M4']} regras, comparado com um sistema plano equivalente de {rt['regras']['M3']} regras. Um estudo de ablação com
  {sim['n']} perfis de usuário simulados mostrou que a hierarquia preserva o primeiro colocado em {pc(tr['M3->M4']['top1'])} dos casos, enquanto as
  correções de entrada e a mudança da lógica das regras são as principais responsáveis pelas diferenças de recomendação.
  O protótipo também reduziu a ocorrência de empates no primeiro lugar e de recomendações com problemas evitáveis.</p>
  <p class="pc"><b>Palavras-chave:</b> lógica fuzzy; sistemas de recomendação; inferência de Mamdani; sistemas fuzzy hierárquicos; reprodutibilidade.</p>
</section>"""

    intro = f"""
<section class="quebra">
  <h1>1 Introdução</h1>
  <p>Na primeira parte deste trabalho foi apresentado o artigo de Khan et al. (2017), que propõe um sistema de inferência
  fuzzy para recomendar destinos turísticos a partir de seis critérios: tipo de local, beleza, segurança, orçamento,
  infraestrutura e tipo de passeio. Entre as limitações discutidas naquela ocasião, destacaram-se a explosão combinatória da
  base de regras (3 × 3 × 5 × 3 × 3 × 3 = 1215 regras) e a modelagem estática do conhecimento.</p>
  <p>O objetivo geral desta segunda parte é desenvolver um protótipo funcional que aplique lógica fuzzy ao mesmo problema,
  avaliando criticamente o sistema de referência e propondo melhorias. Os objetivos específicos são:</p>
  <ol>
    <li>reimplementar o sistema de referência e verificar se seus resultados podem ser reproduzidos;</li>
    <li>identificar e corrigir falhas nas equações que alimentam o sistema de inferência;</li>
    <li>propor uma arquitetura hierárquica que reduza o número de regras, medindo o custo dessa redução;</li>
    <li>isolar, por meio de um estudo de ablação, o efeito de cada mudança sobre as recomendações.</li>
  </ol>
  <p>O restante do texto está organizado da seguinte forma: a Seção 2 resume os conceitos utilizados; a Seção 3 descreve o
  sistema de referência; a Seção 4 apresenta a metodologia; a Seção 5 reporta os resultados; a Seção 6 discute limitações; e a
  Seção 7 conclui o trabalho.</p>

  <h1>2 Fundamentação teórica</h1>
  <h2>2.1 Conjuntos fuzzy e variáveis linguísticas</h2>
  <p>Um conjunto fuzzy <i>A</i> sobre um universo <i>X</i> é caracterizado por uma função de pertinência
  μ<sub>A</sub>: <i>X</i> → [0, 1], que atribui a cada elemento um grau de pertinência (ZADEH, 1965). Uma variável linguística
  associa termos como “baixo”, “médio” e “alto” a conjuntos fuzzy definidos sobre uma grandeza numérica. Neste trabalho são
  usadas funções triangulares, trapezoidais e gaussianas.</p>
  <h2>2.2 Inferência de Mamdani</h2>
  <p>No modelo de Mamdani (MAMDANI; ASSILIAN, 1975), cada regra tem a forma “SE <i>x</i><sub>1</sub> é <i>A</i><sub>1</sub>
  E … E <i>x</i><sub>n</sub> é <i>A</i><sub>n</sub> ENTÃO <i>y</i> é <i>B</i>”. A força de disparo de uma regra é obtida pelo
  operador mínimo sobre os graus de pertinência do antecedente; o conjunto de saída de cada regra é truncado nessa força; os
  conjuntos truncados são agregados pelo operador máximo; e o valor numérico final é obtido pela defuzzificação por centróide:</p>
  <p class="eq">y* = ∫ y · μ<sub>agr</sub>(y) dy ⁄ ∫ μ<sub>agr</sub>(y) dy</p>
  <h2>2.3 Explosão combinatória e sistemas hierárquicos</h2>
  <p>Em um sistema com <i>k</i> entradas e <i>m</i> termos por entrada, uma base de regras completa possui <i>m</i><sup>k</sup>
  regras, número que cresce exponencialmente com <i>k</i>. Sistemas fuzzy hierárquicos (RAJU; ZHOU; KISNER, 1991) decompõem o
  problema em subsistemas de poucas entradas, cujas saídas alimentam subsistemas seguintes, o que torna o crescimento do número
  de regras aproximadamente linear em <i>k</i>. Em contrapartida, o sistema passa a representar apenas as interações previstas no
  agrupamento escolhido, e cada etapa intermediária de defuzzificação descarta parte da informação.</p>
  <h2>2.4 Agregação compensatória e não compensatória</h2>
  <p>Em uma agregação compensatória, como a média ponderada, um desempenho muito bom em um critério pode compensar um
  desempenho ruim em outro. Em uma agregação não compensatória, um critério insatisfeito limita o resultado final,
  independentemente dos demais. Essa distinção é relevante em recomendação: um destino muito bonito, mas que excede
  amplamente o orçamento, não deveria ser recomendado apenas pela beleza.</p>

  <h1>3 Sistema de referência</h1>
  <p>O sistema de Khan et al. (2017) compara as preferências do usuário com atributos de cada destino armazenados em banco de
  dados, produzindo seis valores de entrada para um sistema de inferência de Mamdani com saída “Score” no intervalo [0, 20].
  A Tabela 1 resume as variáveis e as equações publicadas.</p>
  {legenda("Tabela", 1, "Variáveis de entrada do sistema de referência")}
  <table><thead><tr><th>Variável</th><th>Equação de entrada (artigo)</th><th>Termos</th></tr></thead><tbody>
    <tr><td>Tipo de local</td><td>10 − <i>s</i><sub>t</sub> (simples) ou 20 − (<i>s</i><sub>t1</sub> + <i>s</i><sub>t2</sub>) (composto)</td><td>3, trapezoidais</td></tr>
    <tr><td>Beleza</td><td>|preferência − nota do destino|</td><td>3, trapezoidais</td></tr>
    <tr><td>Segurança</td><td>|preferência − nota do destino|</td><td>5, gaussianas</td></tr>
    <tr><td>Orçamento</td><td>orçamento − custo estimado (US$, universo de −500 a 500)</td><td>3, triangulares</td></tr>
    <tr><td>Infraestrutura</td><td>|(acomodação + transporte + 10·<i>k</i>) − (valores do destino)|</td><td>3, trapezoidais</td></tr>
    <tr><td>Tipo de passeio</td><td>nota do destino para o perfil (sozinho, casal, família, amigos)</td><td>3, trapezoidais</td></tr>
  </tbody></table>{FONTE}
  <p>O artigo informa que cada termo recebe um peso (de 1 a 3, ou de 1 a 5 para segurança), que a soma máxima dos pesos é 20 e
  que foram geradas regras “para todos os casos possíveis”, mas não publica a base de regras.</p>
</section>"""

    metodo = f"""
<section>
  <h1>4 Metodologia</h1>
  <h2>4.1 Implementação</h2>
  <p>O protótipo foi implementado em Python, com as bibliotecas numpy e matplotlib. O motor de inferência de Mamdani foi
  escrito pelos autores (operador mínimo para conjunção, máximo para agregação e centróide para defuzzificação, sobre universos
  discretizados em 1001 pontos), para que cada etapa do processo de inferência fosse explícita e verificável. Foi criada uma base
  ilustrativa de 20 destinos brasileiros com notas de 0 a 10 para cada atributo, custo diário por pessoa por estilo de gasto e
  meses de alta temporada. Esses dados são fictícios e destinam-se exclusivamente ao teste do protótipo.</p>

  <h2>4.2 Replicação e inferência da base de regras (M1)</h2>
  <p>A Tabela 2 distingue os componentes do sistema de referência obtidos do artigo daqueles que precisaram ser inferidos.
  Como hipótese para a base de regras, adotou-se a leitura mais direta do texto: o consequente de cada regra é determinado pela
  soma dos pesos dos termos do antecedente (de 6 a 20), dividida em cinco faixas iguais correspondentes aos termos de saída
  (Muito Baixo a Muito Alto). Para verificar a sensibilidade dessa escolha, foram avaliados todos os 3876 mapeamentos monótonos
  possíveis entre as somas e os cinco termos de saída. O sistema resultante é denominado <b>M1</b>. Para aplicá-lo aos dados
  brasileiros, os valores monetários foram convertidos à taxa fixa de R$ 5,50 por dólar.</p>
  {legenda("Tabela", 2, "Origem dos componentes do modelo M1")}
  <table><thead><tr><th>Componente</th><th>Origem</th></tr></thead><tbody>
    <tr><td>Variáveis e equações de entrada</td><td>Publicado no artigo</td></tr>
    <tr><td>Funções de pertinência</td><td>Publicado; parâmetros não informados foram estimados a partir das figuras (ex.: σ = 0,7 nas gaussianas)</td></tr>
    <tr><td>Pesos dos termos e universo de saída</td><td>Publicado no artigo</td></tr>
    <tr><td>Consequente das 1215 regras</td><td><b>Inferido</b> (soma dos pesos em cinco faixas iguais)</td></tr>
  </tbody></table>{FONTE}

  <h2>4.3 Correção das equações de entrada (M2)</h2>
  <p>Foram identificadas quatro falhas nas equações de entrada. Por ocorrerem antes da inferência, elas afetam o sistema
  independentemente da base de regras. A Tabela 3 apresenta as equações originais e as corrigidas, em que <i>p</i> denota a
  preferência do usuário, <i>n</i> a nota do destino, <i>O</i> o orçamento e <i>C</i> o custo estimado.</p>
  {legenda("Tabela", 3, "Equações de entrada originais e corrigidas")}
  <table><thead><tr><th>Entrada</th><th>Artigo</th><th>Corrigida</th><th>Motivação</th></tr></thead><tbody>
    <tr><td>Beleza, segurança</td><td>|<i>p</i> − <i>n</i>|</td><td>10 − max(0, <i>p</i> − <i>n</i>)</td><td>Superar o requisito não deve penalizar</td></tr>
    <tr><td>Infraestrutura</td><td>diferença absoluta da soma</td><td>10 − média dos déficits<sup>a</sup></td><td>Idem; evita compensação entre itens</td></tr>
    <tr><td>Orçamento</td><td><i>O</i> − <i>C</i> (US$)</td><td>(<i>O</i> − <i>C</i>) ⁄ <i>O</i></td><td>O mesmo déficit pesa diferente em viagens de tamanhos diferentes</td></tr>
    <tr><td>Tipo composto</td><td>20 − (<i>s</i><sub>1</sub> + <i>s</i><sub>2</sub>), em escala 0–10</td><td>(<i>s</i><sub>1</sub> + <i>s</i><sub>2</sub>) ⁄ 2</td><td>A soma excede o universo da variável</td></tr>
    <tr><td>Temporada</td><td>μ<sub>alta</sub> ∈ {{0, 1}}</td><td>μ<sub>alta</sub> ∈ {{0; 0,5; 1}}<sup>b</sup></td><td>Transição gradual entre estações</td></tr>
  </tbody></table>
  <div class="fonte">Fonte: elaborado pelos autores ({ANO}).<br><sup>a</sup> Déficits: max(0, <i>p</i> − <i>n</i>) para acomodação e
  transporte, e max(0, 8 − nota da atividade) para cada atividade desejada. <sup>b</sup> Grau 0,5 para meses vizinhos a um mês de alta;
  custo = diária × dias × pessoas × [1 + (fator de alta − 1) · μ<sub>alta</sub>].</div>
  <p>O modelo <b>M2</b> utiliza as entradas corrigidas e a mesma lógica de regras do M1 (mesmo número de termos, mesmos pesos
  e mesmo mapeamento), de modo que a comparação entre M1 e M2 isola o efeito das correções de entrada.</p>

  <h2>4.4 Modelo hierárquico (M4) e sistema plano equivalente (M3)</h2>
  <p>O modelo proposto agrupa as seis entradas em três subsistemas de duas entradas, cada um respondendo a uma pergunta:
  <i>Atratividade</i> (tipo de local e beleza), <i>Viabilidade</i> (orçamento e infraestrutura) e <i>Bem-estar</i> (segurança e
  tipo de passeio). As saídas defuzzificadas dos subsistemas alimentam um sistema final de três entradas (Figura 1). Todas as
  entradas usam três termos, com os parâmetros da Tabela 4.</p>
  <figure>{legenda("Figura", 1, "Arquitetura do modelo hierárquico M4")}<div style="width:92%;margin:0 auto">{DIAGRAMA}</div>{FONTE}</figure>
  {legenda("Tabela", 4, "Funções de pertinência do modelo M4 (trap = trapezoidal; tri = triangular)")}
  <table><thead><tr><th>Variável</th><th>Termos e parâmetros</th></tr></thead><tbody>
    <tr><td>Grau de atendimento (tipo, beleza, segurança, infraestrutura, passeio), [0, 10]</td><td>Baixo trap(0, 0, 4, 6,5); Médio tri(4; 6,5; 9); Alto trap(6,5; 9; 10; 10)</td></tr>
    <tr><td>Folga de orçamento, [−0,5; 0,5]</td><td>Estoura trap(−0,5; −0,5; −0,15; 0); Justo trap(−0,15; 0; 0,05; 0,25); Folgado trap(0,05; 0,25; 0,5; 0,5)</td></tr>
    <tr><td>Saídas intermediárias, [0, 10]</td><td>Baixa trap(0, 0, 2, 5); Média tri(2, 5, 8); Alta trap(5, 8, 10, 10)</td></tr>
    <tr><td>Score final, [0, 10]</td><td>Muito Baixo trap(0, 0, 1, 2,5); Baixo tri(1; 2,5; 5); Médio tri(2,5; 5; 7,5); Alto tri(5; 7,5; 9); Muito Alto trap(7,5; 9; 10; 10)</td></tr>
  </tbody></table>{FONTE}
  <p>As bases de regras dos subsistemas estão na Tabela 5. A etapa final adota uma regra não compensatória: se duas ou mais
  saídas intermediárias são Baixas, o escore é Muito Baixo; se exatamente uma é Baixa, o escore é Médio quando as outras duas são
  Altas e Baixo nos demais casos; sem nenhuma Baixa, o escore é Muito Alto com três Altas, Alto com duas e Médio com uma ou nenhuma.
  O total é de 9 + 9 + 9 + 27 = {rt['regras']['M4']} regras.</p>
  {legenda("Tabela", 5, "Bases de regras dos subsistemas do modelo M4")}
  <div class="grade3">
    {tabela_regras("Atratividade", ["Tipo Alto", "Tipo Médio", "Tipo Baixo"], ["Bel. Alta", "Bel. Média", "Bel. Baixa"],
                   TABELA_ATRATIVIDADE, ["Alto", "Medio", "Baixo"], ["Alto", "Medio", "Baixo"]).replace("Media", "Média")}
    {tabela_regras("Viabilidade", ["Folgado", "Justo", "Estoura"], ["Infra Alta", "Infra Média", "Infra Baixa"],
                   TABELA_VIABILIDADE, ["Folgado", "Justo", "Estoura"], ["Alto", "Medio", "Baixo"]).replace("Media", "Média")}
    {tabela_regras("Bem-estar", ["Seg. Alta", "Seg. Média", "Seg. Baixa"], ["Pass. Alto", "Pass. Médio", "Pass. Baixo"],
                   TABELA_BEMESTAR, ["Alto", "Medio", "Baixo"], ["Alto", "Medio", "Baixo"]).replace("Media", "Média")}
  </div>{FONTE}
  <p>Para medir o custo da hierarquia de forma justa, construiu-se o modelo <b>M3</b>: um sistema plano de 3<sup>6</sup> = {rt['regras']['M3']}
  regras, em que o consequente de cada combinação das seis entradas é obtido pela composição das tabelas dos subsistemas com a
  regra final. M3 e M4 representam, portanto, o mesmo conhecimento; a diferença entre eles decorre apenas do encadeamento com
  defuzzificação intermediária. A comparação com as 1215 regras do artigo não é direta, pois o artigo utiliza cinco termos para
  segurança.</p>

  <h2>4.5 Desenho experimental</h2>
  <p>Os quatro modelos (Tabela 6) foram comparados em um estudo de ablação, no qual cada transição altera um único aspecto.</p>
  {legenda("Tabela", 6, "Configuração dos modelos comparados")}
  <table><thead><tr><th>Modelo</th><th>Entradas</th><th>Lógica das regras</th><th class="n">Regras</th></tr></thead><tbody>
    <tr><td>M1</td><td>Artigo</td><td>Soma de pesos (inferida)</td><td class="n">{rt['regras']['M1']}</td></tr>
    <tr><td>M2</td><td>Corrigidas</td><td>Soma de pesos (inferida)</td><td class="n">{rt['regras']['M2']}</td></tr>
    <tr><td>M3</td><td>Corrigidas</td><td>Não compensatória, sistema plano</td><td class="n">{rt['regras']['M3']}</td></tr>
    <tr><td>M4</td><td>Corrigidas</td><td>Não compensatória, hierárquica</td><td class="n">{rt['regras']['M4']}</td></tr>
  </tbody></table>{FONTE}
  <p>Foram gerados {sim['n']} perfis de usuário aleatórios (semente 42), com um ou dois tipos de local, requisitos de beleza entre
  5 e 10, de segurança entre 4 e 10, de acomodação e transporte entre 3 e 9, até duas atividades, de 3 a 7 dias, de 1 a 4 pessoas,
  mês, estilo de gasto e tipo de passeio uniformemente sorteados, e orçamento igual à mediana dos custos dos destinos para aquele
  perfil multiplicada por um fator uniforme entre 0,6 e 1,5. Para cada perfil, os 20 destinos foram ordenados por cada modelo;
  empates foram desfeitos por uma média ponderada das entradas corrigidas, com os pesos do artigo. As métricas foram:</p>
  <ul>
    <li>concordância do primeiro colocado e interseção média do top-3 entre modelos consecutivos;</li>
    <li>τ de Kendall entre as ordenações completas (variante τ<sub>a</sub>; KENDALL, 1938);</li>
    <li>taxa de empate no primeiro lugar;</li>
    <li>taxa de <i>problema evitável</i>: o primeiro colocado excede o orçamento, tem aderência média ao tipo pedido inferior a 5
    ou segurança mais de um ponto abaixo da pedida, embora exista ao menos um destino sem nenhum desses problemas.</li>
  </ul>
  <p>Complementarmente, cada integrante do grupo definiu um perfil de teste fictício, utilizado como estudo de caso, e os modelos
  foram comparados com um filtro booleano que exige o cumprimento estrito de todos os requisitos.</p>
</section>"""

    linhas_rep = "".join(
        f"<tr><td>{c['experimento']}</td><td>{c['local']}</td><td class='n'>{num(c['score_artigo'], 2)}</td>"
        f"<td class='n'>{num(p, 2)}</td><td class='n'>{num(p - c['score_artigo'], 2)}</td></tr>"
        for c, p in zip(rep["casos"], h["previsto"]))
    linhas_abl = "".join(
        f"<tr><td>{a} → {b}</td><td>{d}</td><td class='n'>{pc(tr[f'{a}->{b}']['top1'])}</td>"
        f"<td class='n'>{pc(tr[f'{a}->{b}']['top3'])}</td><td class='n'>{num(tr[f'{a}->{b}']['kendall'], 2)}</td></tr>"
        for a, b, d in [("M1", "M2", "Correção das entradas"), ("M2", "M3", "Lógica das regras"),
                        ("M3", "M4", "Hierarquia"), ("M1", "M4", "Total")])
    linhas_mod = "".join(
        f"<tr><td>{k}</td><td class='n'>{num(mo[k]['pct_empate_topo'], 1)}%</td><td class='n'>{num(mo[k]['media_empatados'], 2)}</td>"
        f"<td class='n'>{num(mo[k]['pct_top1_evitavel'], 1)}%</td></tr>" for k in ("M1", "M2", "M3", "M4"))

    def topo(m, k):
        t = m[k][0]
        extra = f" ({m['empate_' + k]} empatados)" if m["empate_" + k] > 1 else ""
        return t["destino"] + extra + (f"<sup>*</sup>" if t["problemas"] else "")

    linhas_caso = ""
    for m in membros:
        p = m["membro"]
        perfil = (f"{' + '.join(NOMES_TIPO[t] for t in p['tipos'])}; {reais(p['orcamento'])}; "
                  f"{p['pessoas']} pessoa(s), {p['dias']} dias, {MESES[p['mes'] - 1]}; {NOMES_PASSEIO[p['tipo_passeio']]}")
        filtro = ", ".join(m["filtro_sobreviventes"]) or "nenhum"
        linhas_caso += (f"<tr><td>{p['nome']}</td><td>{perfil}</td><td>{topo(m, 'M1')}</td><td>{topo(m, 'M4')}</td>"
                        f"<td>{filtro}</td></tr>")

    resultados = f"""
<section>
  <h1>5 Resultados</h1>
  <h2>5.1 Replicação</h2>
  <p>A Tabela 7 e a Figura 2 comparam os escores publicados com os produzidos pelo M1 para as mesmas entradas. O erro
  quadrático médio foi de {num(h['rmse_8_casos'], 2)} pontos na escala de 0 a 20, e de {num(h['rmse_7_consistentes'], 2)} desconsiderando o
  caso inconsistente descrito a seguir. A ordenação do experimento 1 foi reproduzida; no experimento 2, o M1 atribuiu o mesmo
  escore aos três primeiros destinos. Nenhum dos 3876 mapeamentos avaliados obteve erro menor que o mapeamento em faixas iguais.</p>
  {legenda("Tabela", 7, "Escores publicados por Khan et al. (2017) e obtidos pelo modelo M1")}
  <table><thead><tr><th>Exp.</th><th>Destino</th><th class="n">Artigo</th><th class="n">M1</th><th class="n">Diferença</th></tr></thead>
  <tbody>{linhas_rep}</tbody></table>{FONTE}
  {figura(2, "Comparação entre os escores publicados e os obtidos pelo modelo M1", "replicacao.png", "92%")}
  <p>Duas observações indicam que a base de regras original não pode ser deduzida do texto. Primeiro, o destino Bandarban possui
  exatamente as mesmas entradas nos dois experimentos do artigo, mas recebeu escores diferentes ({num(inc['score_exp1'], 2)} e
  {num(inc['score_exp2'], 2)}), o que é incompatível com um sistema de inferência determinístico. Segundo, Goa e Bandarban, no experimento 1,
  disparam regras com as mesmas somas de pesos (14 e 15), mas receberam 14,38 e 11,54. Conclui-se que os resultados do artigo não
  são reprodutíveis com a informação publicada.</p>

  <h2>5.2 Efeito das correções de entrada</h2>
  <p>A Figura 3 mostra o escore de um destino, mantidos os demais critérios favoráveis, em função de sua segurança, para um
  usuário que exige segurança 6. Com a equação original, um destino com segurança 10 recebe {num(exc['m1_seg10_pct'], 0)}% do escore máximo,
  contra {num(exc['m1_seg6_pct'], 0)}% de um destino com segurança 6 e o mesmo valor de um destino com segurança 0. A correção
  elimina a penalização do excedente (M2: {num(exc['m2_seg10_pct'], 0)}%), mas, com a lógica de soma de pesos, um destino com segurança 0
  ainda recebe {num(exc['m2_seg0_pct'], 0)}%; no M4, recebe {num(exc['m4_seg0_pct'], 0)}%.</p>
  {figura(3, "Escore em função da segurança do destino (requisito do usuário: 6)", "excedente.png", "68%")}
  <p>A Figura 4 aplica um mesmo déficit de US$ 300 a viagens de diferentes orçamentos. Na formulação original, a entrada é
  idêntica nos quatro casos e, portanto, o escore também o é, qualquer que seja a base de regras. Com a folga relativa, o tamanho
  do déficit passa a ser considerado; a intensidade da penalização, porém, depende da lógica das regras (M2: de {num(orc['m2'][0], 0)}% a
  {num(orc['m2'][-1], 0)}%; M4: de {num(orc['m4'][0], 0)}% a {num(orc['m4'][-1], 0)}%).</p>
  {figura(4, "Escore para um déficit fixo de US$ 300 em viagens de diferentes orçamentos", "orcamento.png", "68%")}

  <h2>5.3 Custo computacional e estrutura</h2>
  <p>O tempo médio de avaliação por destino foi de {num(rt['ms']['M1'], 2)} ms no M1, {num(rt['ms']['M2'], 2)} ms no M2, {num(rt['ms']['M3'], 2)} ms no M3 e
  {num(rt['ms']['M4'], 2)} ms no M4. Esses valores são indicativos, pois dependem da implementação. Mais relevante é o fato de que as
  {rt['regras']['M4']} regras do M4 podem ser inspecionadas como quatro tabelas, enquanto as {rt['regras']['M3']} regras do M3 contêm o mesmo
  conhecimento sem essa legibilidade. A Figura 5 ilustra o comportamento não compensatório da etapa final: um destino com
  atratividade 9 e viabilidade 1 recebe {num(sup['fuzzy_lindo_impagavel'])}, enquanto a média simples lhe atribuiria {num(sup['media_lindo_impagavel'])},
  valor igual ao de um destino mediano em ambos os critérios.</p>
  {figura(5, "Escore da etapa final do M4 comparado à média simples (Bem-estar fixo em nível alto)", "superficie.png", "82%")}

  <h2>5.4 Estudo de ablação</h2>
  <p>A Tabela 8 e a Figura 6 apresentam o efeito de cada transição sobre as ordenações dos {sim['n']} perfis simulados.
  A hierarquia (M3 → M4) preservou o primeiro colocado em {pc(tr['M3->M4']['top1'])} dos perfis, com τ médio de {num(tr['M3->M4']['kendall'], 2)}.
  As maiores alterações vieram da correção das entradas (primeiro colocado preservado em {pc(tr['M1->M2']['top1'])}) e da mudança da lógica
  das regras ({pc(tr['M2->M3']['top1'])}).</p>
  {legenda("Tabela", 8, "Concordância entre as ordenações de modelos consecutivos")}
  <table><thead><tr><th>Transição</th><th>Mudança isolada</th><th class="n">Mesmo 1º</th><th class="n">Top-3 comum</th><th class="n">τ médio</th></tr></thead>
  <tbody>{linhas_abl}</tbody></table>{FONTE}
  {figura(6, "Efeito de cada mudança (esquerda) e taxas de empate e de problema evitável por modelo (direita)", "ablacao.png", "96%")}
  <p>A Tabela 9 mostra que os empates no primeiro lugar concentram-se nos modelos com lógica de soma de pesos (M1 e M2). Como
  essa lógica foi inferida, tal comportamento deve ser atribuído à hipótese adotada para as regras, e não necessariamente ao
  sistema original. A taxa de problema evitável caiu de {num(mo['M1']['pct_top1_evitavel'], 1)}% no M1 para {num(mo['M4']['pct_top1_evitavel'], 1)}% no M4, com ligeiro
  aumento entre M3 e M4.</p>
  {legenda("Tabela", 9, "Empates e problemas evitáveis no primeiro lugar, por modelo")}
  <table><thead><tr><th>Modelo</th><th class="n">Empate no 1º</th><th class="n">Média de empatados</th><th class="n">Problema evitável</th></tr></thead>
  <tbody>{linhas_mod}</tbody></table>{FONTE}

  <h2>5.5 Estudo de caso</h2>
  <p>A Tabela 10 resume o primeiro colocado de cada perfil de teste. O filtro booleano não encontrou nenhum destino para
  {sem_filtro} dos {n} perfis. No perfil de {pior['membro']['nome']}, o M1 produziu {pior['empate_M1']} destinos empatados em primeiro lugar,
  {pior['empate_problemas_M1']} deles com algum dos problemas definidos na Seção 4.5. A Figura 7 apresenta os escores do M4 para todos os
  destinos e perfis.</p>
  {legenda("Tabela", 10, "Primeiro colocado por perfil de teste")}
  <table><thead><tr><th>Perfil</th><th>Resumo da preferência</th><th>M1</th><th>M4</th><th>Filtro booleano</th></tr></thead>
  <tbody>{linhas_caso}</tbody></table>
  <div class="fonte">Fonte: elaborado pelos autores ({ANO}). Perfis fictícios. Em caso de empate, exibe-se o colocado após desempate.
  <sup>*</sup> Destino com problema.</div>
  {figura(7, "Escores do M4 (0 a 10) por destino e perfil; “$” indica custo acima do orçamento", "heatmap_membros.png", "62%")}
</section>"""

    disc = f"""
<section>
  <h1>6 Discussão e limitações</h1>
  <p>Os resultados permitem separar três tipos de conclusão. As falhas nas equações de entrada e a impossibilidade de
  reproduzir os resultados são críticas ao artigo em si, pois independem de qualquer hipótese sobre as regras. Os empates
  frequentes e a maior taxa de problemas evitáveis referem-se ao M1, isto é, à interpretação adotada para a base de regras não
  publicada. Por fim, a baixa perda causada pela hierarquia é uma propriedade do modelo proposto, verificada pela comparação
  com o sistema plano equivalente.</p>
  <p>A redução de {rt['regras']['M3']} para {rt['regras']['M4']} regras tem custos que não aparecem nas métricas. O modelo hierárquico só representa
  interações entre as entradas de um mesmo subsistema; por exemplo, não é possível expressar uma regra que relacione segurança
  e orçamento diretamente. O agrupamento das entradas foi uma decisão de projeto dos autores, e outro agrupamento produziria
  outro sistema. As funções de pertinência e as regras do M4 também foram definidas pelos autores, sem validação com
  especialistas ou usuários.</p>
  <p>As principais limitações do estudo são: a base de destinos e os perfis de teste são fictícios; os perfis simulados são
  sorteados de distribuições uniformes e não representam turistas reais, de modo que as taxas obtidas servem para comparar
  modelos, e não como medida absoluta de qualidade; e não houve avaliação com usuários. Além disso, o M4 também produz empates
  quando mais de um destino atende integralmente a todos os critérios, situação em que a ordenação depende do critério de
  desempate.</p>

  <h1>7 Conclusão</h1>
  <p>Este trabalho desenvolveu um protótipo de recomendação turística baseado em inferência fuzzy, partindo do sistema de
  Khan et al. (2017). A tentativa de replicação mostrou que os resultados do artigo não são reprodutíveis, tanto pela ausência
  da base de regras quanto por uma inconsistência interna nos resultados publicados. Foram identificadas e corrigidas quatro
  falhas nas equações de entrada, cujo efeito independe das regras. Propôs-se um sistema hierárquico de {rt['regras']['M4']} regras
  que, comparado a um sistema plano equivalente de {rt['regras']['M3']} regras, preservou o primeiro colocado em {pc(tr['M3->M4']['top1'])} dos perfis
  simulados, o que indica que a redução do número de regras teve baixo custo para as recomendações.</p>
  <p>Como trabalhos futuros, sugerem-se: avaliar o protótipo com preferências reais e com a opinião dos próprios usuários sobre as
  recomendações; ajustar automaticamente os parâmetros das funções de pertinência, por exemplo com ANFIS, como proposto no
  artigo original; estender o sistema para recomendação a grupos, agregando as preferências dos integrantes; e solicitar aos
  autores do artigo a base de regras original, para uma replicação completa.</p>
</section>"""

    refs = """
<section class="ref">
  <h1>Referências</h1>
  <p>KENDALL, M. G. A new measure of rank correlation. <b>Biometrika</b>, v. 30, n. 1/2, p. 81-93, 1938.</p>
  <p>KHAN, H. et al. Tourist spot recommendation system using fuzzy inference system. In: INTERNATIONAL CONFERENCE ON NATURAL
  COMPUTATION, FUZZY SYSTEMS AND KNOWLEDGE DISCOVERY, 13., 2017. <b>Proceedings</b> [...]. IEEE, 2017.</p>
  <p>MAMDANI, E. H.; ASSILIAN, S. An experiment in linguistic synthesis with a fuzzy logic controller. <b>International Journal
  of Man-Machine Studies</b>, v. 7, n. 1, p. 1-13, 1975.</p>
  <p>RAJU, G. V. S.; ZHOU, J.; KISNER, R. A. Hierarchical fuzzy control. <b>International Journal of Control</b>, v. 54, n. 5,
  p. 1201-1216, 1991.</p>
  <p>ZADEH, L. A. Fuzzy sets. <b>Information and Control</b>, v. 8, n. 3, p. 338-353, 1965.</p>
</section>"""

    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<title>Sistema de recomendação turística baseado em lógica fuzzy</title><style>{CSS}</style></head>
<body>{capa}{resumo}{intro}{metodo}{resultados}{disc}{refs}</body></html>"""


def main():
    r = json.loads((RES / "resultados.json").read_text(encoding="utf-8"))
    html = RES / "relatorio_academico.html"
    html.write_text(montar_html(r), encoding="utf-8")
    nav = next((n for n in NAVEGADORES if Path(n).exists()), None)
    if nav is None:
        print("Navegador não encontrado; abra", html, "e imprima em PDF.")
        return
    subprocess.run([nav, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={PDF}", html.resolve().as_uri()], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("PDF gerado:", PDF)


if __name__ == "__main__":
    main()
