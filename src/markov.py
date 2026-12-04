"""Funções de cadeias de Markov usadas em todas as etapas.

Convenções: estados 1..4 do enunciado viram índices 0..3; distribuições são
vetores-linha; P é estocástica por linhas (P @ 1 = 1).
"""
# [IA] Claude Code (claude-sonnet-5-5) – 2026-12-03 – núcleo de cadeias de Markov: estimação, estacionária (3 métodos), espectro, potências, primeira passagem, cadeia absorvente
import numpy as np

TOL_ESTOC = 1e-12


# ---------------------------------------------------------------- estimação
def contar_transicoes(niveis, semanas_consecutivas, n_estados=4):
    """Matriz de contagens C = (n_ij).

    niveis: sequência de níveis (1..n) em ordem cronológica.
    semanas_consecutivas: booleano por posição t >= 1, True se a semana t é a
    seguinte, no calendário epidemiológico, da semana t-1 (sem lacuna).
    Só conta (X_{t-1}, X_t) quando ambas têm nível e são consecutivas.
    """
    C = np.zeros((n_estados, n_estados), dtype=int)
    for t in range(1, len(niveis)):
        a, b = niveis[t - 1], niveis[t]
        if not semanas_consecutivas[t]:
            continue
        if a is None or b is None or (isinstance(a, float) and np.isnan(a)) or (isinstance(b, float) and np.isnan(b)):
            continue
        C[int(a) - 1, int(b) - 1] += 1
    return C


def estimar_P(C, alfa=0.0):
    """Máxima verossimilhança p_ij = n_ij / n_i; com alfa > 0, suavização de Laplace."""
    C = np.asarray(C, dtype=float)
    k = C.shape[1]
    num = C + alfa
    den = C.sum(axis=1, keepdims=True) + k * alfa
    with np.errstate(invalid="ignore", divide="ignore"):
        P = np.where(den > 0, num / den, 0.0)
    return P


def erro_padrao(C):
    """Erro-padrão aproximado sqrt(p(1-p)/n_i)."""
    C = np.asarray(C, dtype=float)
    P = estimar_P(C)
    n = C.sum(axis=1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(n > 0, np.sqrt(P * (1 - P) / n), np.nan)


def e_estocastica(P, tol=TOL_ESTOC):
    P = np.asarray(P, dtype=float)
    return bool((P >= -tol).all() and np.allclose(P.sum(axis=1), 1.0, atol=tol, rtol=0))


# ----------------------------------------------------- distribuição estacionária
def estacionaria_sistema(P):
    """(i) Resolve (P^T - I) pi^T = 0 trocando a última equação pela normalização."""
    n = P.shape[0]
    A = P.T - np.eye(n)
    A[-1, :] = 1.0
    b = np.zeros(n)
    b[-1] = 1.0
    return np.linalg.solve(A, b)


def estacionaria_potencias(P, pi0, tol=1e-12, max_iter=1_000_000):
    """(ii) Iteração explícita pi(k+1) = pi(k) P até ||pi(k+1) - pi(k)||_1 < tol.

    Devolve (pi, número de iterações)."""
    pi = np.asarray(pi0, dtype=float)
    for k in range(1, max_iter + 1):
        novo = pi @ P
        if np.abs(novo - pi).sum() < tol:
            return novo, k
        pi = novo
    raise RuntimeError("método das potências não convergiu")


def estacionaria_autovetor(P):
    """(iii) Autovetor à esquerda de lambda = 1: autovetor de P^T, normalizado."""
    w, V = np.linalg.eig(P.T)
    i = int(np.argmin(np.abs(w - 1.0)))
    v = np.real(V[:, i])
    return v / v.sum()


# ---------------------------------------------------------------- espectro
def espectro(P):
    """Autovalores ordenados por módulo decrescente."""
    w = np.linalg.eigvals(P)
    return w[np.argsort(-np.abs(w), kind="stable")]


def meia_vida(P):
    lam2 = abs(espectro(P)[1])
    return np.log(0.5) / np.log(lam2)


def menor_k_positiva(P, k_max=100):
    """Menor k com P^k > 0 entrada a entrada (None se não houver até k_max)."""
    M = np.eye(P.shape[0])
    for k in range(1, k_max + 1):
        M = M @ P
        if (M > 0).all():
            return k
    return None


# ---------------------------------------------------------------- potências
def potencia_quadrados(P, n):
    """P^n por quadrados sucessivos, escrito explicitamente."""
    resultado = np.eye(P.shape[0])
    base = np.array(P, dtype=float)
    while n > 0:
        if n & 1:
            resultado = resultado @ base
        base = base @ base
        n >>= 1
    return resultado


def potencia_diagonal(P, n):
    """P^n = V Lambda^n V^-1. Devolve (P^n, kappa_1(V))."""
    w, V = np.linalg.eig(P)
    Vinv = np.linalg.inv(V)
    Pn = np.real(V @ np.diag(w ** n) @ Vinv)
    kappa = np.linalg.norm(V, 1) * np.linalg.norm(Vinv, 1)
    return Pn, kappa


# --------------------------------------------------------- primeira passagem
def primeira_passagem_sistemas(P):
    """M = (m_ij) resolvendo, para cada j, o sistema m_ij = 1 + sum_{k!=j} p_ik m_kj
    (i != j), e m_jj = 1 + sum_{k!=j} p_jk m_kj."""
    n = P.shape[0]
    M = np.zeros((n, n))
    for j in range(n):
        outros = [i for i in range(n) if i != j]
        Q = P[np.ix_(outros, outros)]
        m = np.linalg.solve(np.eye(n - 1) - Q, np.ones(n - 1))
        M[outros, j] = m
        M[j, j] = 1 + P[j, outros] @ m
    return M


def primeira_passagem_fundamental(P):
    """M pela matriz fundamental Z = (I - P + 1 pi)^-1: m_ij = (z_jj - z_ij)/pi_j, m_jj = 1/pi_j."""
    n = P.shape[0]
    pi = estacionaria_sistema(P)
    Z = np.linalg.inv(np.eye(n) - P + np.outer(np.ones(n), pi))
    M = (np.diag(Z)[None, :] - Z) / pi[None, :]
    M[np.diag_indices(n)] = 1 / pi
    return M


# ---------------------------------------------------------- cadeia absorvente
def absorvente(P, transientes, absorventes):
    """Para índices 0-based: devolve dict com Q, R, N, t, var, B."""
    Q = P[np.ix_(transientes, transientes)]
    R = P[np.ix_(transientes, absorventes)]
    N = np.linalg.inv(np.eye(len(transientes)) - Q)
    t = N @ np.ones(len(transientes))
    var = (2 * N - np.eye(len(transientes))) @ t - t * t
    B = N @ R
    return {"Q": Q, "R": R, "N": N, "t": t, "var": var, "B": B}


def neumann(Q, K):
    """Soma parcial sum_{k=0}^{K} Q^k (segundo caminho para N)."""
    S = np.eye(Q.shape[0])
    termo = np.eye(Q.shape[0])
    for _ in range(K):
        termo = termo @ Q
        S = S + termo
    return S


# [/IA]
# [IA] Claude Code (claude-opus-5-5) – 2026-12-04 – Etapa 8: razão de verossimilhança, cadeia de 2ª ordem em 16 estados e BIC
def g2_homogeneidade(Cs):
    """Estatística G2 = 2 sum_s sum_ij n^s_ij ln(p^s_ij / p_ij) para k matrizes de contagem
    (uma por grupo), com p_ij da matriz agregada; gl = sum_i (c_i - 1) * (k - 1), em que c_i é o
    número de entradas positivas da linha i da agregada. Termos com n^s_ij = 0 valem 0."""
    Cs = [np.asarray(C, dtype=float) for C in Cs]
    total = sum(Cs)
    P = estimar_P(total)
    G2 = 0.0
    for C in Cs:
        Ps = estimar_P(C)
        m = C > 0
        G2 += 2 * float((C[m] * np.log(Ps[m] / P[m])).sum())
    c = (total > 0).sum(axis=1)
    gl = int(((c - 1).clip(min=0)).sum() * (len(Cs) - 1))
    return G2, gl


def g2_scipy(Cs):
    """Segunda implementação: por linha i, tabela de contingência grupo x destino (só colunas
    com total positivo) e scipy.stats.chi2_contingency com lambda_='log-likelihood'; soma G e gl."""
    from scipy.stats import chi2_contingency
    Cs = [np.asarray(C, dtype=float) for C in Cs]
    total = sum(Cs)
    G2, gl = 0.0, 0
    for i in range(total.shape[0]):
        cols = total[i] > 0
        tab = np.array([C[i, cols] for C in Cs])
        tab = tab[tab.sum(axis=1) > 0]
        if tab.shape[0] < 2 or tab.shape[1] < 2:
            continue
        stat, _, dof, _ = chi2_contingency(tab, correction=False, lambda_="log-likelihood")
        G2 += float(stat)
        gl += int(dof)
    return G2, gl


def contar_segunda_ordem(niveis, semanas_consecutivas, n=4):
    """Contagens de 2ª ordem: T[i, j, k] = número de trios (X_{t-2}, X_{t-1}, X_t) = (i, j, k)
    com as três semanas consecutivas e com nível."""
    T = np.zeros((n, n, n), dtype=int)
    for t in range(2, len(niveis)):
        a, b, c = niveis[t - 2], niveis[t - 1], niveis[t]
        if None in (a, b, c) or not (semanas_consecutivas[t] and semanas_consecutivas[t - 1]):
            continue
        T[a - 1, b - 1, c - 1] += 1
    return T


def matriz_16_estados(T, P1):
    """Cadeia de 2ª ordem como cadeia de 1ª ordem nos estados (i, j), índice 4*i + j.
    Só são possíveis transições (i, j) -> (j, k). Linhas (i, j) nunca observadas recebem a linha
    j da matriz de 1ª ordem P1 (para a matriz continuar estocástica); devolve (P16, linhas_sem_dados)."""
    n = T.shape[0]
    P16 = np.zeros((n * n, n * n))
    sem = []
    for i in range(n):
        for j in range(n):
            tot = T[i, j].sum()
            linha = T[i, j] / tot if tot > 0 else P1[j]
            if tot == 0:
                sem.append((i + 1, j + 1))
            for k in range(n):
                P16[n * i + j, n * j + k] = linha[k]
    return P16, sem


def loglik_ordem1_ordem2(T):
    """Log-verossimilhanças e números de parâmetros livres das ordens 1 e 2 na mesma amostra
    (as transições X_{t-1} -> X_t que têm X_{t-2} observado). Devolve dict."""
    T = np.asarray(T, dtype=float)
    n_amostra = T.sum()
    C1 = T.sum(axis=0)                     # contagens (j, k) dessa amostra
    P1 = estimar_P(C1)
    m1 = C1 > 0
    l1 = float((C1[m1] * np.log(P1[m1])).sum())
    k1 = int(((m1.sum(axis=1)) - 1).clip(min=0).sum())
    l2, k2 = 0.0, 0
    for i in range(T.shape[0]):
        for j in range(T.shape[1]):
            row = T[i, j]
            if row.sum() == 0:
                continue
            p = row / row.sum()
            m = row > 0
            l2 += float((row[m] * np.log(p[m])).sum())
            k2 += int(m.sum() - 1)
    bic = lambda l, k: -2 * l + k * np.log(n_amostra)  # noqa: E731
    return {"n": int(n_amostra), "l1": l1, "k1": k1, "bic1": bic(l1, k1), "l2": l2, "k2": k2, "bic2": bic(l2, k2)}
# [/IA]


# [IA] Claude Code (claude-sonnet-5-5) – 2026-12-03 – matriz de referência da Tabela 1
# -------------------------------------------------------- matriz de referência
P_REF = np.array([
    [0.90, 0.08, 0.02, 0.00],
    [0.20, 0.65, 0.13, 0.02],
    [0.05, 0.15, 0.65, 0.15],
    [0.00, 0.05, 0.20, 0.75],
])
# [/IA]
