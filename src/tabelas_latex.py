"""Gera as tabelas do relatório em LaTeX (results/latex/*.tex) a partir dos CSV de results/tabelas.

Assim, cada número das tabelas do relatório é rastreável a um arquivo de results/.
Formato: vírgula decimal, no máximo seis casas, pacote booktabs.
"""
# [IA] Claude Code (claude-opus-5-5) – 2026-12-04 – tabelas LaTeX geradas dos resultados
from pathlib import Path

import numpy as np
import pandas as pd

from src import dados as dd

SAIDA = dd.RAIZ / "results" / "latex"
FONTE = r"\fonte{Elaborada pelos autores a partir de dados do InfoDengue.}"
NOMES = {"serra": "Serra", "vitoria": "Vitória", "es": "ES agregado"}


def f(x, d=4):
    if isinstance(x, str):
        return x
    if pd.isna(x):
        return "--"
    if float(x).is_integer() and d == 0:
        return f"{int(x)}"
    return f"{x:.{d}f}".replace(".", "{,}")


def tabela(nome, legenda, rotulo, cab, linhas, alinh=None, nota=None):
    alinh = alinh or "l" + "r" * (len(cab) - 1)
    corpo = "\n".join(" & ".join(l) + r" \\" for l in linhas)
    txt = rf"""\begin{{table}}[htbp]
\centering
\caption{{{legenda}}}
\label{{{rotulo}}}
\begin{{adjustbox}}{{max width=\textwidth}}
\begin{{tabular}}{{{alinh}}}
\toprule
{" & ".join(cab)} \\
\midrule
{corpo}
\bottomrule
\end{{tabular}}
\end{{adjustbox}}
{FONTE if nota is None else nota}
\end{{table}}
"""
    (SAIDA / f"{nome}.tex").write_text(txt, encoding="utf-8")


def t_e1():
    a = pd.read_csv(dd.TABELAS / "e1_auditoria.csv")
    linhas = []
    for geo in (dd.SERRA, dd.ESCOLHIDO):
        r = a[a.geocode == geo].iloc[0]
        linhas.append([r.municipio] + [f(r[c], 0) for c in ("semanas_observadas", "lacunas", "duplicatas", "transicoes_validas", "nivel_1", "nivel_2", "nivel_3", "nivel_4")])
    s = a.sum(numeric_only=True)
    linhas.append(["ES (78 municípios)"] + [f(s[c], 0) for c in ("semanas_observadas", "lacunas", "duplicatas", "transicoes_validas", "nivel_1", "nivel_2", "nivel_3", "nivel_4")])
    tabela("t_e1_auditoria", "Auditoria dos dados (2015--2025): semanas, lacunas, duplicatas, transições válidas e semanas por nível",
           "tab:e1", ["Unidade", "Semanas", "Lacunas", "Dupl.", "Trans.", "N1", "N2", "N3", "N4"], linhas)


    c = pd.read_csv(dd.TABELAS / "e1_conferencia_canal2.csv")
    s, v = (c[c.geocode == g].reset_index(drop=True) for g in (dd.SERRA, dd.ESCOLHIDO))
    linhas = [[str(s.SE[i]), str(s.nivel_api[i]), str(s.nivel_site[i]), str(v.SE[i]), str(v.nivel_api[i]), str(v.nivel_site[i])] for i in range(len(s))]
    tabela("t_e1_canal2", "Conferência das semanas sorteadas (semente 2026): nível nos dados congelados (API) e no site do InfoDengue",
           "tab:e1-canal2", ["Serra: SE", "API", "Site", "Vitória: SE", "API", "Site"], linhas, "lrrlrr")


def t_e2():
    for k, nome in NOMES.items():
        P = pd.read_csv(dd.TABELAS / f"e2_P_{k}.csv", index_col=0).to_numpy()
        E = pd.read_csv(dd.TABELAS / f"e2_erro_padrao_{k}.csv", index_col=0).to_numpy()
        C = pd.read_csv(dd.TABELAS / f"e2_C_{k}.csv", index_col=0).to_numpy()
        linhas = [[f"{i+1} ($n_{i+1}={C[i].sum()}$)"] + [f"{f(P[i, j])} ({f(E[i, j])})" for j in range(4)] for i in range(4)]
        tabela(f"t_e2_P_{k}", f"Matriz de transição estimada $\\hat P$ de {nome}, com erros-padrão entre parênteses",
               f"tab:e2-{k}", ["De $\\backslash$ para", "1", "2", "3", "4"], linhas)


def t_e3():
    d = pd.read_csv(dd.TABELAS / "e3_estacionaria.csv")
    linhas = []
    for _, r in d.iterrows():
        linhas.append([r.matriz] + [f(r[f"pi_{i}"]) for i in range(1, 5)] + [f(r.iter_e1, 0), f(r.iter_e4, 0), f(r.iter_uniforme, 0), f(r.menor_k_Pk_positiva, 0)])
        linhas.append(["\\quad frequência empírica"] + [f(r[f"empirica_{i}"]) for i in range(1, 5)] + ["", "", "", ""])
    tabela("t_e3_pi", "Distribuição estacionária $\\pi$, frequência empírica, iterações do método das potências (a partir de $e_1$, $e_4$ e da uniforme) e menor $k$ com $\\hat P^k>0$",
           "tab:e3", ["Matriz", "$\\pi_1$", "$\\pi_2$", "$\\pi_3$", "$\\pi_4$", "it. $e_1$", "it. $e_4$", "it. unif.", "$k$"], linhas)


def t_e4():
    d = pd.read_csv(dd.TABELAS / "e4_espectro.csv")
    linhas = []
    for _, r in d.iterrows():
        lam = [complex(str(r[f"lambda_{i}"]).replace("+-", "-")) for i in range(1, 5)]
        txt = [(f(z.real) if abs(z.imag) < 1e-12 else f"{f(z.real)} $\\pm$ {f(abs(z.imag))}i") for z in lam]
        if abs(lam[1].imag) > 1e-12:
            txt = [txt[0], txt[1], "(conjugado)", txt[3]]
        linhas.append([r.matriz] + txt + [f(r.lambda2_modulo), f(r.meia_vida_semanas, 2), f(r.kappa1_V, 2)])
    tabela("t_e4_espectro", "Autovalores de $\\hat P$, $|\\lambda_2|$, meia-vida $n_{1/2}$ (semanas) e número de condição $\\kappa_1(V)$",
           "tab:e4", ["Matriz", "$\\lambda_1$", "$\\lambda_2$", "$\\lambda_3$", "$\\lambda_4$", "$|\\lambda_2|$", "$n_{1/2}$", "$\\kappa_1(V)$"], linhas)


def t_e5():
    p = pd.read_csv(dd.TABELAS / "e5_permanencia.csv")
    linhas = []
    for m in p.matriz.unique():
        s = p[p.matriz == m]
        linhas.append([m] + [f"{f(r.permanencia_modelo, 2)} / {f(r.media_observada, 2)} ({int(r.n_corridas)})" for _, r in s.iterrows()])
    tabela("t_e5_permanencia", "Permanência média $1/(1-\\hat p_{ii})$ (modelo) / duração média observada das corridas não censuradas (número de corridas), em semanas",
           "tab:e5-perm", ["Matriz", "Nível 1", "Nível 2", "Nível 3", "Nível 4"], linhas)
    q = pd.read_csv(dd.TABELAS / "e5_primeira_passagem.csv")
    linhas = [[r.matriz, f(r.m14_modelo, 2), f"{f(r.m14_empirico, 2)} ({int(r.n14)})", f(r.m41_modelo, 2), f"{f(r.m41_empirico, 2)} ({int(r.n41)})"] for _, r in q.iterrows()]
    tabela("t_e5_passagem", "Tempos médios de primeira passagem (semanas): modelo e média empírica (número de partidas)",
           "tab:e5-pass", ["Matriz", "$m_{14}$", "empírico", "$m_{41}$", "empírico"], linhas)


def t_e6():
    d = pd.read_csv(dd.TABELAS / "e6_absorvente.csv")
    linhas = []
    for _, r in d.iterrows():
        linhas.append([r.matriz, f"{f(r.t_ate_4_de_1, 1)} ({f(r.dp_ate_4_de_1, 1)})", f"{f(r.t_ate_4_de_2, 1)} ({f(r.dp_ate_4_de_2, 1)})",
                       f"{f(r.t_ate_4_de_3, 1)} ({f(r.dp_ate_4_de_3, 1)})", f(r.B_2_para_4, 3),
                       f"{int(r.terminam_em_4)}/{int(r.episodios)} = {f(r.proporcao_empirica_4, 3)}", f"[{f(r.IC95_inf, 3)}; {f(r.IC95_sup, 3)}]"])
    tabela("t_e6", "Tempo médio até o primeiro nível 4 (desvio-padrão) a partir de cada nível; probabilidade $B_{2\\to 4}$ de chegar ao vermelho antes do verde e proporção empírica com IC de 95\\% (Wilson)",
           "tab:e6", ["Matriz", "de 1", "de 2", "de 3", "$B_{2\\to4}$", "empírico", "IC 95\\%"], linhas)


def t_e7():
    d = pd.read_csv(dd.TABELAS / "e7_pontuacoes.csv")
    linhas = []
    for (mun, h), s in d.groupby(["municipio", "h"], sort=False):
        v = {r.metodo: r for _, r in s.iterrows()}
        linhas.append([mun, f(h, 0)] + [f"{f(v[m].brier, 3)} / {f(v[m].log, 3)}" for m in ("cadeia", "persistencia", "climatologia")])
    tabela("t_e7", "Pontuação de Brier / pontuação logarítmica no teste (2023--2025); menor é melhor",
           "tab:e7", ["Município", "$h$", "Cadeia", "Persistência", "Climatologia"], linhas)


def t_e8():
    a = pd.read_csv(dd.TABELAS / "e8a_sazonalidade.csv").iloc[0]
    linhas = [["$G^2$ (implementação própria)", f(a.G2, 2)], ["$G^2$ (\\texttt{scipy.stats})", f(a.G2_scipy, 2)],
              ["graus de liberdade", f(a.gl, 0)], ["quantil 0,95 da $\\chi^2$", f(a.quantil_095, 2)],
              ["$\\pi$ da matriz anual $A$", "(" + "; ".join(f(a[f"pi_anual_{i}"]) for i in range(1, 5)) + ")"],
              ["$\\pi$ da matriz agregada", "(" + "; ".join(f(a[f"pi_agregada_{i}"]) for i in range(1, 5)) + ")"]]
    tabela("t_e8a", "Teste de homogeneidade sazonal (SE 1--26 contra SE 27--53) no ES agregado", "tab:e8a", ["Grandeza", "Valor"], linhas, "lr")
    b = pd.read_csv(dd.TABELAS / "e8b_ordem_serra.csv").iloc[0]
    linhas = [["1ª ordem", f(b.l1, 2), f(b.k1, 0), f(b.bic1, 2)], ["2ª ordem (16 estados)", f(b.l2, 2), f(b.k2, 0), f(b.bic2, 2)]]
    tabela("t_e8b", f"Comparação das ordens 1 e 2 em Serra ($n = {int(b.n)}$ transições)", "tab:e8b", ["Modelo", "$\\ell$", "$k$", "BIC"], linhas)
    c = pd.read_csv(dd.TABELAS / "e8c_top10_pi4.csv")
    linhas = [[r.municipio, f"{int(r.populacao_censo2022):,}".replace(",", "."), f(r.transicoes, 0), f(r.pi4, 3), f(r.lambda2_modulo, 3), f(r.m14, 1)] for _, r in c.iterrows()]
    tabela("t_e8c", "Os dez municípios elegíveis com maior $\\pi_4$", "tab:e8c", ["Município", "População (2022)", "Trans.", "$\\pi_4$", "$|\\lambda_2|$", "$m_{14}$"], linhas,
           nota=r"\fonte{Elaborada pelos autores a partir de dados do InfoDengue e do Censo 2022 (IBGE).}")


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    for fn in (t_e1, t_e2, t_e3, t_e4, t_e5, t_e6, t_e7, t_e8):
        fn()
    print(f"Tabelas LaTeX: {len(list(SAIDA.glob('*.tex')))} arquivos em results/latex")


if __name__ == "__main__":
    main()
# [/IA]
