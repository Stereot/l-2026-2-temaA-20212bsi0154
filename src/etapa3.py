"""Etapa 3 — Para onde a cadeia vai no longo prazo?

pi por três métodos (sistema linear, método das potências explícito a partir de e1, e4 e da
uniforme, autovetor à esquerda), concordância, resíduo, menor k com P^k > 0 contra o limite
de Wielandt (n-1)^2 + 1, e comparação com a frequência empírica de ocupação.
"""
# [IA] Claude Code (claude-opus-5-5) – 2026-12-03 – distribuição estacionária por três métodos e primitividade
import numpy as np
import pandas as pd

from src import dados as dd
from src import etapa2
from src import markov as mk

WIELANDT = (4 - 1) ** 2 + 1


def ocupacao_empirica(nome):
    if nome == "ES agregado":
        cont = np.zeros(4)
        for g in dd.municipios()["geocode"]:
            df, _ = dd.serie(g)
            cont += [int((df["nivel"] == k).sum()) for k in (1, 2, 3, 4)]
        return cont / cont.sum()
    geo = dd.municipios().set_index("nome").loc[nome, "geocode"]
    df, _ = dd.serie(geo)
    cont = np.array([int((df["nivel"] == k).sum()) for k in (1, 2, 3, 4)], dtype=float)
    return cont / cont.sum()


def main(Cs=None):
    if Cs is None:
        Cs = etapa2.matrizes_contagem()
    linhas = []
    for nome, C in Cs.items():
        P = mk.estimar_P(C)
        a = mk.estacionaria_sistema(P)
        c = mk.estacionaria_autovetor(P)
        its = {}
        for rot, pi0 in (("e1", [1, 0, 0, 0]), ("e4", [0, 0, 0, 1]), ("uniforme", [0.25] * 4)):
            b, n = mk.estacionaria_potencias(P, np.array(pi0, dtype=float))
            its[rot] = n
            assert np.abs(a - b).sum() < 1e-10, f"{nome}: potências ({rot}) discorda do sistema"
        assert np.abs(a - c).sum() < 1e-10, f"{nome}: autovetor discorda do sistema"
        k = mk.menor_k_positiva(P)
        emp = ocupacao_empirica(nome)
        linhas.append({
            "matriz": nome,
            **{f"pi_{i+1}": a[i] for i in range(4)},
            **{f"empirica_{i+1}": emp[i] for i in range(4)},
            "dif_L1_sistema_autovetor": float(np.abs(a - c).sum()),
            "residuo_L1": float(np.abs(a @ P - a).sum()),
            "iter_e1": its["e1"], "iter_e4": its["e4"], "iter_uniforme": its["uniforme"],
            "lambda2_modulo": float(abs(mk.espectro(P)[1])),
            "menor_k_Pk_positiva": k, "limite_wielandt": WIELANDT,
            "dist_L1_pi_empirica": float(np.abs(a - emp).sum()),
        })
    df = pd.DataFrame(linhas)
    df.to_csv(dd.TABELAS / "e3_estacionaria.csv", index=False, float_format="%.10g")
    for r in linhas:
        print(f"E3 {r['matriz']}: pi=({r['pi_1']:.4f}, {r['pi_2']:.4f}, {r['pi_3']:.4f}, {r['pi_4']:.4f}) "
              f"k={r['menor_k_Pk_positiva']} iter(e1)={r['iter_e1']} |l2|={r['lambda2_modulo']:.4f}")
    return df


if __name__ == "__main__":
    main()
# [/IA]
