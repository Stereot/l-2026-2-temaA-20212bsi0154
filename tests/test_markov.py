# [IA] Claude Code (claude-sonnet-5-5) – 2026-12-03 – testes da Tabela 1 do enunciado e das propriedades exigidas
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import markov as mk  # noqa: E402

P = mk.P_REF
TOL = 1e-6
PI = np.array([0.498970, 0.205954, 0.174125, 0.120951])


def test_P_ref_estocastica():
    assert mk.e_estocastica(P)


def test_estacionaria_tres_metodos_tabela1():
    a = mk.estacionaria_sistema(P)
    b, _ = mk.estacionaria_potencias(P, np.array([1, 0, 0, 0.0]))
    c = mk.estacionaria_autovetor(P)
    assert np.allclose(a, PI, atol=TOL)
    assert np.abs(a - b).sum() < 1e-10
    assert np.abs(a - c).sum() < 1e-10
    assert np.abs(a @ P - a).sum() < 1e-12


@pytest.mark.parametrize("pi0", [[1, 0, 0, 0], [0, 0, 0, 1], [0.25, 0.25, 0.25, 0.25]])
def test_potencias_de_varios_inicios(pi0):
    pi, it = mk.estacionaria_potencias(P, np.array(pi0, dtype=float))
    assert np.allclose(pi, PI, atol=TOL) and it > 0


def test_espectro_e_meia_vida():
    w = mk.espectro(P)
    assert np.allclose(np.abs(w), [1, 0.869971, 0.618816, 0.461213], atol=TOL)
    assert abs(mk.meia_vida(P) - 4.976086) < TOL
    assert abs(w.sum() - np.trace(P)) < 1e-10
    assert abs(np.prod(w) - np.linalg.det(P)) < 1e-10


def test_menor_k_positiva():
    assert mk.menor_k_positiva(P) == 2


def test_potencias_P4_e_P20():
    P4 = mk.potencia_quadrados(P, 4)
    assert np.allclose(P4[0], [0.728667, 0.172331, 0.077617, 0.021385], atol=TOL)
    P20 = mk.potencia_quadrados(P, 20)
    assert abs(np.abs(P20[0] - PI).sum() - 0.045556) < TOL


def test_potencia_dois_caminhos():
    A = mk.potencia_quadrados(P, 52)
    B, kappa = mk.potencia_diagonal(P, 52)
    assert np.abs(A - B).sum() < 1e-10 and kappa > 0


def test_primeira_passagem_e_kac():
    M1 = mk.primeira_passagem_sistemas(P)
    M2 = mk.primeira_passagem_fundamental(P)
    assert abs(M1[0, 3] - 46.873065) < TOL and abs(M1[3, 0] - 17.035647) < TOL
    assert np.allclose(np.diag(M1), [2.004128, 4.855455, 5.743011, 8.267802], atol=TOL)
    pi = mk.estacionaria_sistema(P)
    assert np.allclose(np.diag(M1), 1 / pi, atol=1e-10)  # Kac
    assert np.allclose(M1, M2, atol=1e-8)


def test_absorvente_4():
    r = mk.absorvente(P, [0, 1, 2], [3])
    assert np.allclose(r["t"], [46.873065, 39.473684, 26.470588], atol=TOL)
    assert np.allclose(r["var"], [1788.363542, 1732.320352, 1427.271899], atol=TOL)
    assert np.allclose(r["B"].sum(axis=1), 1, atol=1e-12)


def test_absorvente_1_e_4():
    r = mk.absorvente(P, [1, 2], [0, 3])
    assert np.allclose(r["B"], [[0.742718, 0.257282], [0.461165, 0.538835]], atol=TOL)
    assert np.allclose(r["B"].sum(axis=1), 1, atol=1e-12)
    assert np.abs(mk.neumann(r["Q"], 2000) - r["N"]).max() < 1e-10


def test_contagem_com_lacuna_feita_a_mao():
    # semanas: 1 2 3 [lacuna] 5 6 ; níveis 1 1 2 . 2 3 ; semana 6 sem nível no fim
    niveis = [1, 1, 2, 2, 3, None]
    consecutiva = [False, True, True, False, True, True]
    C = mk.contar_transicoes(niveis, consecutiva)
    esperado = np.zeros((4, 4), dtype=int)
    esperado[0, 0] = 1  # 1->1
    esperado[0, 1] = 1  # 1->2
    esperado[1, 2] = 1  # 2->3 (depois da lacuna)
    assert (C == esperado).all() and C.sum() == 3


def test_estimacao_linhas_somam_1_e_laplace():
    C = np.array([[5, 1, 0, 0], [2, 3, 1, 0], [0, 1, 2, 1], [0, 0, 1, 3]])
    for alfa in (0.0, 0.5):
        assert mk.e_estocastica(mk.estimar_P(C, alfa))
# [/IA]


# [IA] Claude Code (claude-opus-5-5) – 2026-12-04 – testes da Etapa 8 (G2, 2ª ordem, 16 estados)
def test_g2_duas_implementacoes_concordam():
    rng = np.random.default_rng(2026)
    CA = rng.integers(0, 40, size=(4, 4))
    CB = rng.integers(0, 40, size=(4, 4))
    CA[0, 3] = CB[0, 3] = 0  # zero estrutural nas duas
    g1, gl1 = mk.g2_homogeneidade([CA, CB])
    g2, gl2 = mk.g2_scipy([CA, CB])
    assert abs(g1 - g2) < 1e-9 and gl1 == gl2 == 11


def test_g2_zero_quando_grupos_iguais():
    C = np.array([[8, 2, 0, 0], [3, 5, 2, 0], [0, 2, 5, 3], [0, 0, 3, 7]])
    g, _ = mk.g2_homogeneidade([C, C])
    assert abs(g) < 1e-12


def test_segunda_ordem_contagem_com_lacuna():
    # semanas 1 2 3 [lacuna] 5 6 7 ; níveis 1 2 2 . 3 3 4
    niveis = [1, 2, 2, 3, 3, 4]
    consecutiva = [False, True, True, False, True, True]
    T = mk.contar_segunda_ordem(niveis, consecutiva)
    assert T.sum() == 2 and T[0, 1, 1] == 1 and T[2, 2, 3] == 1


def test_matriz_16_estados_estrutura_e_estocastica():
    rng = np.random.default_rng(2026)
    T = rng.integers(0, 10, size=(4, 4, 4))
    T[3, 2] = 0  # par nunca observado: usa a linha da 1ª ordem
    P16, sem = mk.matriz_16_estados(T, P)
    assert mk.e_estocastica(P16) and sem == [(4, 3)]
    for i in range(4):
        for j in range(4):
            for a in range(4):
                if a != j:
                    assert (P16[4 * i + j, 4 * a:4 * a + 4] == 0).all()
    pi16 = mk.estacionaria_sistema(P16)
    assert np.abs(pi16 @ P16 - pi16).sum() < 1e-10
# [/IA]
