# Vigilância em estados — Álgebra Linear 2026/2 (Tema A)

Cadeias de Markov e a dinâmica dos alertas de dengue no Espírito Santo.
IFES Campus Serra — Prof. Fidelis Zanetti de Castro. Entrega: 08/12/2026, 23h59.

## Integrantes
- Matheus Morôni Arçari Barcellos — matrícula 20212bsi0154
- Juliano da Silva Marins — matrícula 20231bsi0180

## Objetivo
Construir, a partir de dados públicos do InfoDengue, as matrizes de transição dos níveis de
alerta (1 a 4) de Serra, de um segundo município e do ES agregado, e analisar o que elas
permitem e não permitem afirmar.

## Município escolhido
**Vitória (3205309)** — capital do estado, vizinha de Serra na Região Metropolitana e cidade de um dos
autores. Elegibilidade (≥ 5 semanas em cada nível e ≥ 400 transições válidas) conferida em
`results/tabelas/e1_auditoria.csv` (coluna `elegivel`).

## Ambiente e execução
- Python 3.14.5 (Windows 11). Versões fixadas em `requirements.txt`.

```
pip install -r requirements.txt
pytest
python run_all.py
```

`run_all.py` confere os hashes de `data/MANIFEST.txt` e regenera tudo a partir de `data/raw/`,
sem internet. Tempo aproximado: cerca de 25 segundos (Etapas 1 a 8).

Os dados foram baixados uma única vez por `python src/download.py` (InfoDengue e lista do IBGE, 03/12/2026) e `python src/download_censo.py` (população do Censo 2022, 04/12/2026) (não rodar de novo:
o InfoDengue revisa semanas antigas, e um novo download mudaria os hashes).

## Andamento
- [x] Núcleo `src/markov.py` + testes da Tabela 1 (`tests/test_markov.py`)
- [x] E1 Dados: download, auditoria, congelamento e conferência (site do InfoDengue e boletim da Sesa)
- [x] E2 Estimação da matriz
- [x] E3 Distribuição estacionária (3 métodos)
- [x] E4 Espectro e convergência
- [x] E5 Permanência e primeira passagem
- [x] E6 Cadeia absorvente
- [x] E7 Previsão fora da amostra
- [x] E8 Sazonalidade, 2ª ordem e municípios
- [x] Relatório (template ifes8) em `relatorio/` (ver `relatorio/README.md`)

## Figuras e tabelas → arquivo que gera

| Resultado | Arquivo | Gerado por |
|---|---|---|
| Auditoria por município | `results/tabelas/e1_auditoria.csv` | `src/etapa1.py` |
| Verificações da E1 | `results/tabelas/e1_verificacoes.csv` | `src/etapa1.py` |
| Conferência com os Canais 2 e 3 | `results/tabelas/e1_conferencia_canal2.csv`, `e1_conferencia_canal3.csv` (leituras em `data/conferencia/`) | `src/etapa1.py` |
| Níveis de Serra no tempo | `results/figuras/e1_serra_niveis.png` | `src/etapa1.py` |
| Mapa de calor município × ano | `results/figuras/e1_mapa_calor.png`, `results/tabelas/e1_mapa_calor.csv` | `src/etapa1.py` |
| C, P̂, erros-padrão, Laplace | `results/tabelas/e2_*.csv` | `src/etapa2.py` |
| Mapas de calor de P̂ | `results/figuras/e2_mapa_P_*.png` | `src/etapa2.py` |
| π por três métodos, primitividade | `results/tabelas/e3_estacionaria.csv` | `src/etapa3.py` |
| Espectro, meia-vida, κ₁(V) | `results/tabelas/e4_espectro.csv` | `src/etapa4.py` |
| Convergência ‖eᵢP̂ⁿ − π‖₁ | `results/figuras/e4_convergencia.png` | `src/etapa4.py` |
| Permanência e corridas | `results/tabelas/e5_permanencia.csv`, `results/figuras/e5_corridas_nivel4_*.png` | `src/etapa5.py` |
| Primeira passagem M, Kac, m14 e m41 empíricos | `results/tabelas/e5_M_*.csv`, `results/tabelas/e5_primeira_passagem.csv` | `src/etapa5.py` |
| N, t, desvio-padrão, B, episódios e IC 95% | `results/tabelas/e6_absorvente.csv`, `results/tabelas/e6_N_abs4_*.csv` | `src/etapa6.py` |
| Série de Neumann | `results/tabelas/e6_neumann.csv` | `src/etapa6.py` |
| Brier e log (cadeia × persistência × climatologia) | `results/tabelas/e7_pontuacoes.csv` | `src/etapa7.py` |
| Previsão de nível 4 em 2024 (h = 4) | `results/figuras/e7_previsao_2024.png` | `src/etapa7.py` |
| Sazonalidade: P̂_A, P̂_B, matriz anual, G² | `results/tabelas/e8a_*.csv` | `src/etapa8.py` |
| 2ª ordem em Serra: P16, π16, BIC | `results/tabelas/e8b_*.csv` | `src/etapa8.py` |
| π4, \|λ2\| e m14 por município; top 10 | `results/tabelas/e8c_municipios.csv`, `results/tabelas/e8c_top10_pi4.csv` | `src/etapa8.py` |
| π4 contra população (Censo 2022) | `results/figuras/e8c_pi4_populacao.png` | `src/etapa8.py` |

## Uso de IA
Todo uso está registrado em [IA_REGISTRO.md](IA_REGISTRO.md), e o código gerado com IA está
entre `# [IA] ...` e `# [/IA]`.
