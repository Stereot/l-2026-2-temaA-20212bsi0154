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


# -------------------------------------------------------- matriz de referência
P_REF = np.array([
    [0.90, 0.08, 0.02, 0.00],
    [0.20, 0.65, 0.13, 0.02],
    [0.05, 0.15, 0.65, 0.15],
    [0.00, 0.05, 0.20, 0.75],
])
# [/IA]
