"""Motor de inferência fuzzy Mamdani, escrito do zero (só usa numpy).

Escolhemos não usar bibliotecas prontas (MATLAB / scikit-fuzzy) para que cada
passo — fuzzificação, regras, agregação e defuzzificação — fique visível.
"""
import numpy as np


# ---------------------------------------------------------------------------
# Funções de pertinência (cada uma devolve uma função x -> grau em [0, 1])
# ---------------------------------------------------------------------------
def trap(a, b, c, d):
    """Trapézio a-b-c-d. Se a == b (ou c == d) vira "ombro" (fica em 1 até a borda)."""
    def f(x):
        x = np.asarray(x, dtype=float)
        sobe = np.ones_like(x) if b == a else np.clip((x - a) / (b - a), 0, 1)
        desce = np.ones_like(x) if d == c else np.clip((d - x) / (d - c), 0, 1)
        return np.minimum(sobe, desce)
    return f


def tri(a, b, c):
    """Triângulo a-b-c (caso particular do trapézio)."""
    return trap(a, b, b, c)


def gauss(centro, sigma):
    def f(x):
        x = np.asarray(x, dtype=float)
        return np.exp(-((x - centro) ** 2) / (2 * sigma ** 2))
    return f


def gauss_ombro_direito(centro, sigma):
    """Gaussiana que sobe até `centro` e depois fica em 1 (ex.: 'Extremamente Inseguro')."""
    g = gauss(centro, sigma)

    def f(x):
        x = np.asarray(x, dtype=float)
        return np.where(x >= centro, 1.0, g(x))
    return f


def gauss_ombro_esquerdo(centro, sigma):
    """Fica em 1 até `centro` e depois desce como gaussiana."""
    g = gauss(centro, sigma)

    def f(x):
        x = np.asarray(x, dtype=float)
        return np.where(x <= centro, 1.0, g(x))
    return f


# ---------------------------------------------------------------------------
# Variável linguística e sistema Mamdani
# ---------------------------------------------------------------------------
class Variavel:
    def __init__(self, nome, minimo, maximo, termos, pontos=1001):
        self.nome = nome
        self.minimo, self.maximo = minimo, maximo
        self.termos = termos                      # {"Alto": funcao, ...}
        self.universo = np.linspace(minimo, maximo, pontos)

    def fuzzificar(self, x):
        x = float(np.clip(x, self.minimo, self.maximo))
        return {t: float(f(x)) for t, f in self.termos.items()}


class SistemaMamdani:
    """Regras no formato ({"var": "Termo", ...}, "TermoDeSaida"). AND = mínimo,
    agregação = máximo, defuzzificação = centróide."""

    def __init__(self, nome, entradas, saida, regras):
        self.nome = nome
        self.entradas = {v.nome: v for v in entradas}
        self.saida = saida
        self.regras = regras
        self._curvas_saida = {t: f(saida.universo) for t, f in saida.termos.items()}

    def avaliar(self, valores):
        graus = {n: v.fuzzificar(valores[n]) for n, v in self.entradas.items()}
        forca = {t: 0.0 for t in self.saida.termos}
        disparos = []
        for antecedente, consequente in self.regras:
            f = min(graus[var][termo] for var, termo in antecedente.items())
            if f > 0:
                disparos.append((f, antecedente, consequente))
                if f > forca[consequente]:
                    forca[consequente] = f
        y = self.saida.universo
        agregado = np.zeros_like(y)
        for termo, curva in self._curvas_saida.items():
            if forca[termo] > 0:
                agregado = np.maximum(agregado, np.minimum(forca[termo], curva))
        if agregado.sum() == 0:            # nenhuma regra disparou
            valor = self.saida.minimo
        else:
            valor = float((y * agregado).sum() / agregado.sum())
        disparos.sort(key=lambda d: -d[0])
        return valor, {"graus": graus, "forca_saida": forca, "disparos": disparos[:5]}


def centroide_de_forcas(saida, forca):
    """Defuzzifica diretamente a partir das forças por termo de saída (usado na replicação)."""
    y = saida.universo
    agregado = np.zeros_like(y)
    for termo, f in saida.termos.items():
        if forca.get(termo, 0) > 0:
            agregado = np.maximum(agregado, np.minimum(forca[termo], f(y)))
    if agregado.sum() == 0:
        return saida.minimo
    return float((y * agregado).sum() / agregado.sum())
