"""Modelo do artigo (Khan et al., 2017) com REGRAS INFERIDAS.

O que vem do artigo: as 6 variáveis, as equações de entrada, as funções de
pertinência, os pesos de cada termo (1 a 3; segurança 1 a 5) e a saída 0-20.
O que NÃO vem do artigo: o consequente de cada uma das 1215 regras, que não foi
publicado. Nossa hipótese (a leitura mais direta do texto): soma dos pesos do
antecedente -> termo de saída, em faixas iguais. replicacao.py mostra que essa
hipótese não reproduz exatamente os números publicados.
"""
import itertools

from dados import custo_viagem
from fuzzy import SistemaMamdani, Variavel, gauss, gauss_ombro_direito, trap, tri

CAMBIO = 5.5   # R$ por US$: o artigo trabalha em dólares, com orçamento entre -500 e 500

# Termos de cada variável, do pior para o melhor, com o peso descrito no artigo
VARIAVEIS = {
    "tipo": (0, 10, {
        "BaixaSimilaridade": trap(6, 7, 10, 10),
        "SimilaridadeModerada": trap(3, 4, 6, 7),
        "AltaSimilaridade": trap(0, 0, 3, 4)}),
    "beleza": (0, 10, {
        "BaixaSimilaridade": trap(2, 3, 10, 10),
        "SimilaridadeModerada": tri(1, 2, 3),
        "AltaSimilaridade": trap(0, 0, 1, 2)}),
    "seguranca": (0, 10, {
        "ExtremamenteInseguro": gauss_ombro_direito(8, 0.7),
        "AltamenteInseguro": gauss(6, 0.7),
        "ModeradamenteSeguro": gauss(4, 0.7),
        "AltamenteSeguro": gauss(2, 0.7),
        "ExtremamenteSeguro": gauss(0, 0.7)}),
    "orcamento": (-500, 500, {
        "Inacessivel": trap(-500, -500, -500, -100),
        "ModeradamenteAcessivel": tri(-200, 0, 200),
        "AltamenteAcessivel": trap(100, 500, 500, 500)}),
    "infraestrutura": (0, 10, {
        "Baixa": trap(6, 7, 10, 10),
        "Media": trap(3, 4, 6, 7),
        "Alta": trap(0, 0, 3, 4)}),
    "passeio": (0, 10, {
        "PoucoCompativel": trap(0, 0, 3, 4),
        "Compativel": trap(3, 4, 6, 7),
        "PerfeitamenteCompativel": trap(6, 7, 10, 10)}),
}
# peso = posição do termo na lista (pior = 1)
PESOS = {v: {t: i + 1 for i, t in enumerate(termos)} for v, (_, _, termos) in VARIAVEIS.items()}

ROTULOS_SAIDA = ["MuitoBaixo", "Baixo", "Medio", "Alto", "MuitoAlto"]
SAIDA = Variavel("score", 0, 20, {
    "MuitoBaixo": tri(0, 4, 8), "Baixo": tri(4, 8, 12), "Medio": tri(8, 12, 16),
    "Alto": tri(12, 16, 20), "MuitoAlto": tri(16, 20, 24)})

# Mapeamento soma-dos-pesos (6..20) -> índice do rótulo de saída: faixas iguais.
# replicacao.py testou os 3876 mapeamentos crescentes possíveis e nenhum ajustou
# melhor os scores do artigo do que este (mais simples).
MAPEAMENTO_AJUSTADO = {s: int(round((s - 6) / 14 * 4)) for s in range(6, 21)}


def criar_entradas(variaveis=VARIAVEIS):
    return [Variavel(n, lo, hi, termos) for n, (lo, hi, termos) in variaveis.items()]


def gerar_regras(mapeamento, variaveis=VARIAVEIS):
    """Uma regra por combinação de termos; consequente = soma dos pesos (pior termo = 1)."""
    nomes = list(variaveis)
    pesos = {v: {t: i + 1 for i, t in enumerate(variaveis[v][2])} for v in nomes}
    regras = []
    for combinacao in itertools.product(*[list(variaveis[n][2]) for n in nomes]):
        soma = sum(pesos[n][t] for n, t in zip(nomes, combinacao))
        regras.append((dict(zip(nomes, combinacao)), ROTULOS_SAIDA[mapeamento[soma]]))
    return regras


class ModeloOriginal:
    def __init__(self, mapeamento=MAPEAMENTO_AJUSTADO):
        self.sistema = SistemaMamdani("original", criar_entradas(), SAIDA, gerar_regras(mapeamento))

    @property
    def n_regras(self):
        return len(self.sistema.regras)

    @staticmethod
    def entradas(dest, pref):
        """Equações do artigo (diferença absoluta; tipo composto somado; temporada sim/não)."""
        if len(pref["tipos"]) == 1:
            tipo = 10 - dest["tipos"][pref["tipos"][0]]
        else:
            tipo = 10 * len(pref["tipos"]) - sum(dest["tipos"][t] for t in pref["tipos"])
        exigido = pref["acomodacao"] + pref["transporte"] + 10 * len(pref["atividades"])
        oferecido = (dest["acomodacao"] + dest["transporte"]
                     + sum(dest["atividades"].get(a, 0) for a in pref["atividades"]))
        custo = custo_viagem(dest, pref, fuzzy=False)
        return {
            "tipo": tipo,
            "beleza": abs(pref["beleza"] - dest["beleza"]),
            "seguranca": abs(pref["seguranca"] - dest["seguranca"]),
            "orcamento": (pref["orcamento"] - custo) / CAMBIO,
            "infraestrutura": abs(exigido - oferecido),
            "passeio": dest["passeio"][pref["tipo_passeio"]],
        }

    def avaliar_entradas(self, entradas):
        return self.sistema.avaliar(entradas)

    def avaliar(self, dest, pref):
        score, det = self.sistema.avaliar(self.entradas(dest, pref))
        return score, det
