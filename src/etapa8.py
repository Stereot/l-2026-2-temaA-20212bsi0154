"""Etapa 8 — A dinâmica é a mesma em toda parte e em todo tempo?

(a) Sazonalidade no ES agregado: P̂_A (transições que começam nas SE 1-26) e P̂_B (SE 27 em
    diante); teste de homogeneidade G2 (duas implementações) contra o quantil 0,95 da
    qui-quadrado; matriz anual A = P̂_A^26 P̂_B^26 e sua distribuição estacionária contra pi.
(b) Ordem em Serra: cadeia de 2ª ordem como cadeia de 1ª ordem em 16 estados (X_{t-1}, X_t);
    log-verossimilhanças e BIC das ordens 1 e 2; estacionária da cadeia de 16 estados e marginal em X_t.
(c) Municípios elegíveis: pi_4, |lambda2| e m14; gráfico de pi_4 contra a população do Censo 2022
    e tabela com os dez maiores pi_4.
"""
# [IA] Claude Code (claude-opus-5-5) – 2026-12-04 – Etapa 8: sazonalidade, 2ª ordem e comparação entre municípios
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import chi2  # noqa: E402

from src import dados as dd  # noqa: E402
from src import markov as mk  # noqa: E402

ROT16 = [f"({i},{j})" for i in range(1, 5) for j in range(1, 5)]


def contagens_semestre(df, primeiro):
    """C só com transições cuja semana de PARTIDA está nas SE 1-26 (primeiro=True) ou 27+."""
    sem = df["semana"].to_numpy()
    partida_ok = (sem <= 26) if primeiro else (sem >= 27)
    consec = [bool(df["consecutiva"].iat[t]) and bool(partida_ok[t - 1]) if t > 0 else False for t in range(len(df))]
    return mk.contar_transicoes(dd.niveis_lista(df), consec)


def parte_a():
    CA = np.zeros((4, 4), dtype=int)
    CB = np.zeros((4, 4), dtype=int)
    for g in dd.municipios()["geocode"]:
        df, _ = dd.serie(g)
        CA += contagens_semestre(df, True)
        CB += contagens_semestre(df, False)
    total = CA + CB
    G2, gl = mk.g2_homogeneidade([CA, CB])
    G2s, gls = mk.g2_scipy([CA, CB])
    assert abs(G2 - G2s) < 1e-6 * max(1, G2) and gl == gls, "G2: implementações discordam"
    PA, PB, P = mk.estimar_P(CA), mk.estimar_P(CB), mk.estimar_P(total)
    A = mk.potencia_quadrados(PA, 26) @ mk.potencia_quadrados(PB, 26)
    assert mk.e_estocastica(A, tol=1e-10)
    piA = mk.estacionaria_sistema(A)
    pi = mk.estacionaria_sistema(P)
    crit = chi2.ppf(0.95, gl)
    for nome, M in (("A_semestre1", PA), ("B_semestre2", PB), ("anual", A)):
        pd.DataFrame(M, index=list("1234"), columns=list("1234")).to_csv(dd.TABELAS / f"e8a_P_{nome}.csv", float_format="%.6f")
    res = {
        "transicoes_A": int(CA.sum()), "transicoes_B": int(CB.sum()),
        "G2": G2, "G2_scipy": G2s, "gl": gl, "quantil_095": crit, "p_valor": float(chi2.sf(G2, gl)),
        "rejeita_homogeneidade": bool(G2 > crit),
        **{f"pi_anual_{i+1}": piA[i] for i in range(4)},
        **{f"pi_agregada_{i+1}": pi[i] for i in range(4)},
        "dist_L1_pi_anual_pi": float(np.abs(piA - pi).sum()),
    }
    pd.DataFrame([res]).to_csv(dd.TABELAS / "e8a_sazonalidade.csv", index=False, float_format="%.10g")
    print(f"E8a: G2={G2:.2f} (scipy {G2s:.2f}), gl={gl}, crítico={crit:.2f}, rejeita={res['rejeita_homogeneidade']}")
    return res


def parte_b():
    df, _ = dd.serie(dd.SERRA)
    niv, cons = dd.niveis_lista(df), df["consecutiva"].tolist()
    T = mk.contar_segunda_ordem(niv, cons)
    P1 = mk.estimar_P(dd.contagens(df))
    P16, sem_dados = mk.matriz_16_estados(T, P1)
    assert mk.e_estocastica(P16), "P16 não é estocástica"
    for i in range(4):
        for j in range(4):
            for a in range(4):
                for b in range(4):
                    if a != j:
                        assert P16[4 * i + j, 4 * a + b] == 0, "P16 fora da estrutura (i,j)->(j,k)"
    ll = mk.loglik_ordem1_ordem2(T)
    pi16 = mk.estacionaria_sistema(P16)
    assert np.abs(pi16 @ P16 - pi16).sum() < 1e-10
    marg = pi16.reshape(4, 4).sum(axis=0)          # marginal em X_t
    pi1 = mk.estacionaria_sistema(P1)
    pd.DataFrame(P16, index=ROT16, columns=ROT16).to_csv(dd.TABELAS / "e8b_P16_serra.csv", float_format="%.6f")
    res = {**ll, "melhor_pelo_BIC": "ordem 2" if ll["bic2"] < ll["bic1"] else "ordem 1",
           "linhas_sem_dados": ";".join(f"({i},{j})" for i, j in sem_dados),
           **{f"marginal_Xt_{k+1}": marg[k] for k in range(4)},
           **{f"pi_ordem1_{k+1}": pi1[k] for k in range(4)},
           "dist_L1_marginal_pi1": float(np.abs(marg - pi1).sum())}
    pd.DataFrame([res]).to_csv(dd.TABELAS / "e8b_ordem_serra.csv", index=False, float_format="%.10g")
    pd.DataFrame({"estado": ROT16, "pi16": pi16}).to_csv(dd.TABELAS / "e8b_pi16_serra.csv", index=False, float_format="%.6f")
    print(f"E8b: BIC ordem 1 = {ll['bic1']:.1f}, ordem 2 = {ll['bic2']:.1f} (n={ll['n']}); melhor: {res['melhor_pelo_BIC']}; "
          f"linhas sem dados: {res['linhas_sem_dados'] or 'nenhuma'}")
    return res


def populacao():
    js = json.loads((dd.RAW / "censo2022_populacao_es.json").read_text(encoding="utf-8"))
    return {int(r["D1C"]): int(r["V"]) for r in js[1:]}


def parte_c(aud=None):
    if aud is None:
        aud = pd.read_csv(dd.TABELAS / "e1_auditoria.csv")
    pop = populacao()
    linhas = []
    for _, m in aud[aud["elegivel"]].iterrows():
        df, _ = dd.serie(m.geocode)
        P = mk.estimar_P(dd.contagens(df))
        if not mk.e_estocastica(P):
            continue
        pi = mk.estacionaria_sistema(P)
        M = mk.primeira_passagem_sistemas(P)
        linhas.append({"geocode": m.geocode, "municipio": m.municipio, "populacao_censo2022": pop[int(m.geocode)],
                       "transicoes": int(m.transicoes_validas), "pi4": pi[3],
                       "lambda2_modulo": float(abs(mk.espectro(P)[1])), "m14": M[0, 3]})
    df = pd.DataFrame(linhas).sort_values("pi4", ascending=False)
    df.to_csv(dd.TABELAS / "e8c_municipios.csv", index=False, float_format="%.6f")
    df.head(10).to_csv(dd.TABELAS / "e8c_top10_pi4.csv", index=False, float_format="%.6f")
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.scatter(df["populacao_censo2022"], df["pi4"], s=18, facecolors="white", edgecolors="black", label="municípios elegíveis")
    for geo, rot, mkr in ((dd.SERRA, "Serra", "s"), (dd.ESCOLHIDO, "Vitória", "D")):
        r = df[df.geocode == geo].iloc[0]
        ax.scatter(r.populacao_censo2022, r.pi4, s=60, marker=mkr, color="black", label=rot)
        ax.annotate(rot, (r.populacao_censo2022, r.pi4), textcoords="offset points", xytext=(6, 4), fontsize=8)
    ax.set_xscale("log")
    ax.set_xlabel("população residente, Censo 2022 (escala log)")
    ax.set_ylabel(r"$\pi_4$ (fração de longo prazo no nível 4)")
    ax.set_title(f"π4 por município elegível (n = {len(df)})", fontsize=9)
    ax.grid(color="0.9", lw=0.5)
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(dd.FIGURAS / "e8c_pi4_populacao.png", dpi=200)
    plt.close(fig)
    print(f"E8c: {len(df)} municípios; maior pi4: {df.iloc[0].municipio} ({df.iloc[0].pi4:.3f})")
    return df


def main(aud=None):
    a = parte_a()
    b = parte_b()
    c = parte_c(aud)
    return a, b, c


if __name__ == "__main__":
    main()
# [/IA]
