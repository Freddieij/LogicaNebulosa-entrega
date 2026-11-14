"""A1 — Replicação do artigo.

Alimenta o sistema reconstruído com as MESMAS entradas publicadas no artigo
(Tabelas VIII e X) e compara com os scores publicados. Como as regras não foram
publicadas, testamos hipóteses de como a soma dos pesos vira o termo de saída.
"""
import itertools
import json
from pathlib import Path

import numpy as np

from dados import carregar_casos_artigo
from fuzzy import centroide_de_forcas
from modelo_original import (PESOS, ROTULOS_SAIDA, SAIDA, VARIAVEIS, criar_entradas)

SOMAS = list(range(6, 21))
NOMES = list(VARIAVEIS)


def forca_por_soma(caso):
    """Para cada soma de pesos possível, a maior força de disparo entre as regras
    com aquela soma (AND = mínimo). Isso basta para qualquer mapeamento soma->saída."""
    graus = {v.nome: v.fuzzificar(caso[v.nome]) for v in criar_entradas()}
    forca = {s: 0.0 for s in SOMAS}
    for comb in itertools.product(*[list(VARIAVEIS[n][2]) for n in NOMES]):
        f = min(graus[n][t] for n, t in zip(NOMES, comb))
        if f > 0:
            s = sum(PESOS[n][t] for n, t in zip(NOMES, comb))
            forca[s] = max(forca[s], f)
    return forca


def prever(forca_soma, mapeamento):
    forca = {r: 0.0 for r in ROTULOS_SAIDA}
    for s, f in forca_soma.items():
        r = ROTULOS_SAIDA[mapeamento[s]]
        forca[r] = max(forca[r], f)
    return centroide_de_forcas(SAIDA, forca)


def kendall(a, b):
    n, conc, disc = len(a), 0, 0
    for i in range(n):
        for j in range(i + 1, n):
            x = np.sign(a[i] - a[j]) * np.sign(b[i] - b[j])
            conc += x > 0
            disc += x < 0
    return (conc - disc) / (n * (n - 1) / 2)


def mapeamentos_monotonos():
    """Todas as formas de dividir as somas 6..20 em 5 faixas crescentes (3876)."""
    for cortes in itertools.combinations_with_replacement(range(len(SOMAS) + 1), 4):
        mapa, rotulo = {}, 0
        for i, s in enumerate(SOMAS):
            while rotulo < 4 and i >= cortes[rotulo]:
                rotulo += 1
            mapa[s] = rotulo
        yield mapa


def avaliar_hipotese(casos, forcas, mapa, indices=None):
    idx = indices if indices is not None else range(len(casos))
    prev = [prever(forcas[i], mapa) for i in range(len(casos))]
    erro = np.sqrt(np.mean([(prev[i] - casos[i]["score_artigo"]) ** 2 for i in idx]))
    return prev, float(erro)


def ordem_igual(casos, prev, exp):
    ids = [i for i, c in enumerate(casos) if c["experimento"] == exp]
    art = sorted(ids, key=lambda i: -casos[i]["score_artigo"])
    nos = sorted(ids, key=lambda i: -prev[i])
    return [casos[i]["local"] for i in art] == [casos[i]["local"] for i in nos]


def rodar():
    casos = carregar_casos_artigo()
    forcas = [forca_por_soma(c) for c in casos]

    hipoteses = {}
    linear = {s: int(round((s - 6) / 14 * 4)) for s in SOMAS}
    hipoteses["Linear (soma 6..20 dividida em 5 faixas iguais)"] = linear
    picos = [4, 8, 12, 16, 20]
    proximo = {s: int(np.argmin([abs(s - p) for p in picos])) for s in SOMAS}
    hipoteses["Soma = score (rótulo com pico mais próximo da soma)"] = proximo

    # busca exaustiva — usando os 7 casos consistentes (ver inconsistência abaixo)
    consistentes = [i for i, c in enumerate(casos) if not (c["local"] == "Bandarban" and c["experimento"] == 2)]
    melhor, melhor_erro = None, 1e9
    for mapa in mapeamentos_monotonos():
        _, e = avaliar_hipotese(casos, forcas, mapa, consistentes)
        if e < melhor_erro:
            melhor, melhor_erro = mapa, e
    hipoteses["Melhor ajuste (busca em 3876 mapeamentos)"] = melhor

    for c, f in zip(casos, forcas):   # soma de pesos das regras que mais dispararam
        topo = max(f.values())
        c["somas_dominantes"] = [s for s, v in f.items() if v > 0 and v >= topo - 1e-9]
    resultado = {"casos": casos, "hipoteses": []}
    for nome, mapa in hipoteses.items():
        prev, erro_total = avaliar_hipotese(casos, forcas, mapa)
        _, erro_cons = avaliar_hipotese(casos, forcas, mapa, consistentes)
        resultado["hipoteses"].append({
            "nome": nome, "mapeamento": mapa, "previsto": prev,
            "rmse_8_casos": erro_total, "rmse_7_consistentes": erro_cons,
            "ordem_exp1_igual": ordem_igual(casos, prev, 1),
            "ordem_exp2_igual": ordem_igual(casos, prev, 2),
            "kendall_exp1": kendall([casos[i]["score_artigo"] for i in range(4)], prev[:4]),
            "kendall_exp2": kendall([casos[i]["score_artigo"] for i in range(4, 8)], prev[4:]),
        })

    # Inconsistência: Bandarban tem a MESMA entrada nos dois experimentos
    b1 = next(c for c in casos if c["local"] == "Bandarban" and c["experimento"] == 1)
    b2 = next(c for c in casos if c["local"] == "Bandarban" and c["experimento"] == 2)
    mesma = all(b1[k] == b2[k] for k in NOMES)
    resultado["inconsistencia_bandarban"] = {
        "mesma_entrada": mesma, "score_exp1": b1["score_artigo"], "score_exp2": b2["score_artigo"]}
    return resultado


if __name__ == "__main__":
    r = rodar()
    for h in r["hipoteses"]:
        print(f"\n== {h['nome']}")
        print("   mapa:", h["mapeamento"])
        print(f"   RMSE 8 casos = {h['rmse_8_casos']:.2f} | 7 consistentes = {h['rmse_7_consistentes']:.2f}")
        print(f"   ordem exp1 igual? {h['ordem_exp1_igual']} | exp2 igual? {h['ordem_exp2_igual']}")
        for c, p in zip(r["casos"], h["previsto"]):
            print(f"   exp{c['experimento']} {c['local']:<12} artigo={c['score_artigo']:5.2f}  nosso={p:5.2f}"
                  f"  somas={c['somas_dominantes']}")
    print("\nBandarban:", r["inconsistencia_bandarban"])
    Path("resultados").mkdir(exist_ok=True)
    Path("resultados/replicacao.json").write_text(json.dumps(r, indent=2, ensure_ascii=False), encoding="utf-8")
