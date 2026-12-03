"""Gera o relatório resumido do trabalho (Relatorio_Resumido.pdf, na raiz do repositório).

Uso (de qualquer pasta):
    python relatorio/gerar_resumo.py

É a versão curta do relatório completo (relatorio/Relatorio_Parte2.pdf): estrutura do modelo, coleta de dados
e resultado principal. Os números NÃO são digitados à mão: vêm de modelo_fuzzy/resultados/ (resumo.json e CSVs)
e de banco_vivo/. O script para com erro se uma conclusão escrita no texto deixar de valer.

Saída: relatorio/Relatorio_Resumido.html (intermediário) e Relatorio_Resumido.pdf (Edge ou Chrome sem interface).
"""
import csv
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
RES = RAIZ / "modelo_fuzzy" / "resultados"
FIG = RES / "figuras"
BANCO = RAIZ / "banco_vivo"
HTML = AQUI / "Relatorio_Resumido.html"
PDF = RAIZ / "Relatorio_Resumido.pdf"
AUTORES = ["Frederico José Poli Antunes", "Guilherme Pacheco Mendonça",
           "Luiz Henrique Gomes de Oliveira", "Maurício Pollis Davis"]
NAVEGADORES = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
               r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
               r"C:\Program Files\Google\Chrome\Application\chrome.exe"]
EXEMPLO = ("MS-bonito", "beleza")  # destino e atributo mostrados como exemplo do formato


# ---- formatação pt-BR ----
def num(x, d=2):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def mil(x):
    return num(x, 0)


def pc(x, d=0):
    return num(x, d) + "%"


def sinal(x, d=2):
    return ("+" if x > 0 else "−" if x < 0 else "") + num(abs(x), d)


# ---- leitura ----
def ler_csv(caminho, sep=";"):
    with open(caminho, encoding="utf-8-sig") as f:
        linhas = list(csv.DictReader(f, delimiter=sep))
    for l in linhas:
        for k, v in l.items():
            if v is not None and re.fullmatch(r"-?\d+(,\d+)?", v):
                l[k] = float(v.replace(",", "."))
    return linhas


RESUMO = json.loads((RES / "resumo.json").read_text(encoding="utf-8"))
E3 = {x["variante"]: x for x in ler_csv(RES / "e3_efeito_chaves.csv")}
E7 = ler_csv(RES / "e7_hierarquia.csv")
MEDIA = "média dos avaliadores"


def avaliacao(pasta):
    med = ler_csv(RES / pasta / "resumo_medias.csv")
    cmp_ = ler_csv(RES / pasta / "resumo_comparacoes.csv")
    return ({(x["avaliador"], x["grupo"]): x["nota_media"] for x in med},
            {(x["avaliador"], x["comparacao"]): x for x in cmp_})


E6_MED, E6_CMP = avaliacao("e6")
E6V_MED, E6V_CMP = avaliacao("e6_validacao")


def estat_banco():
    arqs = sorted((BANCO / "destinos").glob("*.json"))
    metodos, confs, dominios = Counter(), defaultdict(list), set()
    valores = citacoes = 0
    ufs = set()
    for a in arqs:
        d = json.loads(a.read_text(encoding="utf-8"))
        ufs.add(d["uf"])
        for k, v in d["atributos"].items():
            if k.startswith("extra.") or v.get("valor") is None:
                continue
            valores += 1
            metodos[v["metodo"]] += 1
            confs[v["metodo"]].append(v.get("confianca", 0))
            for f in v.get("fontes") or []:
                citacoes += 1
                m = re.match(r"https?://([^/]+)", f.get("url", ""))
                if m:
                    dominios.add(m.group(1))
    with open(BANCO / "fila.csv", encoding="utf-8-sig") as f:
        fila = list(csv.DictReader(f))
    reav = ler_csv(BANCO / "qualidade" / "reavaliacao.csv", sep=",")
    difs = [abs(float(x["diferenca"])) for x in reav if str(x["diferenca"]).strip() not in ("", "None")]
    alertas = ler_csv(BANCO / "qualidade" / "alertas.csv", sep=",")
    return {"destinos": len(arqs), "ufs": len(ufs), "valores": valores, "metodos": metodos,
            "conf": {k: sum(v) / len(v) for k, v in confs.items()}, "citacoes": citacoes,
            "dominios": len(dominios), "fila": len(fila), "alertas": len(alertas),
            "reav_n": len(difs), "reav_media": sum(difs) / len(difs),
            "reav_ate1": 100 * sum(d <= 1 for d in difs) / len(difs)}


B = estat_banco()
NB = RESUMO["banco"]
EX = json.loads((BANCO / "destinos" / f"{EXEMPLO[0]}.json").read_text(encoding="utf-8"))
EX_ATR = EX["atributos"][EXEMPLO[1]]

# Números usados no texto
R_ARTIGO = int(E3["artigo"]["n_regras"])
R_AJUSTADO = int(E3["ajustado (8 chaves)"]["n_regras"])
R_UNICO = int(next(x["n_regras"] for x in E7 if x["sistema"].startswith("único")))
AJ_ART = E6V_CMP[(MEDIA, "ajustado − artigo")]
AJ_SORT = E6V_CMP[(MEDIA, "ajustado − sorteado")]
ART_SORT = E6V_CMP[(MEDIA, "artigo − sorteado")]
E6_AJ_ART = E6_CMP[(MEDIA, "ajustado − artigo")]
CONC = RESUMO["e6v"]["concordancia"][0]
JUIZES = sorted({a for a, _ in E6V_MED if a != MEDIA})

# ---- Conferências: se uma conclusão do texto deixar de valer, o texto precisa ser reescrito ----
assert AJ_ART["p_permutacao"] > 0.05, "E6-V deixou de ser empate entre ajustado e artigo"
assert AJ_SORT["p_permutacao"] < 0.05 and ART_SORT["p_permutacao"] < 0.05, "as variantes deixaram de superar o sorteio"
assert min(AJ_SORT["dif_media"], ART_SORT["dif_media"]) > 1, "a vantagem sobre o sorteio caiu abaixo de 1 ponto"
assert RESUMO["e1"]["bate"] == RESUMO["e1"]["n"], "o E1 deixou de reproduzir o M1"
assert RESUMO["e4"]["corr"] < 0, "a correlação do E4 ficou positiva"
assert not NB["fixture"], "os resultados foram gerados com a fixture fictícia, não com o banco"

# ---- peças de HTML ----
NFIG = [0]
NTAB = [0]


def tabela(titulo, cab, linhas, nota=""):
    NTAB[0] += 1
    th = "".join(f"<th>{c}</th>" for c in cab)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>" for l in linhas)
    nota = f'<p class="nota">{nota}</p>' if nota else ""
    return (f'<div class="bloco"><p class="legenda">Tabela {NTAB[0]}. {titulo}</p>'
            f"<table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>{nota}</div>")


def figura(conteudo, titulo):
    NFIG[0] += 1
    return f'<div class="bloco fig">{conteudo}<p class="legenda">Figura {NFIG[0]}. {titulo}</p></div>'


def imagem(arq, largura="100%"):
    return f'<img src="{(FIG / arq).as_uri()}" style="width:{largura}">'


def svg_hierarquia():
    def caixa(x, y, w, h, t1, t2="", forte=False):
        cor, fundo = ("#0b3d63", "#0b3d63") if forte else ("#0b3d63", "#e8f1f8")
        txt = "#ffffff" if forte else "#0b3d63"
        s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fundo}" stroke="{cor}" stroke-width="1.2"/>'
        cy = y + h / 2 + (-4 if t2 else 4)
        s += f'<text x="{x + w / 2}" y="{cy}" text-anchor="middle" font-size="12" font-weight="600" fill="{txt}">{t1}</text>'
        if t2:
            s += f'<text x="{x + w / 2}" y="{cy + 15}" text-anchor="middle" font-size="10" fill="{txt}">{t2}</text>'
        return s

    def seta(x1, y1, x2, y2):
        return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#5b6b7a" stroke-width="1.2" '
                f'marker-end="url(#ponta)"/>')

    grupos = [("Atratividade", "“é o que eu quero, no mês que vou?”", ["tipo", "beleza", "clima"]),
              ("Viabilidade", "“dá para pagar e tem estrutura?”", ["orçamento", "infraestrutura"]),
              ("Bem-estar", "“é seguro e combina comigo?”", ["segurança", "passeio"])]
    s = ('<svg viewBox="0 0 640 250" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial">'
         '<defs><marker id="ponta" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">'
         '<path d="M0,0 L8,4 L0,8 z" fill="#5b6b7a"/></marker></defs>')
    y = 10
    centros = []
    for nome, pergunta, entradas in grupos:
        h = 22 * len(entradas) + 4
        for i, e in enumerate(entradas):
            ey = y + 22 * i
            s += caixa(10, ey, 110, 18, e)
            s += seta(120, ey + 9, 168, y + h / 2)
        s += caixa(170, y + h / 2 - 22, 210, 44, nome, pergunta)
        centros.append(y + h / 2)
        y += h + 14
    meio = (centros[0] + centros[-1]) / 2
    for c in centros:
        s += seta(380, c, 428, meio)
    s += caixa(430, meio - 24, 90, 48, "Final", "", forte=True)
    s += seta(520, meio, 548, meio)
    s += caixa(550, meio - 24, 80, 48, "score", "0 a 20")
    return s + "</svg>"


def fluxo(passos):
    itens = '<span class="seta">→</span>'.join(f'<div class="passo"><b>{a}</b><span>{b}</span></div>' for a, b in passos)
    return f'<div class="fluxo">{itens}</div>'


def destaque(valor, rotulo):
    return f'<div class="kpi"><div class="v">{valor}</div><div class="r">{rotulo}</div></div>'


NOMES_METODO = {
    "estimado_llm": "Nota dada a partir de textos da web, seguindo uma rubrica escrita",
    "medido_api": "Calculado por script a partir de API aberta",
    "pesquisa_web": "Número lido em páginas da web (preços, temporada)",
    "derivado": "Calculado por regra fixa a partir de outros valores",
    "oficial": "Dado de órgão público (IBGE, Ipea, MTur)",
}

# ---- texto ----
cabecalho = f"""
<header>
<p class="disciplina">Lógica Nebulosa · Parte 2 · Relatório resumido · dezembro de 2026</p>
<h1>Recomendação turística com lógica fuzzy e um banco vivo de destinos brasileiros</h1>
<p class="autores">{" · ".join(AUTORES)}</p>
</header>
<div class="caixa">
Partimos do recomendador fuzzy de Khan et al. (2017), que sugere destinos turísticos a partir das preferências do
viajante. Reimplementamos o modelo, trocamos os 20 destinos com notas inventadas por um <b>banco de
{B['destinos']} destinos brasileiros reais</b>, em que cada valor tem fonte, data e grau de confiança, e testamos
oito ajustes ao modelo numa <b>avaliação às cegas</b>. O modelo recomenda bem acima do sorteio, mas os nossos ajustes
<b>empataram</b> com o modelo original.
</div>
<div class="kpis">
{destaque(B['destinos'], f"destinos em {B['ufs']} UFs")}
{destaque(mil(B['valores']), "valores, cada um com fonte e confiança")}
{destaque(8, "ajustes ao modelo, cada um com chave liga/desliga")}
{destaque(sinal(AJ_SORT['dif_media'], 1), "pontos (escala 1–5) acima de destinos sorteados")}
</div>
<p class="nota">O relatório completo, em formato de artigo, está em <code>relatorio/Relatorio_Parte2.pdf</code>.</p>
"""

s1 = """
<h2>1. Ponto de partida</h2>
<p>O artigo de Khan et al. (2017), <i>Tourist Spot Recommendation System Using Fuzzy Inference System</i>, recomenda
destinos com inferência de Mamdani: compara o que o viajante pede com o que cada destino oferece em seis critérios e
devolve uma nota de 0 a 20. A Parte 1 do trabalho apresentou o artigo (pasta <code>parte1/</code>).</p>
<p>A primeira etapa da Parte 2 (pasta <code>parte2_versao_completa/</code>) reimplementou o sistema e propôs versões
alteradas (M1 a M4). O limite estava nos dados: os 20 destinos tinham notas inventadas pelo grupo, então os testes
mostravam quanto os modelos diferiam, mas não se recomendavam bem. Por sugestão do professor, a segunda etapa trocou
esses dados por um banco de destinos reais e manteve o modelo do artigo, com poucas alterações independentes. A pergunta
passou a ser: <b>o método do artigo funciona com destinos de verdade?</b></p>
"""

s2 = f"""
<h2>2. O modelo fuzzy</h2>
<h3>2.1 Entradas e saída</h3>
<p>Cada entrada mede a distância entre o que o viajante pede e o que o destino oferece. Quanto menor a distância, melhor
o destino para aquela pessoa.</p>
{tabela("As entradas do modelo do artigo (e a do clima, acrescentada pelo grupo).",
        ["Entrada", "O que compara", "Termos fuzzy"],
        [["Tipo", "tipo de lugar pedido (praia, serra, natureza, cidade) × nota do destino nesse tipo", "3"],
         ["Beleza", "beleza pedida × beleza do destino", "3"],
         ["Segurança", "segurança pedida × segurança do destino (o critério de maior peso)", "5"],
         ["Orçamento", "orçamento × custo da viagem (diária × dias × pessoas)", "3"],
         ["Infraestrutura", "hospedagem, transporte e atividades pedidas × oferecidas", "3"],
         ["Passeio", "adequação do destino ao tipo de viagem (sozinho, casal, família, amigos)", "3"],
         ["Clima <i>(nosso)</i>", "chuva média do mês da viagem", "3"]])}
<h3>2.2 Inferência</h3>
<p>O motor de inferência foi escrito do zero em Python e numpy, sem biblioteca de lógica fuzzy, para que cada passo
possa ser conferido:</p>
{fluxo([("Fuzzificação", "grau de cada entrada em cada termo"),
        ("Regras", f"{mil(R_ARTIGO)} regras SE… ENTÃO…"),
        ("Agregação", "máximo das saídas ativadas"),
        ("Defuzzificação", "centróide → score de 0 a 20")])}
<p>O artigo publica as variáveis, as funções de pertinência e o peso de cada termo, mas <b>não publica as
{mil(R_ARTIGO)} regras</b>. Inferimos o consequente de cada regra pela soma dos pesos dos termos do antecedente,
dividida em 5 faixas iguais (de Muito Baixo a Muito Alto). Essa hipótese reproduz a replicação da primeira etapa nos
{RESUMO['e1']['n']} casos testados.</p>
{figura(imagem("f1_pertinencias.png"), "Funções de pertinência das entradas e da saída (as do artigo, mais a do clima).")}
<h3>2.3 Os oito ajustes</h3>
<p>O modelo final é o do artigo mais oito alterações, cada uma com uma chave liga/desliga. Com todas desligadas, tem-se
a variante <b>artigo</b> (a replicação); com todas ligadas, a variante <b>ajustado</b>. Assim, o efeito de cada
alteração pode ser medido isoladamente.</p>
{tabela("As oito alterações do grupo.",
        ["Chave", "O que muda", "Motivo"],
        [["pelo_menos", "Superar o pedido em beleza, segurança e infraestrutura não tira pontos", "falha do artigo"],
         ["orcamento_pct", "Folga do orçamento em %, não em dólares", "falha do artigo"],
         ["hierarquia", f"3 subsistemas + 1 final ({R_AJUSTADO} regras) no lugar do sistema único", "legibilidade"],
         ["clima", "Nova entrada: chuva do mês da viagem", "dado novo do banco"],
         ["incerteza", "A confiança do dado vira a largura do número fuzzy de entrada", "dado novo do banco"],
         ["tipo_min", "Com dois tipos pedidos, vale o mais fraco (E fuzzy)", "erro observado"],
         ["tipo_veto", "Sem o tipo pedido, o destino é vetado; beleza e segurança não compensam", "erro observado"],
         ["luxo_veto", "Para quem pede luxo, destino sem oferta de luxo é vetado", "erro observado"]])}
<p><b>Incerteza.</b> Uma entrada de valor <i>v</i> e confiança <i>c</i> (de 0 a 1) vira o triângulo
(<i>v</i> − <i>w</i>, <i>v</i>, <i>v</i> + <i>w</i>), com <i>w</i> = 30% do universo × (1 − <i>c</i>). Um dado
oficial (<i>c</i> ≈ 1) entra como um número exato, como no artigo; uma nota estimada com confiança 0,4 entra como uma
faixa de ±1,8 ponto na escala de 0 a 10.</p>
<p><b>Hierarquia.</b> Como a lógica inferida é uma soma de pesos, ela pode ser feita por partes. As entradas se agrupam
em três perguntas, e a etapa final preserva o peso maior que o artigo dá à segurança:</p>
{figura(svg_hierarquia(), f"Modelo hierárquico: {R_AJUSTADO} regras no total, contra {mil(R_UNICO)} num sistema único com clima.")}
"""

ex_fonte = (EX_ATR.get("fontes") or [{}])[0]
ex_json = json.dumps({EXEMPLO[1]: {k: EX_ATR[k] for k in ("valor", "unidade", "metodo", "confianca") if k in EX_ATR}
                      | {"fontes": [{k: ex_fonte[k] for k in ("url", "titulo", "acesso") if k in ex_fonte}],
                         "evidencia": EX_ATR.get("evidencia", ""), "coletado_em": EX_ATR.get("coletado_em", "")}},
                     ensure_ascii=False, indent=2)
ordem_met = sorted(B["metodos"], key=lambda m: -B["metodos"][m])
s3 = f"""
<h2>3. A coleta de dados: o banco vivo</h2>
<p>O banco tem <b>{B['destinos']} destinos em {B['ufs']} UFs</b>, tirados de uma fila de {mil(B['fila'])} municípios
do Mapa do Turismo Brasileiro, em ordem de prioridade. A regra central é que <b>nenhum valor é inventado</b>: ou há
fonte, ou o campo fica vazio com o motivo. O banco é “vivo” porque o que pode ser medido é medido por scripts que podem
ser rodados de novo, e o restante é datado para ser revisto.</p>
<h3>3.1 Formato</h3>
<p>Cada destino é um arquivo JSON (<code>banco_vivo/destinos/&lt;UF&gt;-&lt;nome&gt;.json</code>). Cada atributo
guarda o valor, a unidade, o método, a confiança, as fontes e uma evidência curta. Exemplo real
({EX['nome']}, {EX['uf']}):</p>
<pre>{ex_json}</pre>
<p>As notas de 0 a 10 seguem rubricas escritas no contrato do banco (<code>banco_vivo/ESQUEMA.md</code>). Na rubrica
de presença, por exemplo, 10 = principal atrativo, 7 = presente e relevante, 4 = secundário, 0 = ausente.</p>
<h3>3.2 De onde vêm os dados</h3>
{tabela("Atributos do banco e a sua origem.",
        ["Atributos", "Origem"],
        [["População, homicídios por 100 mil habitantes, categoria turística", "IBGE, Ipea, Ministério do Turismo"],
         ["Chuva e temperatura mensais", "Open-Meteo e INMET (médias de 10 anos ou mais)"],
         ["Distância ao aeroporto, hospedagens e restaurantes no mapa", "ANAC, OpenStreetMap"],
         ["Tipo (praia, serra, natureza, cidade), beleza, segurança percebida, qualidade da hospedagem, acesso, atividades, adequação ao tipo de viagem",
          "notas pela rubrica, a partir de páginas da web citadas"],
         ["Diárias (econômico, moderado, luxo; baixa e alta temporada), preço de passeio, meses de alta temporada",
          "preços observados na web; os ausentes são completados por 6 regras fixas, iguais para todos"]])}
<h3>3.3 Como foi coletado</h3>
<p>A coleta foi dividida em lotes de 20 destinos. Cada lote foi feito por uma sessão de um assistente de IA (modelo de
linguagem) guiada por um prompt fixo (<code>prompts/prompt_coleta.md</code>), em quatro passos:</p>
<ol>
<li><b>Dados medidos:</b> scripts Python (<code>banco_vivo/scripts/</code>) consultam as APIs abertas e guardam as
respostas cruas em cache (<code>banco_vivo/brutos/</code>), para reprocessar sem baixar de novo;</li>
<li><b>Pesquisa web:</b> leitura de páginas sobre cada destino, notas pela rubrica e preços observados, sempre com a
fonte e a evidência;</li>
<li><b>Custos derivados:</b> um script completa os preços ausentes com regras fixas (por exemplo, a alta temporada
ausente é a baixa multiplicada pela razão entre alta e baixa do próprio destino ou, sem ela, pela mediana do banco);</li>
<li><b>Controle de qualidade</b> e entrega por <i>pull request</i>, com validação automática.</li>
</ol>
{tabela("De onde vêm os valores do banco.",
        ["Método", "O que é", "Valores", "%", "Confiança média"],
        [[f"<code>{m}</code>", NOMES_METODO.get(m, m), mil(B['metodos'][m]), pc(100 * B['metodos'][m] / B['valores'], 1),
          num(B['conf'][m])] for m in ordem_met],
        nota=f"{mil(B['citacoes'])} citações de {mil(B['dominios'])} sites diferentes.")}
<h3>3.4 Controle de qualidade</h3>
<ul>
<li><b>Validador</b> (<code>validar.py</code>): confere cada arquivo contra o contrato do banco e roda automaticamente
antes de qualquer alteração entrar no repositório;</li>
<li><b>Alertas de coerência</b> (<code>qualidade.py</code>): cruzam uma nota estimada com um dado medido, como
segurança percebida alta num município com taxa de homicídios alta. Os {B['alertas']} alertas foram revisados um a
um;</li>
<li><b>Reavaliação às cegas</b> (<code>reavaliar.py</code>): atributos sorteados foram avaliados de novo sem ver a nota
original. Em {mil(B['reav_n'])} reavaliações, a diferença média foi de {num(B['reav_media'])} ponto, e
{pc(B['reav_ate1'])} ficaram a até 1 ponto. Isso mede a consistência da rubrica, não o acerto;</li>
<li><b>Fontes proibidas:</b> o jornal O Povo veda o uso do seu conteúdo por IA; os registros que o citavam foram
refeitos, e a verificação automática recusa qualquer nova citação a ele.</li>
</ul>
<h3>3.5 Do banco ao modelo</h3>
<p>Alguns atributos do banco combinam dado medido e nota: a segurança do destino é a média, ponderada pela confiança, da
segurança percebida e de uma nota tirada da taxa de homicídios; a hospedagem combina a nota de qualidade com o número de hospedagens no mapa;
o transporte combina a nota de acesso com a distância ao aeroporto. A confiança de cada entrada alimenta a chave
<code>incerteza</code>. Dos {B['destinos']} destinos, {NB['n_excluidos']} ficam fora do ranking por terem dados
ausentes demais (quase sempre preço de hospedagem); entram {NB['n_validos']}.</p>
"""

med = lambda g: num(E6V_MED[(MEDIA, g)])
linhas_e6v = [[a.capitalize(), num(E6V_MED[(a, "top-5 do ajustado")]), num(E6V_MED[(a, "top-5 do artigo")]),
               num(E6V_MED[(a, "sorteados")]),
               f"{sinal(E6V_CMP[(a, 'ajustado − artigo')]['dif_media'])} (p = {num(E6V_CMP[(a, 'ajustado − artigo')]['p_permutacao'], 3)})"]
              for a in JUIZES]
linhas_e6v.append(["<b>Média</b>", f"<b>{med('top-5 do ajustado')}</b>", f"<b>{med('top-5 do artigo')}</b>",
                   f"<b>{med('sorteados')}</b>", f"<b>{sinal(AJ_ART['dif_media'])} (p = {num(AJ_ART['p_permutacao'], 3)})</b>"])
e = RESUMO
s4 = f"""
<h2>4. Avaliação</h2>
<p>Os testes usam os {NB['n_validos']} destinos válidos, 8 personas fictícias de teste (viajantes com história e
preferências), 8 personas de validação e 100 perfis sorteados. A pergunta principal é se as recomendações são boas, e
não só diferentes. Para isso, foi feita uma <b>avaliação às cegas</b>: para cada persona, juntam-se o top-5 do modelo
ajustado, o top-5 do modelo do artigo e 5 destinos sorteados, embaralhados. Um avaliador vê só a descrição da persona e
o nome e a UF de cada destino, sem saber de onde ele veio, e dá uma nota de 1 a 5. Os avaliadores são dois modelos de
linguagem diferentes, que concordam bem entre si (kappa ponderado de {num(CONC['kappa_quadratico'])};
{pc(CONC['ate_1_ponto_pct'])} das notas a até 1 ponto).</p>
<p>As personas de validação foram registradas no repositório <b>antes</b> de o modelo rodar com elas, para que os
ajustes não fossem feitos sob medida para o teste.</p>
{tabela("Nota média às cegas nas personas de validação (escala de 1 a 5).",
        ["Avaliador", "Top-5 ajustado", "Top-5 artigo", "Sorteados", "Ajustado − artigo"], linhas_e6v,
        nota="p: teste de permutação pareado por persona (8 personas).")}
{figura(imagem("f8_e6v_validacao.png", "82%"), "Notas às cegas das personas de validação, por avaliador.")}
<p>Os dois modelos ficam cerca de {num((AJ_SORT['dif_media'] + ART_SORT['dif_media']) / 2, 1)} ponto acima dos
destinos sorteados, mas a diferença entre eles ({sinal(AJ_ART['dif_media'])}) é pequena e não significativa. Nas
personas usadas durante o desenvolvimento, o ajustado tinha ficado {sinal(E6_AJ_ART['dif_media'])} ponto à frente;
nas de validação, a vantagem desapareceu: era efeito de ter ajustado o modelo olhando aqueles casos.</p>
{tabela("Os sete experimentos, em uma linha cada.",
        ["", "Pergunta", "Resultado"],
        [["E1", "O código reproduz a replicação anterior?", f"{e['e1']['bate']} de {e['e1']['n']} casos iguais"],
         ["E2", "Dados reais mudam a resposta?", f"Com os mesmos 20 destinos, o 1º lugar mudou em {e['e2']['n_perfis'] - e['e2']['mesmo_1o']} de {e['e2']['n_perfis']} personas"],
         ["E3", "Quanto cada chave muda o ranking?", f"Os 8 ajustes juntos mudam o 1º lugar em {pc(100 - E3['ajustado (8 chaves)']['mesmo_1o_pct'])} dos perfis"],
         ["E4", "O que a incerteza faz?", f"Muda o 1º lugar em {pc(100 - e['e4']['mesmo_1o_pct'])} dos perfis, mas não pune sozinha o dado incerto"],
         ["E5", "O banco muda com o tempo?", f"Após duas correções de rubrica, {e['e5']['atributos_mudados']} valores mudaram e o 1º lugar se manteve em {pc(e['e5']['mesmo_1o_pct'])} dos perfis"],
         ["E6", "Avaliação às cegas (personas de desenvolvimento)", f"Ajustado − artigo = {sinal(E6_AJ_ART['dif_media'])} (p = {num(E6_AJ_ART['p_permutacao'], 3)})"],
         ["E6-V", "Avaliação às cegas (personas de validação)", f"Empate: {sinal(AJ_ART['dif_media'])} (p = {num(AJ_ART['p_permutacao'], 3)})"],
         ["E7", "Quanto custa a hierarquia?", f"{R_AJUSTADO} regras contra {mil(R_UNICO)}, com ordem quase igual (τ médio {num(e['e7']['tau_medio'])})"]])}
"""

s5 = f"""
<h2>5. Conclusões e limitações</h2>
<p>O método do artigo funciona com destinos reais: recomenda bem acima do acaso. Um banco de {B['destinos']} destinos
com fonte em cada valor é viável. Não há evidência, porém, de que as alterações do grupo melhorem a recomendação.</p>
<ul>
<li>{pc(100 * B['metodos']['estimado_llm'] / B['valores'])} dos valores são notas estimadas a partir de textos, com
confiança média de {num(B['conf']['estimado_llm'])};</li>
<li>a mesma família de modelos de linguagem que estimou as notas também julgou as recomendações, e pode repetir os
mesmos erros; ainda não houve avaliação com pessoas;</li>
<li>as personas são fictícias, 8 por teste;</li>
<li>as regras do artigo foram inferidas, e as conversões (por exemplo, 300 km até o aeroporto) são escolhas do grupo;</li>
<li>só {pc(100 * B['destinos'] / B['fila'])} da fila foi coletada.</li>
</ul>
"""

s6 = """
<h2>6. Onde está cada coisa</h2>
""" + tabela("Organização do repositório.", ["Pasta", "Conteúdo"], [
    ["<code>banco_vivo/</code>", "Os destinos (<code>destinos/</code>), a fila, os scripts de coleta e validação, o controle de qualidade, as fotografias datadas do banco (<code>snapshots/</code>) e o cache das fontes (<code>brutos/</code>). Contrato: <code>ESQUEMA.md</code>"],
    ["<code>modelo_fuzzy/</code>", "Motor Mamdani (<code>fuzzy.py</code>), modelo e chaves (<code>modelo.py</code>), leitura do banco (<code>banco.py</code>), experimentos E1–E7, testes e resultados"],
    ["<code>frontend/</code>", "Interface web: simulador com as chaves, painel dos experimentos e explorador do banco com mapa"],
    ["<code>relatorio/</code>", "Relatório completo (artigo, ABNT) e os geradores dos dois relatórios"],
    ["<code>apresentacao/</code>", "Slides da apresentação final (PDF)"],
    ["<code>prompts/</code>", "O prompt fixo usado na coleta"],
    ["<code>parte1/</code>, <code>parte2_versao_completa/</code>", "Entregas anteriores: o artigo, os slides e o protótipo M1–M4"],
]) + """
<pre>pip install numpy matplotlib
python frontend/servidor.py                       # interface em http://127.0.0.1:8000
python banco_vivo/scripts/validar.py              # valida o banco contra o ESQUEMA
python relatorio/gerar_resumo.py                  # gera este relatório
cd modelo_fuzzy
python testes/rodar_testes.py                     # testes do modelo
python experimentos.py                            # E1 a E7: CSVs, figuras e RESULTADOS.md</pre>
<p class="ref"><b>Referência.</b> KHAN, H. et al. Tourist spot recommendation system using fuzzy inference system. In:
INTERNATIONAL CONFERENCE ON NATURAL COMPUTATION, FUZZY SYSTEMS AND KNOWLEDGE DISCOVERY, 13., 2017, Guilin.
<b>Proceedings</b> [...]. Piscataway: IEEE, 2017. p. 1532-1539. (Cópia em <code>parte1/khan2017.pdf</code>.)</p>
"""

CSS = """
@page { size: A4; margin: 18mm 18mm 18mm 18mm;
        @bottom-right { content: counter(page) " / " counter(pages); font: 8.5pt 'Segoe UI', Arial; color: #7a8794; } }
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 10.3pt; line-height: 1.45; color: #1d2833; }
header { border-bottom: 3px solid #0b3d63; padding-bottom: 8px; margin-bottom: 12px; }
.disciplina { color: #2a7ab0; font-size: 9pt; text-transform: uppercase; letter-spacing: .04em; margin: 0; }
h1 { font-size: 19pt; color: #0b3d63; margin: 4px 0 6px; line-height: 1.2; }
.autores { margin: 0; color: #4a5866; font-size: 9.5pt; }
h2 { font-size: 13.5pt; color: #0b3d63; margin: 18px 0 6px; border-bottom: 1px solid #c9d6e2; padding-bottom: 2px;
     break-after: avoid; }
h3 { font-size: 11pt; color: #1e5a87; margin: 12px 0 4px; break-after: avoid; }
p { margin: 5px 0; text-align: justify; }
ul, ol { margin: 4px 0; padding-left: 20px; } li { margin: 2px 0; }
code { font-family: Consolas, monospace; font-size: 8.8pt; background: #eef3f7; padding: 0 3px; border-radius: 3px; }
pre { font-family: Consolas, monospace; font-size: 8.3pt; background: #f4f7fa; border: 1px solid #dbe4ec;
      padding: 7px 9px; border-radius: 4px; white-space: pre-wrap; word-break: break-all; break-inside: avoid; }
.caixa { background: #e8f1f8; border-left: 4px solid #2a7ab0; padding: 8px 12px; margin: 8px 0; text-align: justify; }
.kpis { display: flex; gap: 8px; margin: 10px 0 4px; }
.kpi { flex: 1; border: 1px solid #c9d6e2; border-radius: 6px; padding: 6px 8px; text-align: center; }
.kpi .v { font-size: 17pt; font-weight: 700; color: #0b3d63; }
.kpi .r { font-size: 8.3pt; color: #4a5866; line-height: 1.25; }
.bloco { margin: 9px 0; break-inside: avoid; }
.legenda { font-size: 8.8pt; color: #4a5866; font-weight: 600; margin: 3px 0; text-align: left; }
.fig { text-align: center; } .fig .legenda { text-align: center; }
.nota { font-size: 8.6pt; color: #5b6b7a; margin: 3px 0; }
table { border-collapse: collapse; width: 100%; font-size: 9pt; }
th { background: #0b3d63; color: #fff; text-align: left; padding: 4px 6px; font-weight: 600; }
td { padding: 3.5px 6px; border-bottom: 1px solid #dbe4ec; vertical-align: top; }
tbody tr:nth-child(even) td { background: #f6f9fb; }
.fluxo { display: flex; align-items: stretch; gap: 4px; margin: 8px 0; }
.passo { flex: 1; border: 1.2px solid #0b3d63; border-radius: 6px; background: #e8f1f8; padding: 5px 6px; text-align: center; }
.passo b { display: block; color: #0b3d63; font-size: 9.5pt; } .passo span { font-size: 8.4pt; color: #4a5866; }
.seta { align-self: center; color: #5b6b7a; font-size: 14pt; }
.ref { font-size: 9pt; margin-top: 12px; }
"""

corpo = cabecalho + s1 + s2 + s3 + s4 + s5 + s6
html = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<title>Relatório resumido — Recomendação turística fuzzy com banco vivo</title><style>{CSS}</style></head>
<body>{corpo}</body></html>"""
HTML.write_text(html, encoding="utf-8")

nav = next((n for n in NAVEGADORES if Path(n).exists()), None)
if nav is None:
    raise SystemExit(f"HTML gravado em {HTML}; nenhum navegador encontrado para gerar o PDF.")
subprocess.run([nav, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                f"--print-to-pdf={PDF}", HTML.as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(f"Gerado: {PDF}")
