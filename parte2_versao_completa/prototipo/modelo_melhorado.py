"""A2 + A3 — Modelo corrigido e hierárquico.

Correções (A2):
  1. "Pelo menos": beleza, segurança e infraestrutura medem quanto FALTA para o
     pedido. Passar do pedido não é punido (no artigo, |pedido - nota| punia).
  2. Orçamento relativo: folga em % do orçamento (no artigo, dólares absolutos).
  3. Tipo composto pela média (no artigo, a soma ia até 20 numa escala 0-10).
  4. Temporada fuzzy: mês vizinho da alta = meia-estação (no artigo, sim/não).

Hierarquia (A3): 3 subsistemas de 9 regras + 1 sistema final de 27 regras
= 54 regras, contra 1215 do artigo.
"""
import itertools

import numpy as np

from dados import custo_viagem
from fuzzy import SistemaMamdani, Variavel, trap, tri

ALVO_ATIVIDADE = 8      # uma atividade desejada "atende" se o destino tem nota >= 8 nela

# --- Conjuntos reutilizados -------------------------------------------------
ATENDIMENTO = {         # 0..10, onde 10 = atende totalmente o que foi pedido
    "Baixo": trap(0, 0, 4, 6.5), "Medio": tri(4, 6.5, 9), "Alto": trap(6.5, 9, 10, 10)}
FOLGA = {               # (orçamento - custo) / orçamento
    "Estoura": trap(-0.5, -0.5, -0.15, 0), "Justo": trap(-0.15, 0, 0.05, 0.25),
    "Folgado": trap(0.05, 0.25, 0.5, 0.5)}
NIVEL = {               # saída dos subsistemas / entrada do sistema final (0..10)
    "Baixa": trap(0, 0, 2, 5), "Media": tri(2, 5, 8), "Alta": trap(5, 8, 10, 10)}
SCORE = {
    "MuitoBaixo": trap(0, 0, 1, 2.5), "Baixo": tri(1, 2.5, 5), "Medio": tri(2.5, 5, 7.5),
    "Alto": tri(5, 7.5, 9), "MuitoAlto": trap(7.5, 9, 10, 10)}


def _tabela(var1, var2, tabela):
    """Transforma uma tabela 3x3 {(termo1, termo2): saida} em regras."""
    return [({var1: a, var2: b}, saida) for (a, b), saida in tabela.items()]


# --- Subsistema 1: ATRATIVIDADE (o lugar é o que eu quero ver?) -------------
TABELA_ATRATIVIDADE = {
    ("Alto", "Alto"): "Alta",   ("Alto", "Medio"): "Alta",   ("Alto", "Baixo"): "Media",
    ("Medio", "Alto"): "Media", ("Medio", "Medio"): "Media", ("Medio", "Baixo"): "Baixa",
    ("Baixo", "Alto"): "Baixa", ("Baixo", "Medio"): "Baixa", ("Baixo", "Baixo"): "Baixa"}
REGRAS_ATRATIVIDADE = _tabela("tipo", "beleza", TABELA_ATRATIVIDADE)

# --- Subsistema 2: VIABILIDADE (dá pra pagar e tem estrutura?) --------------
TABELA_VIABILIDADE = {
    ("Estoura", "Baixo"): "Baixa", ("Estoura", "Medio"): "Baixa", ("Estoura", "Alto"): "Baixa",
    ("Justo", "Baixo"): "Baixa",   ("Justo", "Medio"): "Media",   ("Justo", "Alto"): "Alta",
    ("Folgado", "Baixo"): "Media", ("Folgado", "Medio"): "Alta",  ("Folgado", "Alto"): "Alta"}
REGRAS_VIABILIDADE = _tabela("orcamento", "infraestrutura", TABELA_VIABILIDADE)

# --- Subsistema 3: BEM-ESTAR (é seguro e combina com o grupo?) --------------
TABELA_BEMESTAR = {
    ("Baixo", "Baixo"): "Baixa", ("Baixo", "Medio"): "Baixa", ("Baixo", "Alto"): "Baixa",
    ("Medio", "Baixo"): "Baixa", ("Medio", "Medio"): "Media", ("Medio", "Alto"): "Media",
    ("Alto", "Baixo"): "Media",  ("Alto", "Medio"): "Alta",   ("Alto", "Alto"): "Alta"}
REGRAS_BEMESTAR = _tabela("seguranca", "passeio", TABELA_BEMESTAR)


def _regra_final(a, v, b):
    """Regra não-compensatória: um ponto fraco não é 'pago' pelos outros."""
    niveis = [a, v, b]
    baixas, altas = niveis.count("Baixa"), niveis.count("Alta")
    if baixas >= 2:
        return "MuitoBaixo"
    if baixas == 1:
        return "Medio" if altas == 2 else "Baixo"
    return {3: "MuitoAlto", 2: "Alto", 1: "Medio", 0: "Medio"}[altas]


REGRAS_FINAL = [({"atratividade": a, "viabilidade": v, "bemestar": b}, _regra_final(a, v, b))
                for a, v, b in itertools.product(NIVEL, repeat=3)]


class ModeloMelhorado:
    def __init__(self):
        def var(nome, conj, lo=0, hi=10):
            return Variavel(nome, lo, hi, conj)
        self.atratividade = SistemaMamdani("atratividade", [var("tipo", ATENDIMENTO), var("beleza", ATENDIMENTO)],
                                           var("atratividade", NIVEL), REGRAS_ATRATIVIDADE)
        self.viabilidade = SistemaMamdani("viabilidade", [var("orcamento", FOLGA, -0.5, 0.5), var("infraestrutura", ATENDIMENTO)],
                                          var("viabilidade", NIVEL), REGRAS_VIABILIDADE)
        self.bemestar = SistemaMamdani("bemestar", [var("seguranca", ATENDIMENTO), var("passeio", ATENDIMENTO)],
                                       var("bemestar", NIVEL), REGRAS_BEMESTAR)
        self.final = SistemaMamdani("final", [var("atratividade", NIVEL), var("viabilidade", NIVEL), var("bemestar", NIVEL)],
                                    var("score", SCORE), REGRAS_FINAL)

    @property
    def n_regras(self):
        return sum(len(s.regras) for s in (self.atratividade, self.viabilidade, self.bemestar, self.final))

    @staticmethod
    def entradas(dest, pref):
        def atende(pedido, oferecido):
            return 10 - max(0.0, pedido - oferecido)
        deficits = [max(0.0, pref["acomodacao"] - dest["acomodacao"]),
                    max(0.0, pref["transporte"] - dest["transporte"])]
        deficits += [max(0.0, ALVO_ATIVIDADE - dest["atividades"].get(a, 0)) for a in pref["atividades"]]
        custo = custo_viagem(dest, pref, fuzzy=True)
        return {
            "tipo": float(np.mean([dest["tipos"][t] for t in pref["tipos"]])),
            "beleza": atende(pref["beleza"], dest["beleza"]),
            "seguranca": atende(pref["seguranca"], dest["seguranca"]),
            "infraestrutura": 10 - float(np.mean(deficits)),
            "orcamento": (pref["orcamento"] - custo) / pref["orcamento"],
            "passeio": float(dest["passeio"][pref["tipo_passeio"]]),
            "custo": custo,
        }

    def avaliar_entradas(self, e):
        atr, d1 = self.atratividade.avaliar(e)
        via, d2 = self.viabilidade.avaliar(e)
        bem, d3 = self.bemestar.avaliar(e)
        score, d4 = self.final.avaliar({"atratividade": atr, "viabilidade": via, "bemestar": bem})
        return score, {"atratividade": atr, "viabilidade": via, "bemestar": bem,
                       "regra_final": d4["disparos"][0] if d4["disparos"] else None}

    def avaliar(self, dest, pref):
        return self.avaliar_entradas(self.entradas(dest, pref))


# --- Linhas de base para comparação -----------------------------------------
PESOS_ARTIGO = {"tipo": 3, "beleza": 3, "seguranca": 5, "orcamento": 3, "infraestrutura": 3, "passeio": 3}


def soma_ponderada(e):
    """Mesmas entradas corrigidas, mas combinadas por média ponderada (pesos do artigo).
    Orçamento: -20% -> 0, 0% -> 5, +20% -> 10."""
    valores = dict(e)
    valores["orcamento"] = float(np.clip(5 + 25 * e["orcamento"], 0, 10))
    return sum(PESOS_ARTIGO[k] * valores[k] for k in PESOS_ARTIGO) / sum(PESOS_ARTIGO.values())


def filtro_booleano(dest, pref):
    """Filtro 'sim/não' sem nenhuma tolerância — o que o artigo critica."""
    return (np.mean([dest["tipos"][t] for t in pref["tipos"]]) >= 7
            and dest["beleza"] >= pref["beleza"]
            and dest["seguranca"] >= pref["seguranca"]
            and dest["acomodacao"] >= pref["acomodacao"]
            and dest["transporte"] >= pref["transporte"]
            and all(dest["atividades"].get(a, 0) >= 7 for a in pref["atividades"])
            and custo_viagem(dest, pref, fuzzy=False) <= pref["orcamento"]
            and dest["passeio"][pref["tipo_passeio"]] >= 7)
