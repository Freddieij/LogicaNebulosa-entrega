"""Roda todos os testes e gera figuras + resultados em ./resultados.

Uso:  python experimentos.py
(para usar as preferências reais do grupo, edite dados/preferencias.json)

Modelos comparados (ver modelos_ablacao.py):
  M1 Artigo (regras inferidas) · M2 Artigo + entradas corrigidas
  M3 Plano equivalente (729 regras) · M4 Hierárquico (54 regras)
"""
import csv
import json
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import replicacao
from dados import carregar_destinos, carregar_membros, custo_viagem, grau_alta_temporada
from modelo_melhorado import ModeloMelhorado, filtro_booleano, soma_ponderada
from modelo_original import ModeloOriginal
from modelos_ablacao import ModeloArtigoEntradasCorrigidas, ModeloPlano

SAIDA = Path(__file__).parent / "resultados"
FIG = SAIDA / "figuras"
FIG.mkdir(parents=True, exist_ok=True)
N_SIMULADOS = 300
SEMENTE = 42

COR = {"artigo": "#9AA5B1", "M1": "#E07A5F", "M2": "#E9A23B", "M3": "#7B8CDE", "M4": "#2A9D8F",
       "texto": "#1F2933", "grade": "#E4E7EB", "alerta": "#D62828"}
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#CBD2D9",
    "axes.labelcolor": COR["texto"], "xtick.color": COR["texto"], "ytick.color": COR["texto"],
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": COR["grade"], "grid.linewidth": 0.8, "axes.axisbelow": True,
    "figure.dpi": 150, "savefig.bbox": "tight"})

MODELOS = {"M1": ModeloOriginal(), "M2": ModeloArtigoEntradasCorrigidas(),
           "M3": ModeloPlano(), "M4": ModeloMelhorado()}
ESCALA = {"M1": 20, "M2": 20, "M3": 10, "M4": 10}          # máximo da saída de cada modelo
NOME = {"M1": "M1 · Artigo (regras inferidas)", "M2": "M2 · Artigo + entradas corrigidas",
        "M3": "M3 · Plano equivalente", "M4": "M4 · Hierárquico"}
TRANSICOES = [("M1", "M2"), ("M2", "M3"), ("M3", "M4")]


def salvar(fig, nome):
    fig.savefig(FIG / nome)
    plt.close(fig)


# ---------------------------------------------------------------------------
# A1 — Replicação
# ---------------------------------------------------------------------------
def exp_replicacao():
    r = replicacao.rodar()
    h = r["hipoteses"][0]
    casos = r["casos"]
    rot = [f"{c['local']}\n(exp. {c['experimento']})" for c in casos]
    x = np.arange(len(casos))
    fig, ax = plt.subplots(figsize=(9, 3.4))
    ax.bar(x - 0.2, [c["score_artigo"] for c in casos], 0.4, color=COR["artigo"], label="Publicado no artigo")
    ax.bar(x + 0.2, h["previsto"], 0.4, color=COR["M1"], label="Nossa versão (regras inferidas)")
    for i, c in enumerate(casos):
        if c["local"] == "Bandarban":
            ax.annotate("mesma entrada,\nscore diferente", (i - 0.2, c["score_artigo"]), xytext=(i, 19.2),
                        ha="center", fontsize=8, color=COR["alerta"],
                        arrowprops=dict(arrowstyle="->", color=COR["alerta"], lw=0.8))
    ax.set_xticks(x, rot, fontsize=8)
    ax.set_ylabel("Score (0–20)")
    ax.set_ylim(0, 22)
    ax.legend(frameon=False, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.16))
    salvar(fig, "replicacao.png")
    return r


# ---------------------------------------------------------------------------
# A2 — Correções de entrada: M1 x M2 (mesma lógica de regras, só a entrada muda)
# ---------------------------------------------------------------------------
BOM_M1 = {"tipo": 1, "beleza": 0, "seguranca": 0, "orcamento": 300, "infraestrutura": 2, "passeio": 9}
BOM_M2 = {"tipo": 10, "beleza": 10, "seguranca": 10, "orcamento": 0.3, "infraestrutura": 10, "passeio": 9}


def pct(modelo, entradas):
    return MODELOS[modelo].avaliar_entradas(entradas)[0] / ESCALA[modelo] * 100


def exp_excedente():
    pedido = 6
    notas = np.linspace(0, 10, 101)
    s1 = [pct("M1", {**BOM_M1, "seguranca": abs(pedido - n)}) for n in notas]
    s2 = [pct("M2", {**BOM_M2, "seguranca": 10 - max(0, pedido - n)}) for n in notas]
    s4 = [pct("M4", {**BOM_M2, "seguranca": 10 - max(0, pedido - n)}) for n in notas]
    fig, ax = plt.subplots(figsize=(6.2, 3.2))
    ax.axvline(pedido, color="#9AA5B1", ls="--", lw=1)
    ax.text(pedido + 0.1, 3, "pedido do usuário = 6", fontsize=8, color="#52606D")
    ax.plot(notas, s1, color=COR["M1"], lw=2.5, label="M1: entrada do artigo |pedido − nota|")
    ax.plot(notas, s2, color=COR["M2"], lw=2.5, label="M2: entrada \"pelo menos 6\", regras do M1")
    ax.plot(notas, s4, color=COR["M4"], lw=2.5, label="M4: entrada \"pelo menos 6\", nossas regras")
    ax.annotate("destino MAIS seguro\nperde pontos", (9, s1[90]), xytext=(7.3, 25), fontsize=8,
                color=COR["alerta"], arrowprops=dict(arrowstyle="->", color=COR["alerta"]))
    ax.set_xlabel("Segurança real do destino (0–10)")
    ax.set_ylabel("Score (% do máximo)")
    ax.set_ylim(0, 105)
    ax.legend(frameon=False, loc="upper center", fontsize=8.5, bbox_to_anchor=(0.45, -0.2))
    salvar(fig, "excedente.png")
    return {"m1_seg10_pct": s1[-1], "m1_seg6_pct": s1[60], "m1_seg0_pct": s1[0],
            "m2_seg10_pct": s2[-1], "m2_seg0_pct": s2[0], "m4_seg10_pct": s4[-1], "m4_seg0_pct": s4[0],
            "serie": {"nota": [float(v) for v in notas[::5]], "M1": s1[::5], "M2": s2[::5], "M4": s4[::5]}}


def exp_orcamento():
    orcamentos = [600, 1780, 5000, 10000]
    s1, s2, s4, est = [], [], [], []
    for orc in orcamentos:
        custo = orc + 300
        s1.append(pct("M1", {**BOM_M1, "orcamento": orc - custo}))
        folga = (orc - custo) / orc
        est.append(folga * 100)
        s2.append(pct("M2", {**BOM_M2, "orcamento": folga}))
        s4.append(pct("M4", {**BOM_M2, "orcamento": folga}))
    x = np.arange(len(orcamentos))
    fig, ax = plt.subplots(figsize=(6.2, 3.2))
    ax.bar(x - 0.27, s1, 0.27, color=COR["M1"], label="M1: diferença em US$")
    ax.bar(x, s2, 0.27, color=COR["M2"], label="M2: diferença em %, regras do M1")
    ax.bar(x + 0.27, s4, 0.27, color=COR["M4"], label="M4: diferença em %, nossas regras")
    ax.set_xticks(x, [f"US$ {o:,}\n(estoura {abs(p):.0f}%)".replace(",", ".") for o, p in zip(orcamentos, est)],
                  fontsize=8.5)
    ax.set_xlabel("Orçamento da viagem (o custo é sempre US$ 300 maior)", fontsize=9)
    ax.set_ylabel("Score (% do máximo)")
    ax.set_ylim(0, 125)
    ax.set_yticks([0, 20, 40, 60, 80, 100])
    ax.legend(frameon=False, fontsize=8, loc="upper left", ncol=2)
    salvar(fig, "orcamento.png")
    return {"orcamentos": orcamentos, "m1": s1, "m2": s2, "m4": s4, "estouro_pct": est}


def exp_temporada():
    meses = np.arange(1, 13)
    alta = [6, 7, 12]
    crisp = [grau_alta_temporada(m, alta, fuzzy=False) for m in meses]
    fz = [grau_alta_temporada(m, alta, fuzzy=True) for m in meses]
    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    ax.bar(meses - 0.2, crisp, 0.4, color=COR["M1"], label="Artigo: alta = sim/não")
    ax.bar(meses + 0.2, fz, 0.4, color=COR["M4"], label="Corrigido: grau de alta temporada")
    ax.set_xticks(meses, ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"])
    ax.set_yticks([0, 0.5, 1])
    ax.set_ylabel("Grau")
    ax.set_title("Exemplo: Gramado (alta em jun, jul e dez)", fontsize=9, loc="left", color="#52606D")
    ax.legend(frameon=False, fontsize=8, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.18))
    salvar(fig, "temporada.png")


# ---------------------------------------------------------------------------
# A3 — Tamanho e tempo dos 4 modelos; lógica das regras (superfície)
# ---------------------------------------------------------------------------
def exp_regras_tempo():
    destinos, membros = carregar_destinos(), carregar_membros()
    pares = [(d, p) for p in membros for d in destinos]
    regras, tempos = {}, {}
    for k, m in MODELOS.items():
        t0 = time.perf_counter()
        for d, p in pares:
            m.avaliar(d, p)
        tempos[k] = (time.perf_counter() - t0) / len(pares) * 1000
        regras[k] = m.n_regras
    ks = list(MODELOS)
    rotulos = [NOME[k] for k in ks]
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 2.5), sharey=True)
    for ax, vals, titulo, fmt in [(axs[0], [regras[k] for k in ks], "Número de regras", "{:.0f}"),
                                  (axs[1], [tempos[k] for k in ks], "Tempo por destino (ms)", "{:.1f}")]:
        b = ax.barh(rotulos, vals, color=[COR[k] for k in ks])
        ax.bar_label(b, [fmt.format(v) for v in vals], padding=3, fontsize=8.5)
        ax.set_title(titulo, fontsize=9.5, loc="left")
        ax.set_xlim(0, max(vals) * 1.25)
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", labelsize=8.5)
    axs[0].invert_yaxis()
    fig.tight_layout()
    salvar(fig, "regras_tempo.png")
    return {"regras": regras, "ms": tempos}


def exp_superficie():
    """Etapa final do M4 (Atratividade x Viabilidade, Bem-estar alto) x média simples."""
    m4 = MODELOS["M4"]
    eixo = np.linspace(0, 10, 41)
    fz = np.array([[m4.final.avaliar({"atratividade": a, "viabilidade": v, "bemestar": 8.1})[0]
                    for a in eixo] for v in eixo])
    media = np.array([[(a + v + 8.1) / 3 for a in eixo] for v in eixo])
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 2.8), sharey=True)
    for ax, z, titulo in [(axs[0], fz, "Nossas regras (não-compensatórias)"), (axs[1], media, "Média simples")]:
        im = ax.imshow(z, origin="lower", extent=[0, 10, 0, 10], cmap="viridis", vmin=0, vmax=10, aspect="auto")
        ax.set_title(titulo, fontsize=9.5, loc="left")
        ax.set_xlabel("Atratividade")
        ax.grid(False)
    axs[0].set_ylabel("Viabilidade")
    axs[0].annotate("lugar lindo que você\nnão pode pagar", (8.5, 1), xytext=(3.2, 2.2), fontsize=7.5, color="white",
                    arrowprops=dict(arrowstyle="->", color="white"))
    cb = fig.colorbar(im, ax=axs, fraction=0.03, pad=0.02)
    cb.set_label("Score (0–10)")
    salvar(fig, "superficie.png")
    return {"fuzzy_lindo_impagavel": float(fz[4, 36]), "media_lindo_impagavel": float(media[4, 36])}


# ---------------------------------------------------------------------------
# Avaliação de um perfil em todos os destinos, com os 4 modelos
# ---------------------------------------------------------------------------
def problemas(dest, pref, custo):
    out = []
    if custo > pref["orcamento"]:
        out.append(f"estoura orçamento ({(pref['orcamento'] - custo) / pref['orcamento'] * 100:+.0f}%)")
    if np.mean([dest["tipos"][t] for t in pref["tipos"]]) < 5:
        out.append("não é o tipo pedido")
    if dest["seguranca"] < pref["seguranca"] - 1:
        out.append("segurança abaixo do pedido")
    return out


def avaliar_perfil(pref, destinos):
    regs = []
    for d in destinos:
        e = ModeloMelhorado.entradas(d, pref)
        reg = {"destino": d["nome"], "soma": soma_ponderada(e), "custo": e["custo"],
               "folga_pct": e["orcamento"] * 100, "problemas": problemas(d, pref, e["custo"]),
               "passa_filtro": bool(filtro_booleano(d, pref))}
        for k, m in MODELOS.items():
            if k == "M4":
                s, det = m.avaliar_entradas(e)
                reg.update(atratividade=det["atratividade"], viabilidade=det["viabilidade"], bemestar=det["bemestar"])
            elif k == "M1":
                s, _ = m.avaliar(d, pref)
            else:
                s, _ = m.avaliar_entradas(e)
            reg[k] = s / ESCALA[k] * 10            # tudo em 0..10 para comparar
        regs.append(reg)
    return regs


def ranking(regs, k):
    """Ordena por score; empate desfeito pela soma ponderada."""
    return sorted(regs, key=lambda r: (-round(r[k], 2), -r["soma"]))


def grupo_topo(regs, k):
    topo = max(round(r[k], 2) for r in regs)
    return [r for r in regs if round(r[k], 2) == topo]


def kendall(a, b):
    return replicacao.kendall(list(a), list(b))


# ---------------------------------------------------------------------------
# Ablação com usuários simulados
# ---------------------------------------------------------------------------
TIPOS = ["praia", "serra", "natureza", "cidade"]
ATIVS = ["trilha", "mergulho", "barco", "radical", "noturna"]


def perfil_aleatorio(rng, destinos, i):
    p = {"nome": f"sim{i}",
         "tipos": [str(t) for t in rng.choice(TIPOS, size=int(rng.integers(1, 3)), replace=False)],
         "beleza": int(rng.integers(5, 11)), "seguranca": int(rng.integers(4, 11)),
         "acomodacao": int(rng.integers(3, 10)), "transporte": int(rng.integers(3, 10)),
         "atividades": [str(a) for a in rng.choice(ATIVS, size=int(rng.integers(0, 3)), replace=False)],
         "dias": int(rng.integers(3, 8)), "pessoas": int(rng.integers(1, 5)), "mes": int(rng.integers(1, 13)),
         "estilo": str(rng.choice(["economico", "moderado", "luxo"])),
         "tipo_passeio": str(rng.choice(["sozinho", "casal", "familia", "amigos"])), "orcamento": 1}
    custos = [custo_viagem(d, p) for d in destinos]
    p["orcamento"] = float(round(np.median(custos) * rng.uniform(0.6, 1.5), -2))
    return p


def exp_simulados():
    destinos = carregar_destinos()
    rng = np.random.default_rng(SEMENTE)
    perfis = [perfil_aleatorio(rng, destinos, i) for i in range(N_SIMULADOS)]
    trans = {f"{a}->{b}": {"top1": [], "top3": [], "kendall": []} for a, b in TRANSICOES + [("M1", "M4")]}
    por_modelo = {k: {"empate": [], "tam_empate": [], "top1_problema": [], "top1_evitavel": []} for k in MODELOS}
    for p in perfis:
        regs = avaliar_perfil(p, destinos)
        rk = {k: ranking(regs, k) for k in MODELOS}
        existe_bom = any(not r["problemas"] for r in regs)
        for a, b in TRANSICOES + [("M1", "M4")]:
            t = trans[f"{a}->{b}"]
            t["top1"].append(rk[a][0]["destino"] == rk[b][0]["destino"])
            t["top3"].append(len({r["destino"] for r in rk[a][:3]} & {r["destino"] for r in rk[b][:3]}) / 3)
            t["kendall"].append(kendall([r[a] for r in regs], [r[b] for r in regs]))
        for k in MODELOS:
            g = grupo_topo(regs, k)
            por_modelo[k]["empate"].append(len(g) > 1)
            por_modelo[k]["tam_empate"].append(len(g))
            por_modelo[k]["top1_problema"].append(bool(rk[k][0]["problemas"]))
            por_modelo[k]["top1_evitavel"].append(bool(rk[k][0]["problemas"]) and existe_bom)
    res = {"n": N_SIMULADOS,
           "transicoes": {t: {m: float(np.mean(v)) for m, v in d.items()} for t, d in trans.items()},
           "modelos": {k: {"pct_empate_topo": float(np.mean(d["empate"]) * 100),
                           "media_empatados": float(np.mean(d["tam_empate"])),
                           "pct_top1_problema": float(np.mean(d["top1_problema"]) * 100),
                           "pct_top1_evitavel": float(np.mean(d["top1_evitavel"]) * 100)}
                       for k, d in por_modelo.items()}}

    fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.0), gridspec_kw={"width_ratios": [1.15, 1]})
    ax = axs[0]
    nomes_t = ["M1→M2\ncorrigir entradas", "M2→M3\ntrocar lógica\ndas regras", "M3→M4\nhierarquia"]
    chaves = [f"{a}->{b}" for a, b in TRANSICOES]
    x = np.arange(3)
    v1 = [res["transicoes"][c]["top1"] * 100 for c in chaves]
    v3 = [res["transicoes"][c]["top3"] * 100 for c in chaves]
    b1 = ax.bar(x - 0.2, v1, 0.4, color="#0F1B2D", label="mesmo 1º lugar")
    b3 = ax.bar(x + 0.2, v3, 0.4, color="#38BDF8", label="top-3 em comum")
    ax.bar_label(b1, [f"{v:.0f}%" for v in v1], fontsize=8, padding=2)
    ax.bar_label(b3, [f"{v:.0f}%" for v in v3], fontsize=8, padding=2)
    ax.set_xticks(x, nomes_t, fontsize=8.5)
    ax.set_ylim(0, 128)
    ax.set_yticks([0, 20, 40, 60, 80, 100])
    ax.set_ylabel("% dos usuários simulados")
    ax.set_title("Quanto cada mudança altera a recomendação?", fontsize=9.5, loc="left")
    ax.legend(frameon=False, fontsize=8, loc="upper left", ncol=2)
    ax = axs[1]
    ks = list(MODELOS)
    ve = [res["modelos"][k]["pct_empate_topo"] for k in ks]
    vp = [res["modelos"][k]["pct_top1_evitavel"] for k in ks]
    x = np.arange(4)
    be = ax.bar(x - 0.2, ve, 0.4, color=[COR[k] for k in ks], label="empate no 1º lugar")
    bp = ax.bar(x + 0.2, vp, 0.4, color=[COR[k] for k in ks], hatch="///", edgecolor="white",
                label="1º com problema evitável")
    ax.bar_label(be, [f"{v:.0f}%" for v in ve], fontsize=8, padding=2)
    ax.bar_label(bp, [f"{v:.0f}%" for v in vp], fontsize=8, padding=2)
    ax.set_xticks(x, ks)
    ax.set_ylim(0, max(ve + vp) * 1.3 + 5)
    ax.set_title("Empates e sugestões ruins por modelo", fontsize=9.5, loc="left")
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    fig.tight_layout()
    salvar(fig, "ablacao.png")
    return res


# ---------------------------------------------------------------------------
# Teste com os membros do grupo
# ---------------------------------------------------------------------------
def exp_membros():
    destinos, membros = carregar_destinos(), carregar_membros()
    linhas, resumo = [], []
    for p in membros:
        regs = avaliar_perfil(p, destinos)
        res = {"membro": p, "filtro_sobreviventes": [r["destino"] for r in regs if r["passa_filtro"]]}
        for k in MODELOS:
            rk = ranking(regs, k)
            res[k] = [{"destino": r["destino"], "score": r[k], "problemas": r["problemas"]} for r in rk[:3]]
            g = grupo_topo(regs, k)
            res[f"empate_{k}"] = len(g)
            res[f"empate_problemas_{k}"] = sum(1 for r in g if r["problemas"])
        res["kendall"] = {f"{a}->{b}": kendall([r[a] for r in regs], [r[b] for r in regs])
                          for a, b in TRANSICOES + [("M1", "M4")]}
        r1 = ranking(regs, "M4")[0]
        res["explicacao"] = {k: r1[k] for k in ("destino", "atratividade", "viabilidade", "bemestar", "custo", "folga_pct")}
        resumo.append(res)
        for r in regs:
            linhas.append({"membro": p["nome"], "destino": r["destino"],
                           **{k: round(r[k], 3) for k in ("M1", "M2", "M3", "M4", "soma")},
                           "atratividade": round(r["atratividade"], 2), "viabilidade": round(r["viabilidade"], 2),
                           "bemestar": round(r["bemestar"], 2), "custo": round(r["custo"]),
                           "orcamento": p["orcamento"], "folga_pct": round(r["folga_pct"], 1),
                           "problemas": " | ".join(r["problemas"]), "passa_filtro": r["passa_filtro"]})

    with open(SAIDA / "scores_membros.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]), delimiter=";")
        w.writeheader()
        w.writerows(linhas)

    nomes = [p["nome"] for p in membros]
    dnomes = [d["nome"] for d in destinos]
    idx = {(l["membro"], l["destino"]): l for l in linhas}
    z = np.array([[idx[(m, d)]["M4"] for m in nomes] for d in dnomes])
    estoura = np.array([[idx[(m, d)]["custo"] > idx[(m, d)]["orcamento"] for m in nomes] for d in dnomes])
    ordem = np.argsort(-z.mean(axis=1))
    z, estoura, dnomes = z[ordem], estoura[ordem], [dnomes[i] for i in ordem]
    fig, ax = plt.subplots(figsize=(5.6, 6.6))
    ax.imshow(z, cmap="YlGnBu", vmin=0, vmax=10, aspect="auto")
    for i in range(z.shape[0]):
        for j in range(z.shape[1]):
            ax.text(j, i, f"{z[i, j]:.1f}" + (" $" if estoura[i, j] else ""), ha="center", va="center",
                    fontsize=8, color="white" if z[i, j] > 6 else COR["texto"])
    ax.set_xticks(range(len(nomes)), nomes, fontsize=9)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(dnomes)), dnomes, fontsize=8.5)
    ax.grid(False)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    salvar(fig, "heatmap_membros.png")
    return resumo


if __name__ == "__main__":
    resultados = {
        "replicacao": exp_replicacao(),
        "excedente": exp_excedente(),
        "orcamento": exp_orcamento(),
        "regras_tempo": exp_regras_tempo(),
        "superficie": exp_superficie(),
        "membros": exp_membros(),
        "simulados": exp_simulados(),
    }
    exp_temporada()
    (SAIDA / "resultados.json").write_text(json.dumps(resultados, indent=2, ensure_ascii=False, default=float),
                                           encoding="utf-8")
    for m in resultados["membros"]:
        print(f"\n## {m['membro']['nome']}  (filtro: {m['filtro_sobreviventes']})")
        for k in MODELOS:
            print(f"  {k}", [(t["destino"], round(t["score"], 2), t["problemas"]) for t in m[k]],
                  f"| empate={m['empate_' + k]} (com problema: {m['empate_problemas_' + k]})")
        print("  kendall", {k: round(v, 2) for k, v in m["kendall"].items()})
    print("\nSIMULADOS:", json.dumps(resultados["simulados"], indent=1))
    print({k: resultados[k] for k in ("excedente", "orcamento", "regras_tempo", "superficie")})
