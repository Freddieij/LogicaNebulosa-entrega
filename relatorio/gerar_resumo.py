"""Gera o relatório resumido do trabalho: Relatorio_Resumido.pdf (LaTeX) e README.md, na raiz do repositório.

Uso (de qualquer pasta):
    python relatorio/gerar_resumo.py

O texto está em dois modelos com o mesmo conteúdo: relatorio/resumo/modelo.tex (o PDF) e relatorio/resumo/modelo.md
(o README.md, página inicial do repositório). Cada marcador <<nome>> dos modelos é trocado por um número lido de
modelo_fuzzy/resultados/ (resumo.json e CSVs) e de banco_vivo/: nada é digitado à mão. O script para com erro se uma
conclusão escrita no texto deixar de valer, ou se sobrar um marcador sem valor.

Saídas: relatorio/resumo/Relatorio_Resumido.tex (o modelo preenchido), Relatorio_Resumido.pdf e README.md.
O PDF é compilado com o Tectonic (https://tectonic-typesetting.github.io) ou, na falta dele, com o latexmk ou o
pdflatex. O .tex preenchido também compila no Overleaf, se for enviado junto com as figuras de
modelo_fuzzy/resultados/figuras/.
"""
import csv
import json
import os
import re
import shutil
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
RES = RAIZ / "modelo_fuzzy" / "resultados"
BANCO = RAIZ / "banco_vivo"
PASTA = AQUI / "resumo"
MODELO_TEX, MODELO_MD = PASTA / "modelo.tex", PASTA / "modelo.md"
TEX = PASTA / "Relatorio_Resumido.tex"
PDF = RAIZ / "Relatorio_Resumido.pdf"
README = RAIZ / "README.md"
EXEMPLO = ("MS-bonito", "beleza")  # destino e atributo mostrados como exemplo do formato
MEDIA = "média dos avaliadores"


# ---- formatação pt-BR, para o LaTeX ("tex") e para o Markdown ("md") ----
def num(x, d=2):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def mil(x):
    return num(x, 0)


def pc(x, alvo, d=0):
    return num(x, d) + ("\\%" if alvo == "tex" else "%")


def sinal(x, alvo, d=2):
    s = num(abs(x), d)
    if x > 0:
        return "+" + s
    if x < 0:
        return ("$-$" if alvo == "tex" else "−") + s
    return s


def p_mat(p, alvo):
    """p-valor escrito dentro de modo matemático no LaTeX (vírgula decimal sem espaço)."""
    s = num(p, 3)
    return s.replace(",", "{,}") if alvo == "tex" else s


# ---- leitura ----
def ler_csv(caminho, sep=";"):
    with open(caminho, encoding="utf-8-sig") as f:
        linhas = list(csv.DictReader(f, delimiter=sep))
    for l in linhas:
        for k, v in l.items():
            if v is not None and re.fullmatch(r"-?\d+(,\d+)?", v):
                l[k] = float(v.replace(",", "."))
    return linhas


def avaliacao(pasta):
    med = ler_csv(RES / pasta / "resumo_medias.csv")
    cmp_ = ler_csv(RES / pasta / "resumo_comparacoes.csv")
    return ({(x["avaliador"], x["grupo"]): x["nota_media"] for x in med},
            {(x["avaliador"], x["comparacao"]): x for x in cmp_})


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


RESUMO = json.loads((RES / "resumo.json").read_text(encoding="utf-8"))
E3 = {x["variante"]: x for x in ler_csv(RES / "e3_efeito_chaves.csv")}
E7 = ler_csv(RES / "e7_hierarquia.csv")
E6_MED, E6_CMP = avaliacao("e6")
E6V_MED, E6V_CMP = avaliacao("e6_validacao")
B = estat_banco()
NB = RESUMO["banco"]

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
assert E6_AJ_ART["dif_media"] > AJ_ART["dif_media"], "a vantagem do ajustado no E6 deixou de sumir no E6-V"
assert RESUMO["e1"]["bate"] == RESUMO["e1"]["n"], "o E1 deixou de reproduzir o M1"
assert RESUMO["e4"]["corr"] < 0, "a correlação do E4 ficou positiva"
assert not NB["fixture"], "os resultados foram gerados com a fixture fictícia, não com o banco"

# ---- exemplo do formato ----
EX = json.loads((BANCO / "destinos" / f"{EXEMPLO[0]}.json").read_text(encoding="utf-8"))
EX_ATR = EX["atributos"][EXEMPLO[1]]
_ex = {k: EX_ATR[k] for k in ("valor", "unidade", "metodo", "confianca") if k in EX_ATR}
_ex["fontes"] = [{k: f[k] for k in ("url", "titulo", "acesso") if k in f} for f in (EX_ATR.get("fontes") or [])[:1]]
_ex["evidencia"] = EX_ATR.get("evidencia", "")
_ex["coletado_em"] = EX_ATR.get("coletado_em", "")
EX_JSON = json.dumps({EXEMPLO[1]: _ex}, ensure_ascii=False, indent=2)

NOMES_METODO = {
    "estimado_llm": "Nota dada a partir de textos da web, seguindo uma rubrica escrita",
    "medido_api": "Calculado por script a partir de API aberta",
    "pesquisa_web": "Número lido em páginas da web (preços, temporada)",
    "derivado": "Calculado por regra fixa a partir de outros valores",
    "oficial": "Dado de órgão público (IBGE, Ipea, MTur)",
}


def linhas_metodos(alvo):
    out = []
    for m in sorted(B["metodos"], key=lambda m: -B["metodos"][m]):
        cel = [m.replace("_", "\\_") if alvo == "tex" else m, NOMES_METODO.get(m, m), mil(B["metodos"][m]),
               pc(100 * B["metodos"][m] / B["valores"], alvo, 1), num(B["conf"][m])]
        if alvo == "tex":
            out.append(f"\\texttt{{{cel[0]}}} & " + " & ".join(cel[1:]) + " \\\\")
        else:
            out.append(f"| `{cel[0]}` | " + " | ".join(cel[1:]) + " |")
    return "\n".join(out)


def linhas_e6v(alvo):
    def linha(nome, a, negrito=False):
        c = E6V_CMP[(a, "ajustado − artigo")]
        p = f"$p = {p_mat(c['p_permutacao'], alvo)}$" if alvo == "tex" else f"p = {p_mat(c['p_permutacao'], alvo)}"
        cel = [nome, num(E6V_MED[(a, "top-5 do ajustado")]), num(E6V_MED[(a, "top-5 do artigo")]),
               num(E6V_MED[(a, "sorteados")]), f"{sinal(c['dif_media'], alvo)} ({p})"]
        if negrito:
            cel = [f"\\textbf{{{x}}}" if alvo == "tex" else f"**{x}**" for x in cel]
        return (" & ".join(cel) + " \\\\") if alvo == "tex" else ("| " + " | ".join(cel) + " |")

    out = [linha(a.capitalize(), a) for a in JUIZES]
    if alvo == "tex":
        out.append("\\midrule")
    out.append(linha("Média", MEDIA, negrito=True))
    return "\n".join(out)


def valores(alvo):
    e = RESUMO
    r_artigo = int(E3["artigo"]["n_regras"])
    return {
        "destinos": str(B["destinos"]), "ufs": str(B["ufs"]), "valores": mil(B["valores"]), "fila": mil(B["fila"]),
        "citacoes": mil(B["citacoes"]), "dominios": mil(B["dominios"]), "alertas": str(B["alertas"]),
        "reav_n": mil(B["reav_n"]), "reav_media": num(B["reav_media"]), "reav_ate1": pc(B["reav_ate1"], alvo),
        "pct_llm": pc(100 * B["metodos"]["estimado_llm"] / B["valores"], alvo),
        "conf_llm": num(B["conf"]["estimado_llm"]), "pct_fila": pc(100 * B["destinos"] / B["fila"], alvo),
        "validos": str(NB["n_validos"]), "excluidos": str(NB["n_excluidos"]),
        "r_artigo": mil(r_artigo), "r_artigo_math": mil(r_artigo),
        "r_ajustado": str(int(E3["ajustado (8 chaves)"]["n_regras"])),
        "r_unico": mil(next(x["n_regras"] for x in E7 if x["sistema"].startswith("único"))),
        "e1_bate": str(e["e1"]["bate"]), "e1_n": str(e["e1"]["n"]), "e1_rmse": num(e["e1"]["rmse_artigo"]),
        "e2_mudou": str(e["e2"]["n_perfis"] - e["e2"]["mesmo_1o"]), "e2_n": str(e["e2"]["n_perfis"]),
        "e3_muda": pc(100 - E3["ajustado (8 chaves)"]["mesmo_1o_pct"], alvo),
        "e4_muda": pc(100 - e["e4"]["mesmo_1o_pct"], alvo), "e4_corr": sinal(e["e4"]["corr"], alvo),
        "e5_mudados": str(e["e5"]["atributos_mudados"]), "e5_mesmo": pc(e["e5"]["mesmo_1o_pct"], alvo),
        "e7_tau": num(e["e7"]["tau_medio"]),
        "media_sort": num((AJ_SORT["dif_media"] + ART_SORT["dif_media"]) / 2, 1),
        "aj_sort": sinal(AJ_SORT["dif_media"], alvo), "aj_sort_p": p_mat(AJ_SORT["p_permutacao"], alvo),
        "art_sort": sinal(ART_SORT["dif_media"], alvo), "art_sort_p": p_mat(ART_SORT["p_permutacao"], alvo),
        "e6_aj_art": sinal(E6_AJ_ART["dif_media"], alvo), "e6_p": p_mat(E6_AJ_ART["p_permutacao"], alvo),
        "e6v_aj_art": sinal(AJ_ART["dif_media"], alvo), "e6v_p": p_mat(AJ_ART["p_permutacao"], alvo),
        "kappa": num(CONC["kappa_quadratico"]), "ate1": pc(CONC["ate_1_ponto_pct"], alvo),
        "ex_nome": EX["nome"], "ex_uf": EX["uf"], "ex_json": EX_JSON,
        "metodos_tex": linhas_metodos("tex"), "metodos_md": linhas_metodos("md"),
        "e6v_tex": linhas_e6v("tex"), "e6v_md": linhas_e6v("md"),
    }


def preencher(modelo, alvo):
    v = valores(alvo)
    texto = re.sub(r"<<(\w+)>>", lambda m: v[m.group(1)], modelo.read_text(encoding="utf-8"))
    sobra = re.findall(r"<<\w+>>", texto)
    assert not sobra, f"marcadores sem valor em {modelo.name}: {sobra}"
    return texto


def compilar(tex):
    """Compila o .tex na sua pasta e devolve o PDF gerado."""
    tectonic = shutil.which("tectonic") or next(
        (str(p) for p in [Path(os.environ.get("LOCALAPPDATA", "")) / "tectonic" / "tectonic.exe"] if p.exists()), None)
    if tectonic:
        subprocess.run([tectonic, "-X", "compile", tex.name], cwd=tex.parent, check=True)
    elif shutil.which("latexmk"):
        subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", tex.name], cwd=tex.parent, check=True)
        subprocess.run(["latexmk", "-c", tex.name], cwd=tex.parent, check=True)
    elif shutil.which("pdflatex"):
        for _ in range(2):  # 2 passadas: referências cruzadas
            subprocess.run(["pdflatex", "-interaction=nonstopmode", tex.name], cwd=tex.parent, check=True)
    else:
        raise SystemExit(f"{tex} gravado; instale o Tectonic ou uma distribuição LaTeX para gerar o PDF.")
    return tex.with_suffix(".pdf")


TEX.write_text(preencher(MODELO_TEX, "tex"), encoding="utf-8", newline="\n")
README.write_text(preencher(MODELO_MD, "md"), encoding="utf-8", newline="\n")
shutil.move(str(compilar(TEX)), PDF)
for ext in (".aux", ".log", ".out", ".fls", ".fdb_latexmk"):
    TEX.with_suffix(ext).unlink(missing_ok=True)
print(f"Gerados: {PDF} e {README}")
