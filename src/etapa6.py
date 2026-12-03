"""Etapa 6 — Quando o amarelo acende, o vermelho virá?

(a) Nível 4 absorvente: N, t e desvio-padrão do tempo até o primeiro vermelho.
(b) Transientes {2, 3}, absorventes {1, 4}: B = NR.
(c) Conferência empírica de (b): episódios que começam na entrada em 2 vindo de 1 e terminam
    na primeira visita a 1 ou 4 (episódios cortados por lacuna ou fim da série são descartados),
    com intervalo de confiança de Wilson de 95%.
(d) N pela inversa contra a soma parcial de Neumann para K crescente.
"""
# [IA] Claude Code (claude-opus-5-5) – 2026-12-03 – cadeia absorvente, episódios empíricos e série de Neumann
import numpy as np
import pandas as pd

from src import dados as dd
from src import etapa2, etapa5
from src import markov as mk

Z95 = 1.959963984540054


def wilson(k, n):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    den = 1 + Z95 ** 2 / n
    centro = (p + Z95 ** 2 / (2 * n)) / den
    meia = Z95 * np.sqrt(p * (1 - p) / n + Z95 ** 2 / (4 * n ** 2)) / den
    return centro - meia, centro + meia


def episodios(bloco_lista):
    """Lista com o nível final (1 ou 4) de cada episódio completo."""
    fins = []
    for b in bloco_lista:
        for t in range(1, len(b)):
            if b[t] == 2 and b[t - 1] == 1:
                for u in range(t + 1, len(b)):
                    if b[u] in (1, 4):
                        fins.append(b[u])
                        break
    return fins


def main(Cs=None):
    if Cs is None:
        Cs = etapa2.matrizes_contagem()
    linhas, neum = [], []
    for nome, C in Cs.items():
        P = mk.estimar_P(C)
        a = mk.absorvente(P, [0, 1, 2], [3])
        b = mk.absorvente(P, [1, 2], [0, 3])
        assert np.allclose(a["B"].sum(axis=1), 1, atol=1e-12) and np.allclose(b["B"].sum(axis=1), 1, atol=1e-12), f"{nome}: B1 != 1"
        fins = episodios(etapa5.series_de(nome))
        n, k4 = len(fins), sum(1 for f in fins if f == 4)
        lo, hi = wilson(k4, n)
        linhas.append({
            "matriz": nome,
            **{f"t_ate_4_de_{i+1}": a["t"][i] for i in range(3)},
            **{f"dp_ate_4_de_{i+1}": float(np.sqrt(a["var"][i])) for i in range(3)},
            "B_2_para_1": b["B"][0, 0], "B_2_para_4": b["B"][0, 1],
            "B_3_para_1": b["B"][1, 0], "B_3_para_4": b["B"][1, 1],
            "episodios": n, "terminam_em_4": k4,
            "proporcao_empirica_4": k4 / n if n else np.nan, "IC95_inf": lo, "IC95_sup": hi,
            "B_dentro_do_IC": bool(n and lo <= b["B"][0, 1] <= hi),
        })
        for K in (10, 50, 100, 200, 500, 1000, 2000):
            neum.append({"matriz": nome, "K": K,
                         "erro_max_N_abs4": float(np.abs(mk.neumann(a["Q"], K) - a["N"]).max()),
                         "erro_max_N_trans23": float(np.abs(mk.neumann(b["Q"], K) - b["N"]).max())})
        pd.DataFrame(a["N"], index=["1", "2", "3"], columns=["1", "2", "3"]).to_csv(
            dd.TABELAS / f"e6_N_abs4_{etapa2.chave(nome)}.csv", float_format="%.6f")
    df = pd.DataFrame(linhas)
    df.to_csv(dd.TABELAS / "e6_absorvente.csv", index=False, float_format="%.6g")
    pd.DataFrame(neum).to_csv(dd.TABELAS / "e6_neumann.csv", index=False, float_format="%.3e")
    for r in linhas:
        print(f"E6 {r['matriz']}: B(2->4)={r['B_2_para_4']:.3f}; empírico {r['terminam_em_4']}/{r['episodios']}"
              f" = {r['proporcao_empirica_4']:.3f} IC95 [{r['IC95_inf']:.3f}, {r['IC95_sup']:.3f}]; t(1->4)={r['t_ate_4_de_1']:.1f} sem")
    return df


if __name__ == "__main__":
    main()
# [/IA]
