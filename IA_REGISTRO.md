# Registro de uso de IA

## 1. 30/11/2026 — estrutura inicial do repositório
- Ferramenta/modelo: Claude Code (Claude Sonnet 5.5, `claude-sonnet-5-5`).
- Etapa/seção: organização do repositório (Seção 11 do enunciado).
- Finalidade: resumir o enunciado e criar a estrutura inicial.
- Prompts (texto integral):
  1. Envio do PDF do enunciado (`Trabalho_A___dengue.pdf`), sem texto adicional.
  2. "cria ai e faz o commit hoje msm"
- Resumo das respostas: resumo do enunciado (entregáveis, prazo, regras de commits e de
  declaração de IA); depois, criação das pastas, de `README.md`, `.gitignore`,
  `requirements.txt`, deste arquivo e do primeiro commit.
- Arquivos produzidos pela IA: `README.md`, `IA_REGISTRO.md`, `.gitignore`,
  `requirements.txt`, estrutura de pastas e mensagem do commit.
- O que foi aceito, modificado ou rejeitado: (preencher após revisão do autor)
- Como foi verificado: (preencher após revisão do autor)

## 2. 03/12/2026 — núcleo de cadeias de Markov e testes da Tabela 1
- Ferramenta/modelo: Claude Code (Claude Sonnet 5.5, `claude-sonnet-5-5`; a sessão passou a usar Claude Opus 5.5, `claude-opus-5-5`, durante este mesmo pedido).
- Etapa/seção: E2–E6 (funções), Seção 6 (Tabela 1), Seção 11 (testes mínimos).
- Finalidade: código.
- Prompt (texto integral): "avance o trabalho de Markov no repositório"
- Resumo das respostas: leitura do enunciado; escrita de `src/markov.py` (contagem de transições com lacunas, estimador de máxima verossimilhança e suavização de Laplace, erro-padrão, estacionária por sistema linear, método das potências explícito e autovetor à esquerda, espectro, meia-vida, menor k com P^k > 0, P^n por quadrados sucessivos e por diagonalização com κ1(V), primeira passagem por sistemas e pela matriz fundamental Z, cadeia absorvente N, t, Var, B e série de Neumann) e de `tests/test_markov.py` (14 testes, todos passando).
- Arquivos produzidos pela IA: `src/markov.py`, `src/__init__.py`, `tests/test_markov.py`, `requirements.txt` (versões fixadas).
- O que foi aceito, modificado ou rejeitado: (preencher após revisão do autor)
- Como foi verificado: `pytest` reproduz todos os valores da Tabela 1 com erro < 1e-6; métodos independentes concordam até 1e-10. (o autor deve conferir à mão ao menos π e m14)
