"""Leitura dos dados e cálculo do custo da viagem (temporada crisp x fuzzy)."""
import json
from pathlib import Path

PASTA = Path(__file__).parent / "dados"


def carregar_destinos():
    return json.loads((PASTA / "destinos.json").read_text(encoding="utf-8"))["destinos"]


def carregar_membros():
    return json.loads((PASTA / "preferencias.json").read_text(encoding="utf-8"))["membros"]


def carregar_casos_artigo():
    return json.loads((PASTA / "casos_artigo.json").read_text(encoding="utf-8"))["casos"]


def grau_alta_temporada(mes, meses_alta, fuzzy=True):
    """Artigo: alta temporada é sim/não. Melhoria: o mês vizinho a um mês de alta
    é 'meia-estação' (grau 0,5)."""
    if mes in meses_alta:
        return 1.0
    if not fuzzy:
        return 0.0
    vizinhos = {(m % 12) + 1 for m in meses_alta} | {((m - 2) % 12) + 1 for m in meses_alta}
    return 0.5 if mes in vizinhos else 0.0


def custo_viagem(dest, pref, fuzzy=True):
    """Custo = diária por pessoa (do estilo escolhido) x dias x pessoas, com acréscimo
    proporcional ao grau de alta temporada."""
    base = dest["diaria"][pref["estilo"]] * pref["dias"] * pref["pessoas"]
    mu = grau_alta_temporada(pref["mes"], dest["meses_alta"], fuzzy)
    return base * (1 + (dest["fator_alta"] - 1) * mu)
