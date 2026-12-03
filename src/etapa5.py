"""Etapa 5 — Quanto tempo se fica e quanto se demora a chegar?

Permanência média 1/(1 - p_ii) contra as durações observadas das corridas (sem as censuradas),
histograma das corridas no nível 4 contra a geométrica, matriz M de primeira passagem por
sistemas lineares e pela matriz fundamental Z, fórmula de Kac, e tempos empíricos de 1 -> 4 e 4 -> 1.
"""
# [IA] Claude Code (claude-opus-5-5) – 2026-12-03 – permanência, corridas, primeira passagem e Kac
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src import dados as dd  # noqa: E402
from src import etapa2  # noqa: E402
from src import markov as mk  # noqa: E402


def blocos(df):
    """Trechos contínuos (sem lacuna e com nível) da série: lista de listas de níveis."""
    out, atual = [], []
    for t in range(len(df)):
        nv = df["nivel"].iat[t]
        quebra = pd.isna(nv) or (t > 0 and not df["consecutiva"].iat[t])
        if quebra and atual:
            out.append(atual)
            atual = []
        if not pd.isna(nv):
            atual.append(int(nv))
    if atual:
        out.append(atual)
    return out


def corridas(bloco_lista):
    """Durações das corridas não censuradas: dict nível -> lista. Uma corrida é censurada
    se toca o início ou o fim de um bloco (início/fim da série ou lacuna)."""
    res = {k: [] for k in (1, 2, 3, 4)}
    for b in bloco_lista:
        i = 0
        while i < len(b):
            j = i
            while j + 1 < len(b) and b[j + 1] == b[i]:
                j += 1
            if i > 0 and j < len(b) - 1:
                res[b[i]].append(j - i + 1)
            i = j + 1
    return res


def passagens(bloco_lista, origem, destino):
    """Tempos empíricos até a primeira visita a 'destino' partindo de cada semana em 'origem'
    (cada partida conta uma vez: a partir da primeira semana de cada visita a origem), dentro do bloco."""
    tempos = []
    for b in bloco_lista:
        t = 0
        while t < len(b):
            if b[t] == origem and (t == 0 or b[t - 1] != origem):
                for u in range(t + 1, len(b)):
                    if b[u] == destino:
                        tempos.append(u - t)
                        break
            t += 1
    return tempos


def series_de(nome):
    if nome == "ES agregado":
        return [b for g in dd.municipios()["geocode"] for b in blocos(dd.serie(g)[0])]
    geo = dd.municipios().set_index("nome").loc[nome, "geocode"]
    return blocos(dd.serie(geo)[0])


def main(Cs=None):
    if Cs is None:
        Cs = etapa2.matrizes_contagem()
    perm, passa = [], []
    for nome, C in Cs.items():
        P = mk.estimar_P(C)
        pi = mk.estacionaria_sistema(P)
        M1 = mk.primeira_passagem_sistemas(P)
        M2 = mk.primeira_passagem_fundamental(P)
        assert np.abs(np.diag(M1) - 1 / pi).max() < 1e-10, f"{nome}: Kac"
        k = etapa2.chave(nome)
        pd.DataFrame(M1, index=etapa2.ROT, columns=etapa2.ROT).to_csv(dd.TABELAS / f"e5_M_{k}.csv", float_format="%.6f")
        bl = series_de(nome)
        cor = corridas(bl)
        for i in range(4):
            obs = cor[i + 1]
            perm.append({"matriz": nome, "nivel": i + 1, "permanencia_modelo": 1 / (1 - P[i, i]),
                         "media_observada": float(np.mean(obs)) if obs else np.nan, "n_corridas": len(obs)})
        t14, t41 = passagens(bl, 1, 4), passagens(bl, 4, 1)
        passa.append({"matriz": nome, "m14_modelo": M1[0, 3], "m14_empirico": float(np.mean(t14)) if t14 else np.nan, "n14": len(t14),
                      "m41_modelo": M1[3, 0], "m41_empirico": float(np.mean(t41)) if t41 else np.nan, "n41": len(t41),
                      "kac_max_erro": float(np.abs(np.diag(M1) - 1 / pi).max()),
                      "M_sistemas_menos_Z_max": float(np.abs(M1 - M2).max())})
        if nome != "ES agregado":
            obs4 = cor[4]
            if obs4:
                d = np.arange(1, max(obs4) + 1)
                p44 = P[3, 3]
                fig, ax = plt.subplots(figsize=(5, 3.2))
                ax.hist(obs4, bins=np.arange(0.5, max(obs4) + 1.5), density=True, color="0.75", edgecolor="black", label="observado")
                ax.plot(d, p44 ** (d - 1) * (1 - p44), "k--o", ms=3, label=f"geométrica (p44 = {p44:.3f})")
                ax.set_xlabel("duração da corrida no nível 4 (semanas)")
                ax.set_ylabel("frequência relativa")
                ax.set_title(f"{nome}: corridas no nível 4 (n = {len(obs4)})", fontsize=9)
                ax.legend(fontsize=7)
                fig.tight_layout()
                fig.savefig(dd.FIGURAS / f"e5_corridas_nivel4_{k}.png", dpi=200)
                plt.close(fig)
    pd.DataFrame(perm).to_csv(dd.TABELAS / "e5_permanencia.csv", index=False, float_format="%.6f")
    df = pd.DataFrame(passa)
    df.to_csv(dd.TABELAS / "e5_primeira_passagem.csv", index=False, float_format="%.6g")
    for r in passa:
        print(f"E5 {r['matriz']}: m14 {r['m14_modelo']:.1f} (emp. {r['m14_empirico']:.1f}, n={r['n14']}); "
              f"m41 {r['m41_modelo']:.1f} (emp. {r['m41_empirico']:.1f}, n={r['n41']})")
    return df


if __name__ == "__main__":
    main()
# [/IA]
