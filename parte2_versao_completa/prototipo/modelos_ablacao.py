"""Modelos intermediários para a ablação (isolar o efeito de cada mudança).

  M1  Artigo (regras inferidas)          modelo_original.ModeloOriginal      1215 regras
  M2  Artigo + entradas corrigidas       ModeloArtigoEntradasCorrigidas      1215 regras
      -> mesma lógica de regras do M1 (soma de pesos), mesmo nº de termos;
         só muda o cálculo das entradas (A2).
  M3  Plano equivalente                  ModeloPlano                          729 regras
      -> entradas corrigidas, 3 termos por entrada, e o MESMO conhecimento do
         modelo hierárquico, escrito como uma única base de regras (sem etapas
         intermediárias).
  M4  Hierárquico                        modelo_melhorado.ModeloMelhorado      54 regras

M1 -> M2 mede o efeito das correções de entrada.
M2 -> M3 mede o efeito de trocar a lógica das regras (soma de pesos -> regras
         não-compensatórias).
M3 -> M4 mede o custo da hierarquia em si (mesmo conhecimento, menos regras,
         mas com defuzzificação nas etapas intermediárias).
"""
import itertools

from fuzzy import SistemaMamdani, Variavel, gauss, gauss_ombro_esquerdo
from modelo_melhorado import (ATENDIMENTO, FOLGA, SCORE, TABELA_ATRATIVIDADE, TABELA_BEMESTAR,
                              TABELA_VIABILIDADE, ModeloMelhorado, _regra_final)
from modelo_original import MAPEAMENTO_AJUSTADO, SAIDA, criar_entradas, gerar_regras

# --- M2: termos na mesma quantidade do artigo, mas sobre as entradas corrigidas
# (ordem: do pior para o melhor, pois o peso = posição)
VARIAVEIS_CORRIGIDAS = {
    "tipo": (0, 10, {"Baixo": ATENDIMENTO["Baixo"], "Medio": ATENDIMENTO["Medio"], "Alto": ATENDIMENTO["Alto"]}),
    "beleza": (0, 10, {"Baixo": ATENDIMENTO["Baixo"], "Medio": ATENDIMENTO["Medio"], "Alto": ATENDIMENTO["Alto"]}),
    "seguranca": (0, 10, {   # espelho das gaussianas do artigo: atendimento = 10 - falta
        "ExtremamenteInseguro": gauss_ombro_esquerdo(2, 0.7), "AltamenteInseguro": gauss(4, 0.7),
        "ModeradamenteSeguro": gauss(6, 0.7), "AltamenteSeguro": gauss(8, 0.7),
        "ExtremamenteSeguro": gauss(10, 0.7)}),
    "orcamento": (-0.5, 0.5, {"Estoura": FOLGA["Estoura"], "Justo": FOLGA["Justo"], "Folgado": FOLGA["Folgado"]}),
    "infraestrutura": (0, 10, {"Baixo": ATENDIMENTO["Baixo"], "Medio": ATENDIMENTO["Medio"], "Alto": ATENDIMENTO["Alto"]}),
    "passeio": (0, 10, {"Baixo": ATENDIMENTO["Baixo"], "Medio": ATENDIMENTO["Medio"], "Alto": ATENDIMENTO["Alto"]}),
}


class ModeloArtigoEntradasCorrigidas:
    def __init__(self):
        self.sistema = SistemaMamdani("m2", criar_entradas(VARIAVEIS_CORRIGIDAS), SAIDA,
                                      gerar_regras(MAPEAMENTO_AJUSTADO, VARIAVEIS_CORRIGIDAS))

    @property
    def n_regras(self):
        return len(self.sistema.regras)

    def avaliar_entradas(self, e):
        return self.sistema.avaliar(e)

    def avaliar(self, dest, pref):
        return self.sistema.avaliar(ModeloMelhorado.entradas(dest, pref))


# --- M3: o conhecimento do hierárquico "achatado" em uma única base de regras
def regras_planas():
    termos = list(ATENDIMENTO)
    regras = []
    for tipo, beleza, orc, infra, seg, passeio in itertools.product(termos, termos, FOLGA, termos, termos, termos):
        a = TABELA_ATRATIVIDADE[(tipo, beleza)]
        v = TABELA_VIABILIDADE[(orc, infra)]
        b = TABELA_BEMESTAR[(seg, passeio)]
        regras.append(({"tipo": tipo, "beleza": beleza, "orcamento": orc, "infraestrutura": infra,
                        "seguranca": seg, "passeio": passeio}, _regra_final(a, v, b)))
    return regras


class ModeloPlano:
    def __init__(self):
        entradas = [Variavel(n, 0, 10, ATENDIMENTO) for n in ("tipo", "beleza", "infraestrutura", "seguranca", "passeio")]
        entradas.append(Variavel("orcamento", -0.5, 0.5, FOLGA))
        self.sistema = SistemaMamdani("m3", entradas, Variavel("score", 0, 10, SCORE), regras_planas())

    @property
    def n_regras(self):
        return len(self.sistema.regras)

    def avaliar_entradas(self, e):
        return self.sistema.avaliar(e)

    def avaliar(self, dest, pref):
        return self.sistema.avaliar(ModeloMelhorado.entradas(dest, pref))
