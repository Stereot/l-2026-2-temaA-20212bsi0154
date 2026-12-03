"""Etapa 2 — Como estimar a matriz e quanto confiar nela?

Matrizes de contagem C e estimativas P̂ (máxima verossimilhança) para Serra, o município
escolhido e o ES agregado (soma das contagens dos 78 municípios), com erros-padrão,
mapas de calor e o efeito da suavização de Laplace (alfa = 0,5) em pi.
"""
# [IA] Claude Code (claude-opus-5-5) – 2026-12-03 – estimação das matrizes, erros-padrão, Laplace e figuras da Etapa 2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src import dados as dd  # noqa: E402
from src import markov as mk  # noqa: E402

ALFA = 0.5
ROT = ["1", "2", "3", "4"]


def matrizes_contagem():
    """Dict nome -> C para Serra, município escolhido e ES agregado."""
    nomes = dd.municipios().set_index("geocode")["nome"]
    todos = dd.contagens_todos()
    return {
        nomes[dd.SERRA]: todos[dd.SERRA],
        nomes[dd.ESCOLHIDO]: todos[dd.ESCOLHIDO],
        "ES agregado": sum(todos.values()),
    }


def salvar_matriz(M, nome, fmt="%.6f"):
    pd.DataFrame(M, index=ROT, columns=ROT).to_csv(dd.TABELAS / nome, float_format=fmt)


def mapa(P, titulo, arquivo):
    fig, ax = plt.subplots(figsize=(4, 3.6))
    im = ax.imshow(P, cmap="Greys", vmin=0, vmax=1)
    for i in range(4):
        for j in range(4):
            ax.text(j, i, f"{P[i, j]:.3f}", ha="center", va="center", fontsize=8,
                    color="white" if P[i, j] > 0.5 else "black")
    ax.set_xticks(range(4), ROT)
    ax.set_yticks(range(4), ROT)
    ax.set_xlabel("nível na semana t+1")
    ax.set_ylabel("nível na semana t")
    ax.set_title(titulo, fontsize=9)
    fig.colorbar(im, ax=ax, fraction=0.046)
    fig.tight_layout()
    fig.savefig(dd.FIGURAS / arquivo, dpi=200)
    plt.close(fig)


def chave(nome):
    return {"ES agregado": "es"}.get(nome, nome.lower().replace(" ", "_").replace("á", "a").replace("ó", "o").replace("ç", "c").replace("ã", "a").replace("é", "e").replace("í", "i"))


def main(aud=None):
    Cs = matrizes_contagem()
    if aud is None:
        aud = pd.read_csv(dd.TABELAS / "e1_auditoria.csv")
    resumo = []
    for nome, C in Cs.items():
        k = chave(nome)
        P = mk.estimar_P(C)
        Pa = mk.estimar_P(C, ALFA)
        assert mk.e_estocastica(P) and mk.e_estocastica(Pa), f"{nome}: matriz não estocástica"
        if nome == "ES agregado":
            esperado = int(aud["transicoes_validas"].sum())
        else:
            esperado = int(aud.loc[aud.municipio == nome, "transicoes_validas"].iat[0])
        assert int(C.sum()) == esperado, f"{nome}: soma de C difere da Etapa 1"
        salvar_matriz(C, f"e2_C_{k}.csv", "%d")
        salvar_matriz(P, f"e2_P_{k}.csv")
        salvar_matriz(mk.erro_padrao(C), f"e2_erro_padrao_{k}.csv")
        salvar_matriz(Pa, f"e2_P_laplace_{k}.csv")
        mapa(P, f"{nome}: P̂ (n = {int(C.sum())} transições)", f"e2_mapa_P_{k}.png")
        pi = mk.estacionaria_sistema(P)
        pia = mk.estacionaria_sistema(Pa)
        resumo.append({
            "matriz": nome, "transicoes": int(C.sum()),
            "zeros_estruturais": int((C == 0).sum()),
            "max_desvio_soma_linhas": float(np.abs(P.sum(axis=1) - 1).max()),
            "dist_L1_pi_laplace": float(np.abs(pi - pia).sum()),
        })
    pd.DataFrame(resumo).to_csv(dd.TABELAS / "e2_resumo.csv", index=False, float_format="%.6e")
    print("E2:", "; ".join(f"{r['matriz']} n={r['transicoes']} ||pi-pi(a)||1={r['dist_L1_pi_laplace']:.2e}" for r in resumo))
    return Cs


if __name__ == "__main__":
    main()
# [/IA]
