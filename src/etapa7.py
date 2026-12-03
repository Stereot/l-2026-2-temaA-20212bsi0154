"""Etapa 7 — A matriz prevê bem o que não viu?

P̂_treino com transições de 2015-2022 (transições cuja semana de chegada é <= 2022);
teste em 2023-2025 para h in {1, 4, 8}: previsão p = e_{X_t} P̂_treino^h, comparada com
persistência (e_{X_t}) e climatologia (pi_treino) pela pontuação de Brier multicategoria e pela
pontuação logarítmica (piso 1e-6). Só entram pares (t, t+h) sem lacuna entre t e t+h.
"""
# [IA] Claude Code (claude-opus-5-5) – 2026-12-03 – validação fora da amostra (Brier e log)
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src import dados as dd  # noqa: E402
from src import markov as mk  # noqa: E402

HS = (1, 4, 8)
PISO = 1e-6
ANO_FIM_TREINO = 2022


def preparar(geocode):
    df, _ = dd.serie(geocode)
    # índice de bloco contínuo: muda a cada lacuna
    df["bloco"] = (~df["consecutiva"]).cumsum()
    return df


def treino(df):
    tr = df[df["ano"] <= ANO_FIM_TREINO]
    C = dd.contagens(tr)
    return mk.estimar_P(C), C


def avaliar(df, P):
    pi = mk.estacionaria_sistema(P)
    Ph = {h: mk.potencia_quadrados(P, h) for h in HS}
    res, prev24 = [], []
    for h in HS:
        notas = {m: {"brier": [], "log": []} for m in ("cadeia", "persistencia", "climatologia")}
        for t in range(len(df) - h):
            if df["ano"].iat[t] < ANO_FIM_TREINO + 1:
                continue
            a, b = df["nivel"].iat[t], df["nivel"].iat[t + h]
            if pd.isna(a) or pd.isna(b) or df["bloco"].iat[t] != df["bloco"].iat[t + h]:
                continue
            a, b = int(a), int(b)
            alvo = np.eye(4)[b - 1]
            ps = {"cadeia": Ph[h][a - 1], "persistencia": np.eye(4)[a - 1], "climatologia": pi}
            for m, p in ps.items():
                assert abs(p.sum() - 1) < 1e-12
                notas[m]["brier"].append(float(((p - alvo) ** 2).sum()))
                notas[m]["log"].append(float(-np.log(max(p[b - 1], PISO))))
            if h == 4 and df["ano"].iat[t + h] == 2024:
                prev24.append({"data_alvo": df["data"].iat[t + h], "p4": Ph[h][a - 1][3], "observado": b})
        for m, d in notas.items():
            res.append({"h": h, "metodo": m, "n": len(d["brier"]),
                        "brier": float(np.mean(d["brier"])), "log": float(np.mean(d["log"]))})
    return pd.DataFrame(res), pd.DataFrame(prev24)


def main():
    nomes = dd.municipios().set_index("geocode")["nome"]
    tabelas = []
    fig, eixos = plt.subplots(2, 1, figsize=(9, 5), sharex=True)
    for ax, g in zip(eixos, (dd.SERRA, dd.ESCOLHIDO)):
        df = preparar(g)
        P, C = treino(df)
        assert mk.e_estocastica(P), f"{nomes[g]}: P_treino não estocástica"
        tab, p24 = avaliar(df, P)
        tab.insert(0, "municipio", nomes[g])
        tabelas.append(tab)
        ax.plot(p24["data_alvo"], p24["p4"], "k-", lw=1, label="P(nível 4) prevista, h = 4")
        ax2 = ax.twinx()
        ax2.step(p24["data_alvo"], p24["observado"], where="post", color="0.5", ls="--", lw=1, label="nível observado")
        ax2.set_yticks([1, 2, 3, 4])
        ax2.set_ylabel("nível observado")
        ax.set_ylim(0, 1)
        ax.set_ylabel("probabilidade")
        ax.set_title(f"{nomes[g]} — 2024", fontsize=9)
        h1, l1 = ax.get_legend_handles_labels()
        h2, l2 = ax2.get_legend_handles_labels()
        ax.legend(h1 + h2, l1 + l2, fontsize=7, loc="upper right")
    fig.tight_layout()
    fig.savefig(dd.FIGURAS / "e7_previsao_2024.png", dpi=200)
    plt.close(fig)
    out = pd.concat(tabelas, ignore_index=True)
    out.to_csv(dd.TABELAS / "e7_pontuacoes.csv", index=False, float_format="%.6f")
    for _, r in out[out.metodo == "cadeia"].iterrows():
        print(f"E7 {r.municipio} h={r.h}: Brier cadeia {r.brier:.3f} (n={r.n})")
    return out


if __name__ == "__main__":
    main()
# [/IA]
