"""Gera o relatório final da Parte 2, em formato de artigo científico (ABNT NBR 6022), como PDF.

Uso (de qualquer pasta):
    python relatorio/gerar_relatorio.py

Os números NÃO são digitados à mão: vêm de modelo_fuzzy/resultados/ (resumo.json e CSVs) e de banco_vivo/
(destinos, fila, qualidade, diários). Se o banco ou os resultados mudarem, rode `python experimentos.py` em
modelo_fuzzy/ e gere o relatório de novo. O script para com erro se uma conclusão escrita no texto deixar de
valer (por exemplo, se o E6-V deixar de ser empate), para o texto não ficar desatualizado em silêncio.

Ficam fixos no código (com a origem ao lado): os números do protótipo da primeira etapa (relatório de
parte2_versao_completa/), o número de decisões de método e de pessoas que coletaram.

Saída: relatorio/Relatorio_Parte2.html e relatorio/Relatorio_Parte2.pdf (Edge ou Chrome sem interface).
"""
import csv
import glob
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
HTML = AQUI / "Relatorio_Parte2.html"
PDF = AQUI / "Relatorio_Parte2.pdf"
ANO = 2026
AUTORES = ["Frederico José Poli Antunes", "Guilherme Pacheco Mendonça",
           "Luiz Henrique Gomes de Oliveira", "Maurício Pollis Davis"]
NAVEGADORES = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
               r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
               r"C:\Program Files\Google\Chrome\Application\chrome.exe"]

# ---- Constantes com origem fora dos resultados ----
DECISOES = 40          # decisões de método numeradas pelo grupo, de 1 a 40
DECISOES_ABERTAS = 17  # em aberto: 33–38 e 2, 3, 4b, 7, 8, 13, 15–17, 19 e 20
SESSOES_INICIAIS = 3   # coleta-01 a coleta-03, anteriores aos lotes
COLETORES = 2          # autores dos PRs de lote mesclados até 2026-12-01 (gh pr list)
LOTES = 22             # lotes de coleta mesclados até 2026-12-01 (06–19, 23, 25–27, 33, 38–40)
N_PRAIA, N_SERRA = 23, 29  # decisões 39 e 40 (migrar_praia_fluvial.py, migrar_serra_clima.py)
# Protótipo da primeira etapa (parte2_versao_completa/Trabalho_Logica_Nebulosa_Parte2.pdf, tabelas 8 e 9).
ABLACAO = [("M1 → M2", "Correção das entradas", 39, 54, "0,42"),
           ("M2 → M3", "Lógica das regras (não compensatória)", 56, 65, "0,50"),
           ("M3 → M4", "Hierarquia (729 → 54 regras)", 94, 93, "0,92"),
           ("M1 → M4", "Total", 32, 50, "0,36")]
PROBLEMA_EVITAVEL = [("M1", "58,7%", "24,3%"), ("M2", "26,3%", "13,0%"), ("M3", "11,0%", "9,3%"), ("M4", "7,7%", "9,7%")]


# ---- formatação pt-BR ----
def num(x, d=2):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def mil(x):
    return num(x, 0)


def pc(x, d=0):
    return num(x, d) + "%"


def sinal(x, d=2):
    return ("+" if x > 0 else "−" if x < 0 else "") + num(abs(x), d)


def pval(p):
    return "p = " + num(p, 3)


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
E3 = ler_csv(RES / "e3_efeito_chaves.csv")
E7 = ler_csv(RES / "e7_hierarquia.csv")
E3TOP = ler_csv(RES / "e3_top3_perfis_teste.csv")


def ler_avaliacao(pasta):
    p = RES / pasta
    med = ler_csv(p / "resumo_medias.csv")
    cmp_ = ler_csv(p / "resumo_comparacoes.csv")
    conc = ler_csv(p / "resumo_concordancia.csv")[0]
    chave = ler_csv(p / "chave.csv")
    notas = defaultdict(list)
    for arq in sorted(p.glob("notas_*.csv")):
        for x in ler_csv(arq):
            notas[(x["persona"], int(x["item"]))].append(x["nota_1a5"])
    for x in chave:
        n = notas[(x["persona"], int(x["item"]))]
        x["nota"] = sum(n) / len(n)
    return {"med": med, "cmp": cmp_, "conc": conc, "chave": chave, "juizes": len(list(p.glob("notas_*.csv")))}


E6 = ler_avaliacao("e6")
E6V = ler_avaliacao("e6_validacao")
E6V_ANTES = {"cmp": ler_csv(RES / "e6_validacao_banco434" / "resumo_comparacoes.csv")}
MEDIA = "média dos avaliadores"


def media(r, grupo):
    return next(x["nota_media"] for x in r["med"] if x["avaliador"] == MEDIA and x["grupo"] == grupo)


def comp(r, c, avaliador=MEDIA):
    return next(x for x in r["cmp"] if x["avaliador"] == avaliador and x["comparacao"] == c)


def estat_banco():
    arqs = sorted((BANCO / "destinos").glob("*.json"))
    metodos, confs, dominios = Counter(), defaultdict(list), set()
    valores = citacoes = 0
    ufs, tipos = set(), Counter()
    for a in arqs:
        d = json.loads(a.read_text(encoding="utf-8"))
        ufs.add(d["uf"])
        tipos[d["tipo_destino"]] += 1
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
    fila = ler_csv(BANCO / "fila.csv", sep=",")
    status = Counter(x["status"] for x in fila)
    lotes = LOTES
    reav = ler_csv(BANCO / "qualidade" / "reavaliacao.csv", sep=",")
    difs = [abs(float(x["diferenca"])) for x in reav if str(x["diferenca"]).strip() not in ("", "None")]
    alertas = ler_csv(BANCO / "qualidade" / "alertas.csv", sep=",")
    return {
        "destinos": len(arqs), "ufs": len(ufs), "regioes": tipos["regiao"], "valores": valores, "metodos": metodos,
        "conf": {k: sum(v) / len(v) for k, v in confs.items()}, "citacoes": citacoes, "dominios": len(dominios),
        "fila": len(fila), "status": status, "lotes": lotes,
        "reav_n": len(difs), "reav_media": sum(difs) / len(difs), "reav_ate1": 100 * sum(d <= 1 for d in difs) / len(difs),
        "alertas": len(alertas), "alertas_regra": Counter(x["regra"] for x in alertas),
    }


B = estat_banco()
NB = RESUMO["banco"]
PCT = {k: 100 * v / B["valores"] for k, v in B["metodos"].items()}

# ---- Conferências: se uma conclusão do texto deixar de valer, o texto precisa ser reescrito ----
_v_aa = comp(E6V, "ajustado − artigo")
assert _v_aa["p_permutacao"] > 0.2, "O E6-V deixou de ser empate: reescreva as seções 8.7, 9 e 10."
assert comp(E6V, "ajustado − sorteado")["p_permutacao"] < 0.05 and comp(E6V, "artigo − sorteado")["p_permutacao"] < 0.05, \
    "As variantes deixaram de superar o sorteio no E6-V: reescreva as seções 8.7 e 10."
assert comp(E6, "ajustado − artigo")["dif_media"] > _v_aa["dif_media"], "O E6 deixou de ser maior que o E6-V."
assert RESUMO["e1"]["bate"] == RESUMO["e1"]["n"], "O E1 deixou de reproduzir o M1."
assert RESUMO["e4"]["corr"] <= 0, "A correlação do E4 ficou positiva: reescreva a seção 8.4."
# Erros citados na seção 8.7: as notas do banco e as notas baixas dos juízes.
NOTAS_ERROS = [
    ["MG-sao-thome-das-letras", "tipo.cidade", 6], ["RJ-vassouras", "tipo.cidade", 9],
    ["MG-governador-valadares", "atividade.radical", 10], ["CE-fortim", "atividade.radical", 8],
    ["SP-mogi-das-cruzes", "tipo.cidade", 7], ["SP-mogi-das-cruzes", "tipo.serra", 7],
    ["SP-jundiai", "tipo.cidade", 6], ["SP-jundiai", "tipo.serra", 6],
    ["SC-balneario-camboriu", "tipo.praia", 9], ["SC-balneario-camboriu", "atividade.mergulho", 2],
]
for _id, _at, _v in NOTAS_ERROS:
    _a = json.loads((BANCO / "destinos" / f"{_id}.json").read_text(encoding="utf-8"))["atributos"]
    assert _a[_at]["valor"] == _v, f"Seção 8.7: {_id} {_at} era {_v} e agora é {_a[_at]['valor']}."
_RUINS = [x for x in E6V["chave"] if x["ajustado"] == "sim" and x["nota"] <= 2]
for _p, _d in [("Ana Clara", "São Thomé das Letras"), ("Diego", "Governador Valadares"), ("Diego", "Fortim"),
               ("Edson", "Mogi das Cruzes"),
               ("Edson", "Jundiaí"), ("Renata", "Balneário Camboriú")]:
    assert any(x["persona"] == _p and x["destino"] == _d for x in _RUINS), f"Seção 8.7: {_d} ({_p}) não é mais erro."

# ---- Personas ----
PERSONAS_V = json.loads((RAIZ / "modelo_fuzzy" / "dados" / "personas_validacao.json").read_text(encoding="utf-8"))["personas"]
PERSONAS_A = json.loads((RAIZ / "modelo_fuzzy" / "dados" / "perfis_teste.json").read_text(encoding="utf-8"))["personas"]
NOME_TIPO = {"praia": "praia", "serra": "serra", "natureza": "natureza", "cidade": "cidade"}
NOME_ATIV = {"trilha": "trilha", "mergulho": "mergulho", "barco": "barco", "radical": "radical", "noturna": "noturna"}
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def resumo_persona(p):
    t = " + ".join(NOME_TIPO[x] for x in p["tipos"])
    a = (", " + ", ".join(NOME_ATIV[x] for x in p["atividades"])) if p["atividades"] else ""
    return (f"{t}{a}; {p['estilo']}; {p['pessoas']} pess., {p['dias']} dias, {MESES[p['mes'] - 1]}; "
            f"R$ {mil(p['orcamento'])}")


def por_persona(r):
    linhas = []
    for nome in dict.fromkeys(x["persona"] for x in r["chave"]):
        itens = [x for x in r["chave"] if x["persona"] == nome]
        g = {k: [x["nota"] for x in itens if x[k] == "sim"] for k in ("ajustado", "artigo", "sorteado")}
        m = {k: sum(v) / len(v) for k, v in g.items()}
        um = next(x for x in itens if x["posicao_ajustado"] == 1)
        ua = min(itens, key=lambda x: x["posicao_artigo"])
        linhas.append({"persona": nome, **m, "1aj": um, "1ar": ua})
    return linhas


PV = por_persona(E6V)


# ---- HTML ----
CSS = """
@page { size: A4; margin: 30mm 20mm 20mm 30mm;
        @top-right { content: counter(page); font-family: "Times New Roman", serif; font-size: 10pt; color: #000;
                     vertical-align: bottom; padding-bottom: 8mm; } }
@page :first { @top-right { content: none; } }
html { background: #fff; }
body { font-family: "Times New Roman", Times, serif; font-size: 12pt; line-height: 1.5; color: #000; margin: 0; }
p { text-align: justify; margin: 0 0 6pt; text-indent: 1.25cm; }
p.sem { text-indent: 0; }
h1 { font-size: 12pt; font-weight: bold; text-transform: uppercase; margin: 18pt 0 6pt; break-after: avoid; }
h2 { font-size: 12pt; font-weight: bold; margin: 12pt 0 6pt; break-after: avoid; }
h3 { font-size: 12pt; font-weight: normal; font-style: italic; margin: 10pt 0 4pt; break-after: avoid; }
.titulo { text-align: center; font-weight: bold; font-size: 14pt; text-transform: uppercase; line-height: 1.3; margin: 0 0 4pt; }
.subtitulo { text-align: center; font-size: 12pt; line-height: 1.3; margin: 0 0 6pt; }
.titulo-en { text-align: center; font-size: 12pt; font-style: italic; line-height: 1.3; margin: 0 0 14pt; }
.autores { text-align: right; line-height: 1.3; margin: 0 0 4pt; }
.afiliacao { font-size: 10pt; line-height: 1.2; text-align: justify; border-top: 0.6px solid #000; padding-top: 3pt;
             margin: 8pt 0 14pt; width: 60%; }
.resumo { line-height: 1.0; margin: 0 0 10pt; }
.resumo p { text-indent: 0; margin: 0 0 6pt; }
.resumo .rotulo { font-weight: bold; text-transform: uppercase; text-align: center; margin: 6pt 0; text-indent: 0; }
.legenda { font-size: 10pt; text-align: center; margin: 10pt 0 3pt; line-height: 1.2; break-after: avoid; }
.fonte { font-size: 10pt; text-align: left; margin: 3pt 0 10pt; line-height: 1.2; }
.nota { font-size: 10pt; text-align: justify; margin: 0 0 10pt; line-height: 1.2; text-indent: 0; }
figure { margin: 0; break-inside: avoid; }
figure img, figure svg { display: block; margin: 0 auto; max-width: 100%; }
.bloco { break-inside: avoid; }
table { border-collapse: collapse; margin: 0 auto; font-size: 10pt; line-height: 1.25; width: 100%; }
th, td { padding: 2pt 6pt; text-align: left; vertical-align: top; }
td:first-child { white-space: nowrap; }
thead th { border-top: 1.2px solid #000; border-bottom: 0.8px solid #000; font-weight: bold; }
tbody tr:last-child td { border-bottom: 1.2px solid #000; }
td.n, th.n { text-align: right; white-space: nowrap; }
.eq { display: flex; justify-content: space-between; align-items: center; margin: 6pt 0 8pt 1.25cm; text-indent: 0; }
.eq .c { flex: 1; text-align: center; font-style: italic; }
.eq .r { width: 1.2cm; text-align: right; }
ul, ol { margin: 2pt 0 8pt 1.25cm; padding: 0 0 0 0.5cm; text-align: justify; }
li { margin: 1pt 0; }
.ref p { text-indent: 0; text-align: left; margin-bottom: 12pt; line-height: 1.0; }
.quebra { break-before: page; }
code { font-family: "Consolas", "Courier New", monospace; font-size: 10pt; }
"""

_fig = 0
_tab = 0
_eq = 0


def figura(conteudo, titulo, fonte="Elaborado pelos autores (2026)."):
    global _fig
    _fig += 1
    return (f'<figure class="bloco"><div class="legenda">Figura {_fig} – {titulo}</div>{conteudo}'
            f'<div class="fonte">Fonte: {fonte}</div></figure>')


def imagem(arq, largura="100%"):
    return f'<img src="{(FIG / arq).as_uri()}" style="width:{largura}">'


def tabela(titulo, cab, linhas, num_cols=(), fonte="Elaborado pelos autores (2026).", nota=""):
    global _tab
    _tab += 1
    th = "".join(f'<th class="{"n" if i in num_cols else ""}">{c}</th>' for i, c in enumerate(cab))
    trs = "".join("<tr>" + "".join(f'<td class="{"n" if i in num_cols else ""}">{c}</td>' for i, c in enumerate(l))
                  + "</tr>" for l in linhas)
    nota_html = f'<div class="nota">{nota}</div>' if nota else ""
    return (f'<div class="bloco"><div class="legenda">Tabela {_tab} – {titulo}</div>'
            f'<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>'
            f'<div class="fonte">Fonte: {fonte}</div>{nota_html}</div>')


def eq(texto):
    global _eq
    _eq += 1
    return f'<div class="eq"><span class="c">{texto}</span><span class="r">({_eq})</span></div>'


def prox(tipo):
    """Número que a próxima figura/tabela/equação vai receber (para citar no texto antes dela)."""
    return {"fig": _fig, "tab": _tab, "eq": _eq}[tipo] + 1


# ---- Diagrama da hierarquia (SVG em preto e branco) ----
def svg_hierarquia():
    def caixa(x, y, w, h, t1, t2, forte=False):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{"#eee" if forte else "#fff"}" stroke="#000" '
                f'stroke-width="1"/><text x="{x + w / 2}" y="{y + h / 2 - 3}" text-anchor="middle" font-size="12" '
                f'font-weight="bold">{t1}</text><text x="{x + w / 2}" y="{y + h / 2 + 12}" text-anchor="middle" '
                f'font-size="10.5" font-style="italic">{t2}</text>')

    def seta(x1, y1, x2, y2):
        return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000" stroke-width="1" marker-end="url(#m)"/>'

    entradas = [("tipo", 0), ("beleza", 1), ("clima", 2), ("orçamento", 4), ("infraestrutura", 5),
                ("segurança", 7), ("passeio", 8)]
    s = ['<svg viewBox="0 0 600 330" width="560" font-family="Times New Roman, serif">',
         '<defs><marker id="m" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto">'
         '<path d="M0,0 L7,3 L0,6 z" fill="#000"/></marker></defs>']
    for nome, i in entradas:
        y = 18 + i * 34
        s.append(f'<text x="92" y="{y + 4}" text-anchor="end" font-size="12">{nome}</text>')
    grupos = [("Atratividade", "27 regras (9 sem clima)", 1, [0, 1, 2]),
              ("Viabilidade", "9 regras", 4.5, [4, 5]),
              ("Bem-estar", "15 regras", 7.5, [7, 8])]
    for nome, sub, c, idx in grupos:
        yc = 18 + c * 34
        s.append(caixa(170, yc - 26, 160, 52, nome, sub))
        for i in idx:
            s.append(seta(98, 18 + i * 34, 168, yc))
        s.append(seta(330, yc, 418, 165))
        s.append(f'<text x="350" y="{yc - 6 if c < 4 else yc + 14 if c > 5 else yc - 6}" font-size="10">0 a 10</text>')
    s.append(caixa(420, 135, 120, 60, "Final", "27 regras", forte=True))
    s.append(seta(540, 165, 588, 165))
    s.append('<text x="480" y="215" text-anchor="middle" font-size="10.5">score de 0 a 20</text>')
    s.append('<text x="480" y="232" text-anchor="middle" font-size="10.5">+ 2 regras de veto</text>')
    s.append('<text x="300" y="322" text-anchor="middle" font-size="11">Total: 27 + 9 + 15 + 27 = 78 regras '
             '(+ 2 de veto = 80), contra 3.645 (+ 2) num sistema único com as mesmas 7 entradas</text>')
    s.append("</svg>")
    return "".join(s)


# ===================================================================================================
# Texto
# ===================================================================================================
aa_v, as_v, rs_v = comp(E6V, "ajustado − artigo"), comp(E6V, "ajustado − sorteado"), comp(E6V, "artigo − sorteado")
aa_a, as_a, rs_a = comp(E6, "ajustado − artigo"), comp(E6, "ajustado − sorteado"), comp(E6, "artigo − sorteado")
aa_antes = comp(E6V_ANTES, "ajustado − artigo")
e7u, e7h = E7[0], E7[1]
razao_regras = e7u["n_regras"] / e7h["n_regras"]
folga_media = (as_v["dif_media"] + rs_v["dif_media"]) / 2
cov = 100 * B["destinos"] / B["fila"]

cabecalho = f"""
<div class="titulo">Recomendação turística com lógica fuzzy e um banco vivo de destinos brasileiros</div>
<div class="subtitulo">replicação de Khan et al. (2017), coleta de dados assistida por modelo de linguagem e avaliação às cegas</div>
<div class="titulo-en">Fuzzy tourist recommendation with a living database of Brazilian destinations:
replicating Khan et al. (2017), LLM-assisted data collection and blind evaluation</div>
<div class="autores">{'<br>'.join(AUTORES)}</div>
<div class="afiliacao">Graduandos. Trabalho apresentado à disciplina de Lógica Nebulosa como segunda parte da avaliação,
que consiste no desenvolvimento de um protótipo que aplica lógica fuzzy a partir do artigo estudado na primeira parte.
Dezembro de {ANO}.</div>
"""

resumo = f"""
<div class="resumo">
<p class="rotulo">Resumo</p>
<p>Este artigo relata a segunda parte do trabalho da disciplina de Lógica Nebulosa, que partiu do sistema de recomendação
turística de Khan et al. (2017), baseado em inferência de Mamdani com seis entradas e 1.215 regras que não foram
publicadas. Numa primeira etapa, o sistema foi reimplementado com regras inferidas pela soma dos pesos dos termos, as suas
equações de entrada foram corrigidas e foi proposta uma versão hierárquica, mas os testes usavam 20 destinos com notas
inventadas. Na segunda etapa, construiu-se um banco vivo de {mil(B['destinos'])} destinos brasileiros, em {B['ufs']}
unidades da federação, coletado por sessões de um modelo de linguagem (LLM) que seguem um esquema normativo: cada um dos
{mil(B['valores'])} valores registra o método, a fonte, a evidência e um grau de confiança. O modelo recebeu oito
alterações independentes, entre elas a fuzzificação não singleton guiada pela confiança do dado, regras de veto e uma
hierarquia de {int(e7h['n_regras'])} regras, e foi avaliado em sete experimentos. A hierarquia preserva a ordem do sistema
único equivalente (τ = {num(RESUMO['e7']['tau_medio'])}) com cerca de {round(razao_regras)} vezes menos regras. Numa
avaliação às cegas feita por dois juízes LLM, com oito personas de validação registradas antes do teste, as duas variantes
ficaram cerca de {num(folga_media, 1)} ponto (escala de 1 a 5) acima de destinos sorteados, mas empataram entre si
({sinal(aa_v['dif_media'])}; {pval(aa_v['p_permutacao'])}); o ganho de {sinal(aa_a['dif_media'])} visto nas personas
usadas no ajuste era viés de ajuste. Conclui-se que o método funciona com dados reais e que a coleta assistida por LLM é
viável quando cada valor é rastreável, mas não há evidência de que as alterações melhorem a recomendação.</p>
<p><b>Palavras-chave:</b> lógica fuzzy; inferência de Mamdani; sistemas de recomendação; fuzzificação não singleton;
modelos de linguagem.</p>
<p class="rotulo">Abstract</p>
<p>This paper reports the second part of a Fuzzy Logic course project based on the tourist recommendation system of Khan
et al. (2017), a Mamdani inference system with six inputs and 1,215 unpublished rules. In a first stage the system was
reimplemented with rules inferred from the sum of term weights, its input equations were corrected and a hierarchical
version was proposed, but the tests relied on 20 destinations with made-up scores. In the second stage a living database
of {mil(B['destinos']).replace('.', ',')} Brazilian destinations in {B['ufs']} states was built by large language model
(LLM) sessions that follow a normative schema: each of the {mil(B['valores']).replace('.', ',')} values records its method,
source, evidence and a confidence degree. The model received eight independent changes, including non-singleton
fuzzification driven by data confidence, veto rules and a {int(e7h['n_regras'])}-rule hierarchy, and was evaluated in seven
experiments. The hierarchy keeps the ranking of the equivalent flat system (τ = {num(RESUMO['e7']['tau_medio']).replace(',', '.')})
with about {round(razao_regras)} times fewer rules. In a blind evaluation by two LLM judges with eight pre-registered
validation personas, both variants scored about {num(folga_media, 1).replace(',', '.')} points (1–5 scale) above randomly
drawn destinations, but tied with each other ({sinal(aa_v['dif_media']).replace(',', '.')}; p =
{num(aa_v['p_permutacao'], 3).replace(',', '.')}); the {sinal(aa_a['dif_media']).replace(',', '.')} gain seen on the tuning
personas was tuning bias. The method works with real data and LLM-assisted collection is feasible when every value is
traceable, but there is no evidence that the changes improve recommendations.</p>
<p><b>Keywords:</b> fuzzy logic; Mamdani inference; recommender systems; non-singleton fuzzification; language models.</p>
</div>
"""

s1 = f"""
<h1>1 Introdução</h1>
<p>Na primeira parte deste trabalho foi apresentado o artigo de Khan et al. (2017), que propõe um sistema de inferência
fuzzy para recomendar destinos turísticos. O sistema compara o que o viajante pede (tipo de lugar, beleza, segurança,
orçamento, infraestrutura e tipo de passeio) com o que cada destino oferece, e devolve uma pontuação de 0 a 20. Os autores
o testaram com destinos do Sul da Ásia, mas não publicaram a base de 1.215 regras nem os dados completos dos destinos.</p>
<p>A segunda parte, relatada aqui, tinha como tarefa desenvolver um protótipo que aplicasse lógica fuzzy a partir do artigo.
Ela foi feita em duas etapas. Na primeira, o grupo reimplementou o sistema, inferiu as regras a partir do texto, corrigiu
falhas das equações de entrada e propôs uma versão hierárquica com poucas regras. O resultado era tecnicamente consistente,
mas tinha uma fraqueza evidente: os 20 destinos brasileiros usados nos testes tinham notas inventadas pelo próprio grupo,
de modo que nada se podia dizer sobre a qualidade das recomendações. Por sugestão do professor, a segunda etapa trocou
esses dados por um <i>banco vivo</i> de destinos reais, coletado com a ajuda de um modelo de linguagem (LLM), e manteve o
modelo do artigo com poucas alterações, cada uma com uma chave liga/desliga.</p>
<p>A pergunta que orienta a segunda etapa é: <b>o método de Khan et al. (2017) funciona com destinos de verdade?</b> Dela
decorrem os objetivos específicos:</p>
<ol>
<li>montar um banco de destinos brasileiros em que cada valor tenha fonte, data, método e grau de confiança;</li>
<li>adaptar o modelo do artigo para ler esse banco, inclusive a incerteza dos dados, mantendo a replicação como variante
de referência;</li>
<li>medir quanto cada alteração do grupo muda a recomendação;</li>
<li>avaliar, às cegas e sem viés de ajuste, se as recomendações são boas e se as alterações as melhoram.</li>
</ol>
<p>As contribuições são de três tipos. Do lado dos dados, um processo reprodutível de coleta assistida por LLM, organizado
para várias pessoas trabalharem em paralelo, com controle de qualidade automático. Do lado do modelo, o uso da confiança de
cada dado como largura de um número fuzzy de entrada (fuzzificação não singleton), regras de veto e uma hierarquia legível.
Do lado da avaliação, um protocolo cego com um conjunto de validação registrado antes do teste, que separa o ganho real do
ganho aparente obtido ao ajustar o modelo aos mesmos casos em que ele é medido.</p>
<p>O texto está organizado assim: a Seção 2 resume os conceitos usados; a Seção 3 descreve o sistema de referência; a
Seção 4 resume a primeira etapa; a Seção 5 descreve o banco vivo; a Seção 6, o modelo final; a Seção 7, o desenho
experimental; a Seção 8, os resultados; a Seção 9 discute o que eles sustentam e as limitações; e a Seção 10 conclui.</p>
"""

s2 = f"""
<h1>2 Fundamentação teórica</h1>
<h2>2.1 Conjuntos fuzzy e variáveis linguísticas</h2>
<p>Um conjunto fuzzy <i>A</i> sobre um universo <i>X</i> é definido por uma função de pertinência
μ<sub><i>A</i></sub>: <i>X</i> → [0, 1], que dá a cada elemento um grau de pertinência (ZADEH, 1965). Uma variável
linguística associa termos como “baixa”, “moderada” e “alta” a conjuntos fuzzy sobre uma grandeza numérica. Neste trabalho
são usadas funções triangulares tri(<i>a</i>, <i>b</i>, <i>c</i>), trapezoidais trap(<i>a</i>, <i>b</i>, <i>c</i>,
<i>d</i>) e gaussianas, como no artigo de referência.</p>
<h2>2.2 Inferência de Mamdani</h2>
<p>No modelo de Mamdani (MAMDANI; ASSILIAN, 1975), cada regra tem a forma “SE <i>x</i><sub>1</sub> é
<i>A</i><sub>1</sub> E … E <i>x</i><sub><i>n</i></sub> é <i>A</i><sub><i>n</i></sub> ENTÃO <i>y</i> é <i>B</i>”. A força
de disparo da regra é o mínimo dos graus do antecedente; o conjunto de saída de cada regra é truncado nessa força; os
conjuntos truncados são agregados pelo máximo; e o valor final é obtido pelo centróide, na Equação {prox('eq')}.</p>
{eq('y* = ∫ y · μ<sub>agr</sub>(y) dy  /  ∫ μ<sub>agr</sub>(y) dy')}
<h2>2.3 Fuzzificação singleton e não singleton</h2>
<p>Na fuzzificação singleton, usada pelo artigo, a entrada é um número exato <i>x</i>′, e o grau do termo <i>T</i> é
simplesmente μ<sub><i>T</i></sub>(<i>x</i>′). Na fuzzificação não singleton (MOUZOURIS; MENDEL, 1997), a própria entrada é
um número fuzzy <i>X</i>′, que representa a imprecisão da medida, e o grau do termo passa a ser o supremo da interseção,
na Equação {prox('eq')}. Quanto mais larga a entrada, mais termos vizinhos ela “toca”, e mais regras disparam.</p>
{eq('μ<sub>T</sub>(X′) = sup<sub>x</sub> min( μ<sub>X′</sub>(x), μ<sub>T</sub>(x) )')}
<h2>2.4 Explosão de regras e sistemas hierárquicos</h2>
<p>Um sistema com <i>k</i> entradas e <i>m</i> termos por entrada tem, com a base completa, <i>m</i><sup><i>k</i></sup>
regras, número que cresce exponencialmente com <i>k</i>. Sistemas fuzzy hierárquicos (RAJU; ZHOU; KISNER, 1991) dividem o
problema em subsistemas de poucas entradas, cujas saídas alimentam um subsistema seguinte, e o total de regras passa a
crescer de forma aproximadamente linear. O preço é que só ficam representadas as interações entre variáveis do mesmo
subsistema, e cada saída intermediária defuzzificada descarta parte da informação.</p>
<h2>2.5 Agregação compensatória e veto</h2>
<p>Numa agregação compensatória, como a média ponderada, um desempenho muito bom num critério compensa um desempenho ruim
em outro. Numa agregação não compensatória, um critério não atendido limita o resultado, independentemente dos demais.
Em recomendação, a diferença é concreta: um destino muito bonito e seguro, mas sem praia, não deveria ser recomendado a
quem pediu praia. Uma forma de expressar isso em Mamdani é uma regra de veto, cujo antecedente é o critério não atendido e
cujo consequente é o termo mais baixo da saída.</p>
<h2>2.6 Modelos de linguagem como fonte e como avaliador</h2>
<p>Modelos de linguagem de grande porte (LLMs) conseguem ler textos da web e resumi-los em notas segundo uma rubrica, o que
os torna candidatos a coletar atributos qualitativos de destinos turísticos. Também são usados como juízes de respostas de
outros sistemas, com concordância razoável com avaliadores humanos em alguns domínios, mas com vieses conhecidos (ZHENG et
al., 2023). Os dois usos aparecem neste trabalho, e o risco de que fonte e juiz compartilhem o mesmo viés é discutido na
Seção 9.</p>
"""

s3 = f"""
<h1>3 O sistema de referência</h1>
<p>O sistema de Khan et al. (2017) guarda, para cada destino, notas de atributos e custos, e pede ao usuário os tipos de
lugar desejados (até dois), as notas mínimas de beleza, segurança, acomodação e transporte, as atividades, o orçamento, o
número de pessoas e de dias, o estilo de gasto e o tipo de passeio. Para cada destino, essas informações são combinadas em
seis entradas de um sistema de Mamdani, cuja saída “score” vai de 0 a 20 e é defuzzificada pelo centróide. A Tabela
{prox('tab')} resume as entradas.</p>
{tabela("Entradas do sistema de referência", ["Entrada", "Equação publicada", "Termos (pesos)"], [
    ["Tipo de lugar", "10 − <i>s</i> (um tipo) ou 20 − (<i>s</i><sub>1</sub> + <i>s</i><sub>2</sub>) (dois tipos)", "3, trapezoidais (1 a 3)"],
    ["Beleza", "|pedido − nota do destino|", "3, trapezoidais (1 a 3)"],
    ["Segurança", "|pedido − nota do destino|", "5, gaussianas (1 a 5)"],
    ["Orçamento", "orçamento − custo estimado, em US$ (universo de −500 a 500)", "3, triangulares (1 a 3)"],
    ["Infraestrutura", "|(acom. + transp. + 10·<i>k</i>) pedidos − (acom. + transp. + Σ notas das <i>k</i> atividades)|", "3, trapezoidais (1 a 3)"],
    ["Tipo de passeio", "nota do destino para o perfil (sozinho, casal, família, amigos)", "3, trapezoidais (1 a 3)"],
])}
<p>O artigo informa que cada termo tem um peso (de 1 a 3, ou de 1 a 5 na segurança), que a soma máxima dos pesos é 20 e que
foram geradas regras “para todos os casos possíveis”, isto é, 3 × 3 × 5 × 3 × 3 × 3 = 1.215 regras. As regras, porém,
não são publicadas. A Tabela {prox('tab')} separa o que vem do artigo do que precisou ser inferido, distinção mantida em
todo o trabalho.</p>
{tabela("Origem dos componentes do modelo de referência", ["Componente", "Origem"], [
    ["Variáveis, equações de entrada e universos", "Publicado"],
    ["Funções de pertinência", "Publicado; parâmetros ausentes estimados das figuras (ex.: σ = 0,7 nas gaussianas)"],
    ["Pesos dos termos e saída de 0 a 20", "Publicado"],
    ["Consequente das 1.215 regras", "<b>Inferido</b>: soma dos pesos do antecedente, dividida em 5 faixas iguais"],
])}
<p>Com a hipótese adotada, o consequente de uma regra depende só da soma <i>s</i> dos pesos do seu antecedente, que vai de
6 a 20: o termo de saída é o de índice arredonda(4 · (<i>s</i> − 6)/14), de Muito Baixo (0) a Muito Alto (4). O artigo
tem ainda uma contradição interna: o destino Bandarban aparece com exatamente a mesma entrada nos dois experimentos
publicados e recebe 11,54 num e 9,47 no outro, o que nenhum sistema determinístico produz. A Figura {prox('fig')} mostra as
funções de pertinência usadas.</p>
{figura(imagem("f1_pertinencias.png"), "Funções de pertinência das entradas e da saída (o clima é alteração do grupo)")}
"""

s4 = f"""
<h1>4 Primeira etapa: o protótipo com destinos de exemplo</h1>
<p>A primeira etapa, entregue em novembro de {ANO}, implementou em Python um motor de Mamdani próprio (sem bibliotecas de
lógica fuzzy, para deixar cada passo verificável) e quatro modelos, comparados num estudo de ablação em que cada passo muda
uma só coisa:</p>
<ul>
<li><b>M1</b>, a replicação, com as regras inferidas descritas na Seção 3. Para testar a hipótese, foram avaliados os
3.876 mapeamentos monótonos possíveis entre as somas de pesos e os cinco termos de saída; nenhum reproduziu os valores
publicados melhor que as faixas iguais;</li>
<li><b>M2</b>, com as equações de entrada corrigidas: beleza e segurança deixaram de punir o destino que supera o pedido
(com |pedido − oferta|, um destino de segurança 10 valia menos que um de segurança 6 para quem pede 6); o orçamento passou a
ser a folga relativa (orçamento − custo)/orçamento; e o tipo composto deixou de sair do universo da variável;</li>
<li><b>M3</b>, um sistema plano de 3<sup>6</sup> = 729 regras com lógica não compensatória;</li>
<li><b>M4</b>, a versão hierárquica de M3, com três subsistemas de duas entradas e uma etapa final: 54 regras.</li>
</ul>
<p>Com 300 perfis sorteados e os 20 destinos de exemplo, a hierarquia mudou pouco a ordem (Tabela {prox('tab')}); as
maiores mudanças vieram das correções de entrada e da lógica das regras. A lógica de soma de pesos produzia muitos empates
no primeiro lugar (58,7% dos perfis no M1, contra 7,7% no M4).</p>
{tabela("Ablação da primeira etapa: concordância entre modelos consecutivos (300 perfis, 20 destinos)",
        ["Transição", "Mudança isolada", "Mesmo 1º", "Top-3 comum", "τ médio"],
        [[a, b, f"{c}%", f"{d}%", e] for a, b, c, d, e in ABLACAO], num_cols=(2, 3, 4),
        fonte="Relatório da primeira etapa (parte2_versao_completa/), elaborado pelos autores (2026).")}
<p>O limite dessa etapa estava nos dados. As notas dos 20 destinos foram atribuídas pelo grupo e as preferências dos perfis
de teste eram inventadas, de modo que os experimentos mediam quanto os modelos <i>diferiam</i>, mas não se algum deles
recomendava <i>bem</i>. A segunda etapa ataca exatamente esse ponto. Dela, três ideias foram aproveitadas como chaves do
modelo final (a correção “pelo menos”, a folga relativa do orçamento e a hierarquia); a lógica não compensatória do M3/M4,
que trocava as regras do artigo por regras do grupo, foi abandonada em favor de manter as regras do artigo e acrescentar
vetos explícitos.</p>
"""

met_rot = {"estimado_llm": "Nota estimada pelo LLM a partir de textos (rubrica)",
           "medido_api": "Medido por script em API aberta", "pesquisa_web": "Preço lido na web",
           "derivado": "Calculado por regra fixa a partir de outros valores", "oficial": "Dado oficial (IBGE, Ipea, MTur)"}
linhas_met = [[f"<code>{k}</code>", met_rot[k], mil(B['metodos'][k]), pc(PCT[k], 1), num(B['conf'][k])]
              for k in sorted(B["metodos"], key=lambda k: -B["metodos"][k])]

s5 = f"""
<h1>5 O banco vivo de destinos</h1>
<h2>5.1 Desenho: o contrato entre a coleta e o modelo</h2>
<p>O banco vivo é uma pasta de arquivos JSON, um por destino, num repositório Git. O formato é fixado por um documento
normativo (<code>banco_vivo/ESQUEMA.md</code>), que funciona como contrato entre quem coleta e quem modela: a coleta escreve
nesse formato, o modelo lê nesse formato, e mudanças só acontecem por decisão do grupo, registrada com data e motivo. Cada
destino tem um identificador <code>UF-slug</code> (por exemplo, <code>SC-florianopolis</code>), pode ser um município ou
uma região turística ({B['regioes']} casos, como a Chapada Diamantina e os Lençóis Maranhenses) e guarda um catálogo fixo de
atributos. O ponto central é o registro de cada atributo, que não é só um número:</p>
<ul>
<li><b>valor</b> e <b>unidade</b> (nota de 0 a 10, contagem, km, R$ por pessoa por dia, lista de 12 meses);</li>
<li><b>método</b>: <code>oficial</code>, <code>medido_api</code>, <code>pesquisa_web</code>, <code>estimado_llm</code> ou
<code>derivado</code>;</li>
<li><b>confiança</b>, de 0 a 1, por faixas definidas: 0,9–1,0 para dado oficial ou medido sem ambiguidade; 0,6–0,8 para
duas ou mais fontes consistentes; 0,3–0,5 para uma única fonte ou julgamento a partir de descrições. Abaixo de 0,3 o valor
não é registrado: fica <code>null</code>, com o motivo;</li>
<li><b>fontes</b> (URL, título e data de acesso) e <b>evidência</b>: um trecho curto da fonte ou a descrição do cálculo.</li>
</ul>
<p>A regra mais importante do esquema é que um valor ausente nunca é inventado: ou há fonte, ou o registro fica nulo com o
motivo. É isso que permite ao modelo tratar a falta de dado de forma explícita (Seção 6.2).</p>

<h2>5.2 Atributos e rubricas</h2>
<p>Os atributos cobrem as seis entradas do artigo e o clima. Os que têm fonte objetiva são medidos: população (IBGE),
chuva e temperatura médias mensais de 2015 a 2024 (Open-Meteo), contagem de hospedagens e restaurantes dentro do limite
municipal (OpenStreetMap), distância ao aeroporto com voos regulares mais próximo (ANAC) e taxa de homicídios por 100 mil
habitantes, em média de três anos (Ipeadata e IBGE). Os qualitativos são notas de 0 a 10 dadas pelo LLM com rubricas
escritas, que ancoram a escala com exemplos. A rubrica de presença (R1), usada nos tipos e nas atividades, diz: 10 = é o
principal atrativo e é abundante; 7 = presente e relevante; 4 = existe, mas é secundário ou distante; 1 = quase
inexistente; 0 = ausente. Há rubricas análogas para beleza (R2, ancorada em reconhecimento internacional, nacional,
regional ou local), segurança percebida pelo turista (R3), qualidade da hospedagem (R4), facilidade de acesso (R5) e
adequação a cada tipo de passeio (R6). Cada nota estimada precisa citar na evidência o fato que a justifica.</p>
<p>Os custos são diárias por pessoa, em três estilos (econômico, moderado e luxo) e duas temporadas (baixa e alta),
compostas por hospedagem dividida por duas pessoas mais alimentação, e um preço de passeio pago separado. A pesquisa
registra só preços <i>observados</i>; o que falta é completado por um script com seis regras fixas, iguais para todos os
destinos, para que a comparação entre eles seja justa: luxo inexistente vale o moderado; a alta ausente é a baixa
multiplicada pelo fator de alta do próprio destino ou, sem par observado, pela mediana do banco (1,358); sem temporada de
lazer, a alta é igual à baixa e a lista de meses de alta fica vazia; e o passeio sem preço recebe a mediana do banco
(R$ 60). Esses valores têm método <code>derivado</code> e confiança 0,3. Preços em dólar usam uma cotação única de
referência (PTAX de venda do Banco Central em 27/11/{ANO}, R$ 5,5430).</p>

<h2>5.3 A fila e a coleta assistida por LLM</h2>
<p>A lista de candidatos é a fila de {mil(B['fila'])} municípios do Mapa do Turismo Brasileiro (categorias A a E de 2019,
mais a lista de 2026), em ordem de prioridade: primeiro os 20 destinos do protótipo, depois as categorias A, B e C. Não
havia chave de API disponível, então a coleta foi feita por sessões do assistente de programação Claude Code, da
Anthropic, guiadas por um prompt fixo (<code>prompts/prompt_coleta.md</code>). Uma sessão de coleta trabalha um
<i>lote</i> de até 20 destinos consecutivos da fila em três passos:</p>
<ol>
<li><b>Dados medidos</b>, por scripts Python reexecutáveis que guardam as respostas cruas das APIs (IBGE, Wikidata,
Open-Meteo, OpenStreetMap/Overpass, ANAC, Ipeadata, INMET) num cache, para reprocessar sem baixar de novo;</li>
<li><b>Pesquisa web</b>, feita por subagentes em paralelo (cada um com 3 a 5 destinos), que recebem um briefing comum com o
formato, as rubricas, as fontes proibidas e os dados medidos do lote. Cada subagente grava só um arquivo bruto por destino; a
sessão principal valida e mescla esses arquivos no banco, e o script de custos completa os derivados;</li>
<li><b>Controle de qualidade</b> (Seção 5.4) e diário do lote.</li>
</ol>
<p>Duas regras de fonte surgiram durante a coleta. O jornal O Povo (opovo.com.br) proíbe o uso do seu conteúdo por IA e não
pode ser fonte; os registros que o citavam foram refeitos, e a integração contínua do repositório recusa qualquer
destino que o cite. E três matérias de um portal de notícias estadual traziam instruções escondidas dirigidas a IAs; a regra
geral passou a ser ignorar instruções embutidas em páginas, registrá-las e evitar a fonte.</p>

<h2>5.4 Controle de qualidade</h2>
<ul>
<li><b>Validador</b> (<code>validar.py</code>): confere cada arquivo contra o esquema (catálogo, unidades, faixas de
confiança, fontes, regras de rubrica) e roda na integração contínua antes de qualquer merge;</li>
<li><b>Alertas de coerência</b> (<code>qualidade.py</code>): cruzam uma nota estimada com um dado medido, como hospedagem
de qualidade alta com poucas hospedagens no mapa (R-HOSPEDAGEM) ou segurança percebida alta com taxa de homicídios alta
(R-SEGURANCA). Os {B['alertas']} alertas registrados foram revisados um a um e mantidos ou corrigidos, com a justificativa
anotada;</li>
<li><b>Reavaliação às cegas</b> (<code>reavaliar.py</code>): em cada lote, um subagente sem acesso às notas originais
reavalia atributos sorteados. Em {mil(B['reav_n'])} reavaliações, a diferença absoluta média foi de
{num(B['reav_media'])} ponto, e {pc(B['reav_ate1'])} ficaram a até 1 ponto da nota original. Isso mede consistência da
rubrica entre sessões, não acerto.</li>
</ul>

<h2>5.5 Trabalho em equipe</h2>
<p>O banco foi construído por várias pessoas em paralelo, cada uma com a sua sessão de LLM, num repositório no GitHub. As
regras de coordenação estão no <code>CONTRIBUTING.md</code>: cada lote é uma <i>issue</i> reservada por quem a atribui a si,
trabalhada num ramo próprio e entregue por <i>pull request</i>; cada lote escreve só os arquivos dos seus destinos e o seu
diário; arquivos compartilhados (a fila, os alertas) só mudam por script; e a integração contínua roda o validador, a
conferência da fila, a checagem de fontes proibidas e os testes do modelo. Foram {SESSOES_INICIAIS} sessões iniciais e
{B['lotes']} lotes, feitos por {COLETORES} integrantes. As dúvidas de método viraram {DECISOES} decisões numeradas,
das quais {DECISOES_ABERTAS} seguem abertas para discussão.</p>

<h2>5.6 O banco se corrige</h2>
<p>Duas decisões de rubrica nasceram de erros vistos na avaliação do modelo (Seção 8.7). O destino Barra do Garças (MT)
aparecia no top-5 de quem pedia praia (por causa das praias do rio Araguaia) e em primeiro lugar para quem pedia serra no
inverno (pelos paredões da Serra Azul, com o mês mais frio a 24,3 °C). As rubricas foram precisadas: <code>tipo.praia</code>
mede praia de mar, e só praia de rio, lago ou represa vale no máximo 4, com a nota antiga guardada num atributo extra
({N_PRAIA} destinos migrados); e <code>tipo.serra</code> exige relevo <i>e</i> clima de montanha, com teto 4 quando a
temperatura média do mês mais frio é de 20 °C ou mais ({N_SERRA} destinos migrados). O limite climático de Köppen para clima
tropical é 18 °C (PEEL; FINLAYSON; MCMAHON, 2007); usou-se 20 °C porque a temperatura do banco é a da sede municipal, e
serras clássicas aparecem com 18,3 a 19,8 °C. As migrações foram feitas por script, e o validador passou a conferir as
duas regras. O banco guarda cópias datadas (<i>snapshots</i>), o que permite medir o efeito dessas mudanças (E5).</p>

<h2>5.7 O banco em números</h2>
<p>Em 1º de dezembro de {ANO}, o banco tinha {mil(B['destinos'])} destinos em {B['ufs']} unidades da federação
({pc(cov)} da fila), com {mil(B['valores'])} valores preenchidos, {mil(B['citacoes'])} citações de fonte e
{mil(B['dominios'])} sites distintos. A Tabela {prox('tab')} mostra a origem dos valores. Mais da metade são notas
estimadas pelo LLM, com confiança média perto de 0,4; os valores medidos ficam perto de 0,8 a 0,9.</p>
{tabela("Valores do banco vivo por método", ["Método", "Significado", "Valores", "%", "Confiança média"], linhas_met,
        num_cols=(2, 3, 4), fonte=f"Elaborado pelos autores ({ANO}), a partir de banco_vivo/destinos/.",
        nota="Não inclui atributos extras nem valores nulos.")}
"""

s6 = f"""
<h1>6 O modelo fuzzy final</h1>
<p>O modelo (pasta <code>modelo_fuzzy/</code>) parte da replicação do artigo e acrescenta oito alterações, cada uma com uma
chave liga/desliga. Com todas desligadas, tem-se a variante <b>artigo</b>, um sistema único com as seis entradas e as 1.215
regras inferidas; com todas ligadas, a variante <b>ajustado</b>. Assim, cada alteração pode ser medida sozinha.</p>

<h2>6.1 Do banco às entradas</h2>
<p>O banco é convertido para a escala do artigo. Tipos, beleza, atividades e passeio entram como estão. A acomodação é a
média, ponderada pela confiança, da nota R4 e de 10·log<sub>10</sub>(1 + <i>h</i>)/log<sub>10</sub>(1001), em que
<i>h</i> é o número de hospedagens no mapa (1.000 ou mais valem 10). O transporte combina a nota R5 com
10·(1 − <i>d</i>/300), em que <i>d</i> é a distância ao aeroporto em km. A segurança combina a nota R3 com
10 − <i>t</i>/10, em que <i>t</i> é a taxa de homicídios por 100 mil habitantes. O custo é a diária do estilo e da
temporada, mais o passeio, vezes os dias e as pessoas; a temporada é alta se o mês da viagem está na lista de meses de alta.
A confiança de uma entrada derivada é a média das confianças usadas. Essas conversões são escolhas do grupo, documentadas no
README do modelo.</p>

<h2>6.2 Dados ausentes</h2>
<p>Um atributo nulo recebe a mediana do banco com <b>confiança 0</b>, e o destino é marcado como incompleto. Com a chave de
incerteza ligada, isso vira o número fuzzy mais largo possível, isto é, o modelo “sabe” que não sabe. Um destino com mais de
dois atributos imputados sai dos rankings: hoje, {NB['n_validos']} destinos entram e {NB['n_excluidos']} ficam de fora, quase
todos por falta de preço de hospedagem. Empates de score são resolvidos pela maior confiança média e, depois, pela ordem
alfabética.</p>

<h2>6.3 As oito alterações</h2>
{tabela("As chaves do modelo (variante artigo: todas desligadas; ajustado: todas ligadas)", ["Chave", "O que muda", "No artigo"], [
    ["<code>pelo_menos</code>", "beleza, segurança e infraestrutura usam max(0, pedido − oferta): superar o pedido não tira pontos", "|pedido − oferta|"],
    ["<code>orcamento_pct</code>", "folga relativa (orçamento − custo)/orçamento, universo de −0,5 a 0,5", "orçamento − custo em US$"],
    ["<code>tipo_min</code>", "tipo composto = 10 − min(<i>s</i><sub>1</sub>, <i>s</i><sub>2</sub>): o E fuzzy; um tipo ausente não é compensado pelo outro", "20 − (<i>s</i><sub>1</sub> + <i>s</i><sub>2</sub>), que passa de 10"],
    ["<code>tipo_veto</code>", "regra de veto: destino sem o tipo pedido (déficit de 7 a 10) vai para Muito Baixo", "a soma dos pesos compensa o tipo errado"],
    ["<code>luxo_veto</code>", "para quem pede luxo, destino sem oferta de luxo vai para Muito Baixo", "luxo inexistente vira luxo barato"],
    ["<code>clima</code>", "nova entrada clip(10 − chuva do mês/30, 0, 10), com termos Ruim, Regular e Bom", "não existe"],
    ["<code>incerteza</code>", "a confiança do dado vira a largura do número fuzzy de entrada", "entrada singleton"],
    ["<code>hierarquia</code>", "3 subsistemas e uma etapa final (78 regras, mais 2 de veto)", "sistema único"],
])}
<p>As três primeiras vêm da primeira etapa ou corrigem a escala das equações. Os vetos e a revisão de <code>tipo_min</code>
foram motivados por erros vistos na avaliação com as personas de ajuste (Seção 8.7); o clima e a incerteza aproveitam o
que o banco vivo passou a oferecer.</p>

<h2>6.4 Incerteza como fuzzificação não singleton</h2>
<p>Uma entrada de valor <i>v</i> e confiança <i>c</i> vira o número fuzzy triangular (<i>v</i> − <i>w</i>, <i>v</i>,
<i>v</i> + <i>w</i>), com largura proporcional à falta de confiança (Equação {prox('eq')}), em que |<i>U</i>| é a largura
do universo da variável. O grau em cada termo é dado pela Equação 2, calculada na grade do universo.</p>
{eq('w = 0,3 · |U| · (1 − c)')}
<p>Nas escalas de 0 a 10, uma nota medida com <i>c</i> = 0,9 vira uma faixa de ±0,3, enquanto uma nota estimada com
<i>c</i> = 0,4 vira uma faixa de ±1,8; com <i>c</i> = 1, <i>w</i> = 0 e volta-se ao caso singleton do artigo (há teste
automático para isso). É aqui que a lógica fuzzy encontra o banco vivo: o modelo não trata um palpite como certeza.</p>

<h2>6.5 Regras de veto</h2>
<p>Com a lógica inferida, o consequente é a soma dos pesos, que é compensatória: beleza e segurança altas compensam um tipo
de lugar errado. A chave <code>tipo_veto</code> acrescenta “E tipo NÃO é BaixaSim” ao antecedente de todas as regras, com o
complemento 1 − μ, e uma regra nova: “SE tipo é BaixaSim ENTÃO score é Muito Baixo”. A chave <code>luxo_veto</code> faz o
mesmo com a oferta de luxo, que vale 0 quando a diária de luxo não é maior que a moderada e, nos outros casos, a nota R4,
com o termo SemLuxo = trap(0, 0, 6, 8). As duas condições de veto são combinadas pelo OU fuzzy (máximo). Um destino vetado
recebe score próximo de 4, o centróide do termo Muito Baixo.</p>

<h2>6.6 Hierarquia</h2>
<p>A Figura {prox('fig')} mostra a hierarquia. A lógica é a do artigo: as pertinências são as mesmas e o consequente
continua vindo da soma dos pesos, que pode ser feita por partes. Na primeira etapa, cada subsistema divide a soma em três
faixas e produz uma saída de 0 a 10 (Baixa, Média, Alta). Na etapa final, cada grupo entra com peso igual ao nível (1, 2,
3) vezes o peso máximo que o grupo somava no artigo dividido por 3, o que preserva o peso maior que o artigo dá à segurança.
A incerteza só vale na primeira etapa, porque os valores intermediários são números comuns.</p>
{figura(svg_hierarquia(), "Arquitetura hierárquica do modelo ajustado")}

<h2>6.7 Convolução max-min</h2>
<p>Como o consequente depende só da soma dos pesos, a maior força de disparo para cada soma pode ser montada variável por
variável, sem percorrer todas as combinações. Sendo <i>F</i><sub><i>j</i></sub>(<i>s</i>) a maior força de disparo entre
as combinações das <i>j</i> primeiras variáveis cuja soma de pesos é <i>s</i>, e μ<sub><i>j</i>,<i>t</i></sub> o grau da
variável <i>j</i> no termo de peso <i>p</i><sub><i>t</i></sub>, vale a Equação {prox('eq')}.</p>
{eq('F<sub>j</sub>(s + p<sub>t</sub>) = max<sub>s, t</sub> min( F<sub>j−1</sub>(s), μ<sub>j,t</sub> )')}
<p>O resultado é idêntico ao da enumeração explícita das regras, o que é verificado por testes automáticos com graus
aleatórios e com o modelo inteiro. Na prática, isso torna o sistema único de 3.645 regras tão rápido quanto o hierárquico
(Seção 8.6), e o ganho da hierarquia passa a ser só de legibilidade.</p>

<h2>6.8 Implementação</h2>
<p>O código usa Python com numpy (HARRIS et al., 2020) e matplotlib (HUNTER, 2007). O motor de Mamdani
(<code>fuzzy.py</code>) é próprio, com universos discretizados; <code>modelo.py</code> define as variáveis, as chaves e os
dois sistemas; <code>banco.py</code> lê o banco e faz as conversões; e <code>experimentos.py</code> roda os experimentos e
gera as tabelas, as figuras e o resumo em linguagem simples. Uma suíte de testes sem dependências externas roda na
integração contínua. Há também um simulador web (<code>frontend/</code>), em que se escolhe uma persona ou se monta um
perfil e se vê o ranking e o detalhamento das entradas de cada destino.</p>
"""

e3_linhas = [[f"<code>{x['variante']}</code>" if x['variante'] != "ajustado (8 chaves)" else "ajustado (8 chaves)",
              mil(x['n_regras']), pc(x['mesmo_1o_pct']), pc(x['top3_pct']), num(x['tau_medio'])] for x in E3]

s7 = f"""
<h1>7 Desenho experimental</h1>
<h2>7.1 Perfis</h2>
<ul>
<li><b>8 personas de ajuste</b> (<code>dados/perfis_teste.json</code>): viajantes fictícios com nome, idade, profissão,
história, personalidade, o que evitam e as preferências que o modelo lê. Juntas, cobrem os 4 tipos de lugar, os 3 estilos,
os 4 tipos de passeio e as 5 atividades. Os erros vistos nelas motivaram as correções das Seções 5.6 e 6.5;</li>
<li><b>8 personas de validação</b> (<code>dados/personas_validacao.json</code>), com o mesmo formato, gravadas num
<i>commit</i> próprio <b>antes</b> de o modelo rodar com elas e nunca usadas para ajustar nada (Apêndice A);</li>
<li><b>100 perfis sorteados</b>, com semente fixa: 1 ou 2 tipos, notas pedidas de 3 a 10, até 2 atividades, 2 a 10 dias,
1 a 5 pessoas, mês, estilo e passeio uniformes e orçamento de R$ 100 a R$ 1.200 por pessoa por dia.</li>
</ul>
<h2>7.2 Experimentos</h2>
{tabela("Experimentos", ["", "Pergunta", "Como"], [
    ["E1", "O código replica o modelo da primeira etapa?", "variante artigo nos 8 casos publicados no artigo"],
    ["E2", "Dados reais mudam a resposta?", "20 destinos do protótipo: notas inventadas × banco vivo"],
    ["E3", "Quanto cada alteração muda o ranking?", "cada chave sozinha contra a variante artigo; 108 perfis"],
    ["E4", "O que a incerteza faz?", "ajustado com e sem a chave <code>incerteza</code>"],
    ["E5", "O ranking é estável quando o banco muda?", "os dois snapshots mais recentes do banco"],
    ["E6", "As recomendações são boas? (ajuste)", "avaliação às cegas com as 8 personas de ajuste"],
    ["E6-V", "As recomendações são boas? (validação)", "o mesmo, com as 8 personas de validação"],
    ["E7", "Quanto custa a hierarquia?", "ajustado com a hierarquia desligada × ligada; mesmos perfis do E3"],
])}
<p>Nas comparações de ranking, usam-se a fração de perfis com o mesmo primeiro lugar, a fração média do top-3 em comum e o
τ-b de Kendall médio entre as ordenações (KENDALL, 1938; 1945). O E3 mede quanto uma alteração <i>muda</i> o ranking, não se
ela o <i>melhora</i>: não há gabarito. Quem responde à segunda pergunta é a avaliação às cegas.</p>
<h2>7.3 Avaliação às cegas (E6 e E6-V)</h2>
<p>Para cada persona, monta-se uma lista com o top-5 da variante ajustada, o top-5 da variante artigo e 5 destinos sorteados
fora dos dois (a linha de base); um destino presente nos dois tops aparece uma vez, e a ordem é embaralhada. O avaliador lê
só a descrição da persona e o nome e a UF de cada destino, sem scores, sem os dados do banco e sem saber de que grupo cada
item veio, e dá uma nota de 1 a 5 a cada um, com um comentário e quanto conhece o destino. As notas são então ligadas a
uma chave guardada à parte.</p>
<p>Os avaliadores foram {E6V['juizes']} LLMs (Claude Sonnet e Claude Haiku), cada um num subagente que lê só o arquivo de
fichas; não é uma avaliação humana. As análises são: a nota média de cada grupo; as diferenças ajustado − sorteado,
artigo − sorteado e ajustado − artigo, calculadas por persona, com um teste de permutação exato por troca de sinal entre as
8 personas (GOOD, 2005), cujo menor p possível é 1/128 ≈ 0,008; o τ-b entre a posição no ranking e a nota; e a concordância
entre juízes pelo κ ponderado quadrático (COHEN, 1968).</p>
<p>A separação entre E6 e E6-V é o cuidado metodológico central. Como as correções das Seções 5.6 e 6.5 foram feitas
olhando os erros das personas de ajuste, medir a melhora nessas mesmas personas superestima o ganho, do mesmo modo que medir
um classificador no conjunto de treino. Só o E6-V responde, sem esse viés, se o ajustado supera o artigo.</p>
"""

e1 = RESUMO["e1"]
e1_linhas = [[str(x["experimento"]), x["local"], num(x["score_artigo"]), num(x["nosso"])] for x in e1["linhas"]]
e2 = RESUMO["e2"]
e4 = RESUMO["e4"]
e5 = RESUMO["e5"]
e7 = RESUMO["e7"]
top_e2 = "; ".join(f"{x['destino']}, {x['atributo']}: {num(x['manual'], 1)} → {num(x['vivo'], 1)}" for x in e2["top_notas"][:4])
med_e2 = "; ".join(f"{a} {num(v, 1)}" for a, v in e2["media_atr_notas"][:3])

def linha_aval(r, rot):
    def cel(c):
        x = comp(r, c)
        return f"{sinal(x['dif_media'])} ({int(x['personas_a_favor'])}/8; {num(x['p_permutacao'], 3)})"
    return [rot, num(media(r, "top-5 do ajustado")), num(media(r, "top-5 do artigo")), num(media(r, "sorteados")),
            cel("ajustado − sorteado"), cel("artigo − sorteado"), cel("ajustado − artigo")]

pv_linhas = [[x["persona"], f"{x['1aj']['destino']} ({num(x['1aj']['nota'], 1)})", f"{x['1ar']['destino']} ({num(x['1ar']['nota'], 1)})",
              num(x["ajustado"]), num(x["artigo"]), num(x["sorteado"])] for x in PV]
diego = next(x for x in PV if x["persona"] == "Diego")
e3_n = RESUMO["e3"]["n_perfis"]

s8 = f"""
<h1>8 Resultados</h1>
<p>Os resultados abaixo usam o banco de 1º de dezembro de {ANO}: {NB['n_validos']} destinos nos rankings
({NB['n_incompletos']} com algum dado imputado) e {NB['n_excluidos']} excluídos.</p>
<h2>8.1 Replicação (E1)</h2>
<p>Com as mesmas entradas publicadas, a variante artigo reproduz o M1 da primeira etapa em {e1['bate']} de {e1['n']} casos,
com tolerância de 0,05 (Tabela {prox('tab')}). Isso testa o código, não o artigo: contra os scores publicados, o erro
quadrático médio é de {num(e1['rmse_artigo'])} pontos, cerca de 11% da escala, e a concordância da ordem é de
τ-b = {num(e1['ordem']['1'][0])} no experimento 1 e {num(e1['ordem']['2'][0])} no experimento 2. O modelo inferido produz
muitos valores redondos (12, 14, 16), porque, com entradas inteiras, as regras mais fortes disparam com força 1 e o
centróide cai sempre nos mesmos pontos. Bandarban recebe 14,00 nos dois experimentos; a contradição do artigo não foi
corrigida.</p>
{tabela("Scores publicados por Khan et al. (2017) e obtidos pela variante artigo", ["Exp.", "Destino", "Artigo", "Nosso"],
        e1_linhas, num_cols=(2, 3))}

<h2>8.2 Dados reais mudam a resposta (E2)</h2>
<p>Com o mesmo modelo (ajustado, sem clima), os mesmos 20 destinos e as 8 personas de ajuste, trocar as notas inventadas
pelas do banco vivo mantém o mesmo primeiro lugar em só {e2['mesmo_1o']} de {e2['n_perfis']} perfis (top-3 em comum
{pc(e2['top3_pct'])}; τ médio {num(e2['tau_medio'])}). As maiores diferenças médias por atributo, em pontos de 0 a 10, foram
{med_e2}. Os maiores desvios individuais foram {top_e2}. Os custos mudaram ainda mais: a diária econômica de baixa
temporada diferiu, em média, {pc(e2['media_atr_custos'][0][1])}. A conclusão é que a primeira etapa, embora coerente,
recomendava sobre dados que não correspondiam aos destinos.</p>

<h2>8.3 Efeito de cada alteração (E3)</h2>
<p>A Tabela {prox('tab')} e a Figura {prox('fig')} mostram o efeito de ligar cada chave sozinha, sobre {e3_n} perfis e
{NB['n_validos']} destinos. Nenhuma alteração isolada deixa o ranking intacto; as que mais mudam o primeiro lugar são a
hierarquia, a incerteza, o clima e a correção “pelo menos”. Todas juntas mudam o primeiro lugar em
{pc(100 - E3[-1]['mesmo_1o_pct'])} dos perfis. Com os vetos, os destinos vetados empatam no score 4, o que aumenta os
empates e faz o τ comparar também a ordem desse bloco; o primeiro lugar e o top-3 são as medidas mais limpas.</p>
{tabela("Efeito de cada chave ligada sozinha, contra a variante artigo", ["Variante", "Regras", "Mesmo 1º", "Top-3 comum", "τ médio"],
        e3_linhas, num_cols=(1, 2, 3, 4))}
{figura(imagem("f4_e3_chaves.png"), "Efeito de cada chave sobre o primeiro lugar e sobre o τ de Kendall")}

<h2>8.4 Incerteza (E4)</h2>
<p>Ligar a incerteza com as outras sete chaves ligadas mantém o primeiro lugar em {pc(e4['mesmo_1o_pct'])} dos perfis
(τ médio {num(e4['tau_medio'])}); o score muda, em média, {num(e4['dscore_abs'])} ponto. O efeito principal é puxar os
scores para o meio da escala: um dado incerto vira um número fuzzy largo, que toca termos vizinhos, mais regras disparam e o
centróide se aproxima de 10 (variação média de {sinal(e4['dscore_medio'])}). Esperava-se também que a incerteza punisse mais
os destinos de baixa confiança, mas isso <b>não</b> apareceu: a correlação entre a confiança média do destino e a variação do
score foi de {num(e4['corr'])}. A incerteza, sozinha, não funciona como penalidade por dado ruim.</p>

<h2>8.5 Estabilidade do banco (E5)</h2>
<p>Entre os snapshots {e5['antes']} e {e5['depois']}, que diferem pelas decisões de rubrica da Seção 5.6, mudaram
{e5['atributos_mudados']} valores nos {e5['comuns']} destinos comuns, e o primeiro lugar se manteve em
{pc(e5['mesmo_1o_pct'])} dos perfis (top-3 {pc(e5['top3_pct'])}; τ {num(e5['tau_medio'])}). A correção mexe pouco no
conjunto, mas tira os erros visíveis dos perfis que pedem praia ou serra.</p>

<h2>8.6 Custo da hierarquia (E7)</h2>
{tabela("Sistema único × hierárquico (variante ajustada)", ["Sistema", "Regras", "ms/destino (enumerando)", "ms/destino (convolução)"], [
    [x["sistema"], mil(x["n_regras"]), num(x["ms_por_destino_enumerando"]), num(x["ms_por_destino_convolucao"])] for x in E7],
    num_cols=(1, 2, 3))}
<p>A hierarquia reduz as regras de {mil(e7u['n_regras'])} para {mil(e7h['n_regras'])} e mantém o primeiro lugar em
{pc(e7['mesmo_1o_pct'])} dos perfis (top-3 {pc(e7['top3_pct'])}; τ médio {num(e7['tau_medio'])}). Os scores diferem em
média {num(e7['dif_media'])} ponto. É preciso cuidado com o τ e a correlação: {pc(e7['pct_vetado'])} dos pares
destino-perfil caem no veto, com score 4 nos dois sistemas, e esses empates inflam as duas medidas; sem eles, a correlação
dos scores é {num(e7['corr_sem_veto'])}. Quanto ao tempo, um motor que percorre todas as regras gasta
{num(e7u['ms_por_destino_enumerando'])} ms por destino no sistema único, mas com a convolução max-min o sistema único fica
tão rápido quanto o hierárquico. O ganho da hierarquia é, portanto, de legibilidade ({mil(e7h['n_regras'])} regras que dá
para ler e explicar), e o custo é perder as interações entre grupos, como “segurança baixa E orçamento folgado”.</p>

<h2>8.7 Avaliação às cegas (E6 e E6-V)</h2>
<p>A Tabela {prox('tab')} resume as duas avaliações, com a média dos dois juízes. As diferenças trazem a média por persona,
quantas das 8 personas foram a favor e o p do teste de permutação.</p>
{tabela("Avaliação às cegas: nota média (1 a 5) e diferenças por persona", ["Conjunto", "Top-5 ajustado", "Top-5 artigo", "Sorteados", "ajustado − sorteado", "artigo − sorteado", "ajustado − artigo"],
        [linha_aval(E6, "E6 (ajuste)"), linha_aval(E6V, "E6-V (validação)")], num_cols=(1, 2, 3),
        fonte=f"Elaborado pelos autores ({ANO}), a partir de modelo_fuzzy/resultados/e6 e e6_validacao.",
        nota="Nas diferenças: média por persona (personas a favor/8; p do teste de permutação exato). Juízes: Claude Sonnet e Claude Haiku.")}
<p>Três resultados se destacam. Primeiro, as duas variantes ficam bem acima do sorteio nos dois conjuntos: no E6-V,
{sinal(as_v['dif_media'])} (ajustado) e {sinal(rs_v['dif_media'])} (artigo), com p ≤ {num(max(as_v['p_permutacao'], rs_v['p_permutacao']), 3)}.
O método do artigo, com regras inferidas, recomenda destinos coerentes com o pedido quando recebe dados reais.
Segundo, nas personas de ajuste o ajustado vence o artigo por {sinal(aa_a['dif_media'])} ({int(aa_a['personas_a_favor'])}/8;
{pval(aa_a['p_permutacao'])}), mas nas personas de validação a diferença cai para {sinal(aa_v['dif_media'])}
({int(aa_v['personas_a_favor'])}/8; {pval(aa_v['p_permutacao'])}): é um empate. Com o banco anterior, de 434 destinos, o E6-V
também tinha empatado ({sinal(aa_antes['dif_media'])}; {pval(aa_antes['p_permutacao'])}). O ganho do E6 era viés de ajuste.
Terceiro, os juízes concordam bastante entre si (κ quadrático {num(E6V['conc']['kappa_quadratico'])}, nota igual em
{pc(E6V['conc']['iguais_pct'])} dos itens e diferença de até 1 ponto em {pc(E6V['conc']['ate_1_ponto_pct'])}), mas
concordância não é acerto.</p>
{figura(imagem("f8_e6v_validacao.png", "88%"), "Nota média por grupo no E6-V, por juiz")}
<p>A Tabela {prox('tab')} mostra o resultado de cada persona de validação. Os erros do ajustado revelam uma limitação de
representação, e não de inferência: o modelo não lê o pedido, só compara notas gerais. Para quem quer “museu, café e
livraria a pé” (Ana Clara), o pedido vira só <code>tipo.cidade</code>, e São Thomé das Letras (cidade 6, pelo centro
histórico) sai em primeiro. Para quem quer rafting e tirolesa (Diego), “radical” mede qualquer aventura: Governador
Valadares tem nota 10 pelo voo livre, e Fortim tem 8 pelo kitesurf; para essa persona, o ajustado ({num(diego['ajustado'])})
não superou nem os sorteados ({num(diego['sorteado'])}). “Cidade histórica de serra” (Edson) vira cidade e serra, e Mogi das
Cruzes (7 e 7) e Jundiaí (6 e 6) entram no top-5. E “mar transparente” (Renata) não existe no catálogo: Balneário Camboriú
tem praia 9, que compensa mergulho 2. Esses erros <b>não</b> foram corrigidos de propósito: ajustar o modelo olhando para as
personas de validação as transformaria em personas de ajuste.</p>
{tabela("E6-V por persona: 1º lugar de cada variante (nota média dos juízes) e nota média de cada grupo",
        ["Persona", "1º do ajustado", "1º do artigo", "Ajustado", "Artigo", "Sorteados"], pv_linhas, num_cols=(3, 4, 5),
        fonte=f"Elaborado pelos autores ({ANO}), a partir de modelo_fuzzy/resultados/e6_validacao.")}
"""

s9 = f"""
<h1>9 Discussão</h1>
<h2>9.1 O que os resultados sustentam</h2>
<p>É possível afirmar que o método de Khan et al. (2017), com a base de regras inferida, funciona com destinos reais: as
duas variantes ficam cerca de {num(folga_media, 1)} ponto acima de destinos sorteados, numa escala de 1 a 5, em personas que
não participaram de nenhum ajuste. Também é possível afirmar que um LLM consegue montar um banco grande e rastreável, com
{mil(B['destinos'])} destinos e a fonte de cada valor, desde que a coleta siga um contrato explícito, com rubricas, faixas
de confiança, proibição de inventar valores e validação automática. E as alterações corrigem erros concretos e verificáveis
(a praia de rio no topo de quem pede praia, o destino sem hotel de luxo no topo de quem pede luxo).</p>
<p>Não é possível afirmar que o modelo ajustado recomenda melhor que o do artigo: no conjunto de validação, deu empate,
em duas rodadas com bancos de tamanhos diferentes. O ganho aparente nas personas de ajuste é a lição metodológica mais
importante do trabalho: cada correção resolvia um erro real, mas o efeito líquido sobre casos novos foi nulo, porque os
erros que sobram são de outra natureza (Seção 8.7). Também não é possível afirmar que um juiz LLM equivale a um avaliador
humano, nem que as notas estimadas pelo LLM estão certas: a reavaliação às cegas mede a consistência da rubrica, não o
acerto.</p>
<h2>9.2 A lógica fuzzy diante de dados reais</h2>
<p>Três observações dizem respeito à lógica fuzzy em si. A primeira é que a regra inferida, por somar pesos, é
compensatória, e isso aparece com dados reais: sem os vetos, beleza e segurança altas levavam ao topo destinos que não
tinham o tipo pedido. A segunda é que a fuzzificação não singleton é um caminho natural para levar a confiança dos dados ao
modelo, mas o seu efeito dominante, com o centróide, é aproximar os scores do meio da escala, e não punir o dado incerto; um
uso mais eficaz exigiria, por exemplo, que a incerteza alargasse também a saída ou entrasse como critério de desempate. A
terceira é que, com a convolução max-min, o argumento de desempenho para a hierarquia desaparece, e o que sobra é a
legibilidade, paga com a perda das interações entre grupos.</p>
<h2>9.3 Limitações</h2>
<ul>
<li><b>Fonte e juiz da mesma família.</b> O mesmo tipo de modelo deu as notas do banco e julgou as recomendações; os dois
podem compartilhar o mesmo viés, o que inflaria a concordância entre recomendação e nota;</li>
<li><b>Dados estimados.</b> {pc(PCT['estimado_llm'])} dos valores são notas estimadas pelo LLM, com confiança média de
{num(B['conf']['estimado_llm'])};</li>
<li><b>Personas fictícias e poucas.</b> São 8 por conjunto, e o menor p possível é 0,008; diferenças pequenas não seriam
detectadas;</li>
<li><b>Cobertura.</b> Só {pc(cov)} da fila foi coletada, e {NB['n_excluidos']} destinos ficaram fora por falta de preço;</li>
<li><b>Regras inferidas.</b> A replicação reproduz o nosso modelo anterior, não os números publicados;</li>
<li><b>Escolhas do grupo.</b> As conversões do banco para as entradas (o logaritmo das hospedagens, os 300 km do
aeroporto, a divisão da taxa de homicídios por 10) e o agrupamento da hierarquia não foram validados externamente;</li>
<li><b>Catálogo de atributos.</b> Pedidos como “museu”, “a pé”, “histórica” ou “mar transparente” não têm atributo
correspondente, e o modelo os aproxima por notas gerais.</li>
</ul>
"""

s10 = f"""
<h1>10 Considerações finais</h1>
<p>Este trabalho levou o sistema de recomendação turística de Khan et al. (2017) de um conjunto de 20 destinos com notas
inventadas para um banco vivo de {mil(B['destinos'])} destinos brasileiros, em que cada valor tem método, fonte, evidência
e confiança. A replicação foi mantida como variante de referência, e as alterações do grupo foram implementadas como chaves
independentes, o que permitiu medir cada uma. A confiança dos dados foi levada ao modelo pela fuzzificação não singleton,
os problemas de compensação foram tratados com regras de veto, e a base de regras foi reduzida de 3.645 para 78 (mais 2 de
veto) com pouca mudança na ordem.</p>
<p>A resposta à pergunta inicial é positiva: o método funciona com destinos de verdade, bem acima do acaso. A resposta
sobre as melhorias é negativa, e foi obtida justamente porque o desenho experimental separou personas de ajuste e de
validação: o ganho visto ao corrigir erros nas mesmas personas não se repetiu em personas novas. O banco vivo também se
mostrou capaz de se corrigir, com decisões de rubrica motivadas por erros do modelo, migradas por script e conferidas pelo
validador.</p>
<p>Como trabalhos futuros, propõem-se: (i) uma avaliação com pessoas reais, que elimina o viés de juiz e fonte da mesma
família; (ii) um conjunto novo de personas de validação a cada rodada de ajustes; (iii) atributos para os pedidos que o
catálogo não cobre (patrimônio histórico, vida cultural, transparência da água); (iv) o uso da incerteza também na saída ou
no desempate; (v) a recomendação para grupos, agregando as preferências dos membros com operadores OWA (YAGER, 1988); e (vi)
a continuidade da coleta, que hoje cobre {pc(cov)} da fila.</p>
<p class="sem"><b>Disponibilidade:</b> o código, o banco, os scripts de coleta, os resultados e este relatório estão no
repositório do grupo no GitHub (Freddieij/LogicaNebulosa). O relatório é gerado por
<code>relatorio/gerar_relatorio.py</code> a partir dos resultados, sem números digitados à mão.</p>
"""

refs = """
<section class="ref">
<h1>Referências</h1>
<p>COHEN, J. Weighted kappa: nominal scale agreement provision for scaled disagreement or partial credit. <b>Psychological
Bulletin</b>, v. 70, n. 4, p. 213-220, 1968.</p>
<p>GOOD, P. I. <b>Permutation, parametric and bootstrap tests of hypotheses</b>. 3. ed. New York: Springer, 2005.</p>
<p>HARRIS, C. R. et al. Array programming with NumPy. <b>Nature</b>, v. 585, p. 357-362, 2020.</p>
<p>HUNTER, J. D. Matplotlib: a 2D graphics environment. <b>Computing in Science &amp; Engineering</b>, v. 9, n. 3,
p. 90-95, 2007.</p>
<p>KENDALL, M. G. A new measure of rank correlation. <b>Biometrika</b>, v. 30, n. 1/2, p. 81-93, 1938.</p>
<p>KENDALL, M. G. The treatment of ties in ranking problems. <b>Biometrika</b>, v. 33, n. 3, p. 239-251, 1945.</p>
<p>KHAN, H. et al. Tourist spot recommendation system using fuzzy inference system. In: INTERNATIONAL CONFERENCE ON NATURAL
COMPUTATION, FUZZY SYSTEMS AND KNOWLEDGE DISCOVERY, 13., 2017, Guilin. <b>Proceedings</b> [...]. Piscataway: IEEE, 2017.
p. 1532-1539.</p>
<p>MAMDANI, E. H.; ASSILIAN, S. An experiment in linguistic synthesis with a fuzzy logic controller. <b>International Journal
of Man-Machine Studies</b>, v. 7, n. 1, p. 1-13, 1975.</p>
<p>MOUZOURIS, G. C.; MENDEL, J. M. Nonsingleton fuzzy logic systems: theory and application. <b>IEEE Transactions on Fuzzy
Systems</b>, v. 5, n. 1, p. 56-71, 1997.</p>
<p>PEEL, M. C.; FINLAYSON, B. L.; MCMAHON, T. A. Updated world map of the Köppen-Geiger climate classification.
<b>Hydrology and Earth System Sciences</b>, v. 11, p. 1633-1644, 2007.</p>
<p>RAJU, G. V. S.; ZHOU, J.; KISNER, R. A. Hierarchical fuzzy control. <b>International Journal of Control</b>, v. 54, n. 5,
p. 1201-1216, 1991.</p>
<p>YAGER, R. R. On ordered weighted averaging aggregation operators in multicriteria decisionmaking. <b>IEEE Transactions on
Systems, Man, and Cybernetics</b>, v. 18, n. 1, p. 183-190, 1988.</p>
<p>ZADEH, L. A. Fuzzy sets. <b>Information and Control</b>, v. 8, n. 3, p. 338-353, 1965.</p>
<p>ZHENG, L. et al. Judging LLM-as-a-judge with MT-Bench and Chatbot Arena. In: CONFERENCE ON NEURAL INFORMATION PROCESSING
SYSTEMS, 37., 2023, New Orleans. <b>Advances in Neural Information Processing Systems</b> 36. [S. l.]: Curran Associates,
2023.</p>
</section>
"""

ap_linhas = [[p["nome"], f"{p['idade']}, {p['profissao']}", f"“{p['frase']}”", resumo_persona(p)] for p in PERSONAS_V]
apendice = f"""
<section class="quebra">
<h1>Apêndice A – Personas de validação</h1>
<p>As oito personas de validação foram escritas e gravadas antes de o modelo rodar com elas. A coluna “preferências” resume
o que o modelo lê; o resto é o que o juiz lê.</p>
{tabela("Personas de validação (fictícias)", ["Persona", "Idade e profissão", "Frase", "Preferências lidas pelo modelo"], ap_linhas,
        fonte=f"Elaborado pelos autores ({ANO}), modelo_fuzzy/dados/personas_validacao.json.")}
</section>
"""

corpo = cabecalho + resumo + s1 + s2 + s3 + s4 + s5 + s6 + s7 + s8 + s9 + s10 + refs + apendice
html = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<title>Recomendação turística fuzzy com banco vivo</title><style>{CSS}</style></head><body>{corpo}</body></html>"""
HTML.write_text(html, encoding="utf-8")

nav = next((n for n in NAVEGADORES if Path(n).exists()), None)
if nav is None:
    raise SystemExit(f"HTML gravado em {HTML}; nenhum navegador encontrado para gerar o PDF.")
subprocess.run([nav, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                f"--print-to-pdf={PDF}", HTML.as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(f"Gerado: {PDF}")
