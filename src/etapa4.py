"""Etapa 4 — Por quanto tempo o presente informa o futuro?

Espectro, |lambda2| e meia-vida; P̂^52 por quadrados sucessivos e por V Lambda^52 V^-1, com a
norma-1 da diferença e kappa_1(V); conferência traço = soma e det = produto dos autovalores;
gráfico de ||e_i P̂^n - pi||_1 em escala log com a reta C|lambda2|^n.
"""
# [IA] Claude Code (claude-opus-5-5) – 2026-12-03 – espectro, diagonalização, condicionamento e convergência
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src import dados as dd  # noqa: E402
from src import etapa2  # noqa: E402
from src import markov as mk  # noqa: E402

N_MAX = 60
ESTILOS = [("-", "o"), ("--", "s"), ("-.", "^"), (":", "D")]


def main(Cs=None):
    if Cs is None:
        Cs = etapa2.matrizes_contagem()
    linhas = []
    fig, eixos = plt.subplots(1, len(Cs), figsize=(4.2 * len(Cs), 3.6), sharey=True)
    for ax, (nome, C) in zip(eixos, Cs.items()):
        P = mk.estimar_P(C)
        w = mk.espectro(P)
        assert abs(w.sum() - np.trace(P)) < 1e-10, f"{nome}: traço"
        assert abs(np.prod(w) - np.linalg.det(P)) < 1e-10, f"{nome}: determinante"
        A = mk.potencia_quadrados(P, 52)
        B, kappa = mk.potencia_diagonal(P, 52)
        pi = mk.estacionaria_sistema(P)
        lam2 = abs(w[1])
        linhas.append({
            "matriz": nome,
            **{f"lambda_{i+1}": f"{w[i]:.6g}" for i in range(4)},
            "complexos": bool(np.any(np.abs(np.imag(w)) > 1e-12)),
            "lambda2_modulo": lam2, "meia_vida_semanas": mk.meia_vida(P),
            "traco_menos_soma": float(abs(w.sum() - np.trace(P))),
            "det_menos_produto": float(abs(np.prod(w) - np.linalg.det(P))),
            "norma1_P52_quadrados_menos_diag": float(np.abs(A - B).sum()),
            "kappa1_V": kappa,
        })
        ns = np.arange(0, N_MAX + 1)
        for i in range(4):
            e = np.eye(4)[i]
            dist = [np.abs(e @ mk.potencia_quadrados(P, int(n)) - pi).sum() for n in ns]
            ls, mkr = ESTILOS[i]
            ax.semilogy(ns, dist, color="black", ls=ls, marker=mkr, markevery=6, ms=4, lw=0.9, label=f"início no nível {i+1}")
        Cref = max(np.abs(np.eye(4)[i] - pi).sum() for i in range(4))
        ax.semilogy(ns, Cref * lam2 ** ns, color="0.55", lw=2, label=r"$C\,|\lambda_2|^n$")
        ax.set_title(f"{nome} (|λ2| = {lam2:.3f})", fontsize=9)
        ax.set_xlabel("n (semanas)")
        ax.grid(color="0.9", lw=0.5)
    eixos[0].set_ylabel(r"$\|e_i \hat P^n - \pi\|_1$")
    eixos[0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(dd.FIGURAS / "e4_convergencia.png", dpi=200)
    plt.close(fig)
    df = pd.DataFrame(linhas)
    df.to_csv(dd.TABELAS / "e4_espectro.csv", index=False, float_format="%.10g")
    for r in linhas:
        print(f"E4 {r['matriz']}: |l2|={r['lambda2_modulo']:.4f} meia-vida={r['meia_vida_semanas']:.2f} sem "
              f"kappa1(V)={r['kappa1_V']:.2f} dif(P^52)={r['norma1_P52_quadrados_menos_diag']:.1e}")
    return df


if __name__ == "__main__":
    main()
# [/IA]
