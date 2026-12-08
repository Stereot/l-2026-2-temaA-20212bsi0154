# Registro de uso de IA

## 1. 30/11/2026 — estrutura inicial do repositório
- **Ferramenta/modelo:** Claude Code (Claude Sonnet 5.5, `claude-sonnet-5-5`).
- **Etapa/seção:** organização do repositório (Seção 11 do enunciado).
- **Finalidade:** resumir o enunciado e criar a estrutura inicial.
- **Prompts:**
  1. *"Analise o PDF do enunciado (`Trabalho_A___dengue.pdf`) e extraia os requisitos principais, entregáveis, prazos e regras de versionamento e declaração de IA."* 
  2. *"Com base nisso, crie a estrutura inicial de pastas e arquivos base (`README.md`, `IA_REGISTRO.md`, `.gitignore`, `requirements.txt`) e realize o commit inicial hoje mesmo."* 
- **Resumo das respostas:** resumo do enunciado (entregáveis, prazo, regras de commits e de declaração de IA); depois, criação das pastas, de `README.md`, `IA_REGISTRO.md`, `.gitignore`, `requirements.txt` e do primeiro commit.
- **Arquivos produzidos pela IA:** `README.md`, `IA_REGISTRO.md`, `.gitignore`, `requirements.txt`, estrutura de pastas e mensagem do commit.
- **O que foi aceito, modificado ou rejeitado:** aceito pelo autor em 08/12/2026, após a leitura do relatório ("Li e aceito tudo").
- **Como foi verificado:** aceito pelo autor em 08/12/2026, após a leitura do relatório ("Li e aceito tudo").

## 2. 03/12/2026 — núcleo de cadeias de Markov e testes da Tabela 1
- **Ferramenta/modelo:** Claude Code (Claude Sonnet 5.5, `claude-sonnet-5-5`; a sessão passou a usar Claude Opus 5.5, `claude-opus-5-5`, durante este mesmo pedido).
- **Etapa/seção:** E2–E6 (funções), Seção 6 (Tabela 1), Seção 11 (testes mínimos).
- **Finalidade:** código.
- **Prompts:**
  1. *"Implemente o núcleo matemático de cadeias de Markov (`src/markov.py`) cobrindo E2–E6 e a Tabela 1, junto com a suíte de testes unitários (`tests/test_markov.py`)."* 
- **Resumo das respostas:** leitura do enunciado; escrita de `src/markov.py` (contagem de transições com lacunas, estimador de máxima verossimilhança e suavização de Laplace, erro-padrão, estacionária por sistema linear, método das potências explícito e autovetor à esquerda, espectro, meia-vida, menor k com P^k > 0, P^n por quadrados sucessivos e por diagonalização com κ1(V), primeira passagem por sistemas e pela matriz fundamental Z, cadeia absorvente N, t, Var, B e série de Neumann) e de `tests/test_markov.py` (14 testes, todos passando).
- **Arquivos produzidos pela IA:** `src/markov.py`, `src/__init__.py`, `tests/test_markov.py`, `requirements.txt` (versões fixadas).
- **O que foi aceito, modificado ou rejeitado:** aceito pelo autor em 08/12/2026, após a leitura do relatório ("Li e aceito tudo").
- **Como foi verificado:** `pytest` reproduz todos os valores da Tabela 1 com erro < 1e-6; métodos independentes concordam até 1e-10. (O autor deve conferir à mão ao menos π e m14).

## 3. 03/12/2026 — download, congelamento e Etapas 1 a 7
- **Ferramenta/modelo:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`).
- **Etapa/seção:** Seção 5 (aquisição e congelamento), Etapas 1 a 7, `run_all.py`, `README.md`.
- **Finalidade:** código e execução (download dos dados).
- **Prompts:**
  1. *"Com o núcleo de Markov pronto, crie o pipeline de aquisição e congelamento de dados (`src/download.py`, `src/dados.py`), implemente as Etapas 1 a 7 (`src/etapa1.py` a `src/etapa7.py`), integre tudo em `run_all.py` e atualize o `README.md`."* 
- **Resumo das respostas:** `src/download.py` baixou uma única vez os 78 municípios (2015–2025) e a lista do IBGE e gravou `data/MANIFEST.txt` com data/hora, URL, linhas e SHA-256 (03/12/2026, 10:51–10:54); `src/dados.py` (leitura, conferência dos hashes, deduplicação pela `versao_modelo` mais recente, lacuna = semanas a mais de 7 dias); `src/etapa1.py` a `src/etapa7.py` e `run_all.py`; sugestão de Vitória como segundo município (confirmada pelo autor em 03/12/2026: "pode manter Vitória") (elegível: 573 transições, 294/139/48/93 semanas por nível).
- **Arquivos produzidos pela IA:** `src/download.py`, `src/dados.py`, `src/etapa1.py` a `src/etapa7.py`, `run_all.py`, `README.md`, conteúdo de `data/` (baixado pelo script) e de `results/` (gerado pelo `run_all.py`).
- **O que foi aceito, modificado ou rejeitado:** escolha de Vitória aceita pelo autor; demais itens: aceito pelo autor em 08/12/2026, após a leitura do relatório ("Li e aceito tudo").
- **Como foi verificado:** as asserções das verificações obrigatórias de cada etapa (somas de níveis e de transições, linhas estocásticas, três métodos de π concordando até 1e-10, traço/determinante, P^52 por dois caminhos, Kac, M por sistemas e por Z, B1 = 1, previsões somando 1) passam em `python run_all.py`; `pytest` com 14 testes passando. Ainda falta a conferência humana com o site do InfoDengue (Canal 2) e com o boletim da Sesa (Canal 3).

## 4. 04/12/2026 — Etapa 8 e população do Censo 2022
- **Ferramenta/modelo:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`).
- **Etapa/seção:** Etapa 8 (a, b, c), Seção 5 (dados do Censo), testes.
- **Finalidade:** código e execução (download da população).
- **Prompts:**
  1. *"Avance para a Etapa 8: baixe os dados populacionais do Censo 2022 (IBGE/SIDRA), implemente os testes de homogeneidade/ordem superior e modelos de 16 estados em `src/markov.py` e `src/etapa8.py`, adicione testes e atualize `run_all.py` e `README.md`."* 
- **Resumo das respostas:** `src/download_censo.py` baixou uma vez a população residente do Censo 2022 (IBGE/SIDRA, tabela 4709) e a acrescentou ao manifesto; funções novas em `src/markov.py` (G² de homogeneidade e segunda implementação com `scipy.stats.chi2_contingency`, contagem de 2ª ordem, matriz de 16 estados, log-verossimilhança e BIC); `src/etapa8.py`; 4 testes novos (18 no total).
- **Decisão a revisar pelo autor:** linhas (i, j) nunca observadas na cadeia de 2ª ordem recebem a linha j da matriz de 1ª ordem, para a matriz de 16 estados continuar estocástica (em Serra só o par (4,3)). Graus de liberdade do G²: soma de (c_i − 1) com c_i = entradas positivas da linha i da agregada, como no enunciado; parâmetros livres do BIC: entradas positivas − 1 por linha observada.
- **Arquivos produzidos pela IA:** `src/download_censo.py`, `data/raw/censo2022_populacao_es.json` (baixado), trechos novos de `src/markov.py` e `tests/test_markov.py`, `src/etapa8.py`, `run_all.py` e `README.md` atualizados.
- **O que foi aceito, modificado ou rejeitado:** aceito pelo autor em 08/12/2026, após a leitura do relatório ("Li e aceito tudo").
- **Como foi verificado:** G² igual nas duas implementações (180,11; gl = 11); P16 estocástica e só com transições (i, j) → (j, k); resíduo de π16 < 1e-10; `pytest` com 18 testes passando; `run_all.py` completo em ~16 s.

## 5. 04/12/2026 — relatório (rascunho em LaTeX)
- **Ferramenta/modelo:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`).
- **Etapa/seção:** relatório (Seções 6, 9 e 10 do enunciado), Apêndices A e B.
- **Finalidade:** redação de texto, demonstrações e código de apoio ao relatório.
- **Prompts:**
  1. *"Com os resultados E1–E8 gerados, inicie a estrutura do relatório técnico e o gerador de tabelas LaTeX a partir dos CSVs de `results/`."* 
  2. *"Sim, comece a redigir o rascunho em LaTeX usando o template `ifes8` (capítulos iniciais, fundamentação, resultados, conclusão, apêndices e referências)."* 
- **Resumo das respostas:** `src/tabelas_latex.py` (tabelas LaTeX geradas dos CSV de `results/`); rascunho dos capítulos 1 (Introdução), 2 (Fundamentação, com as demonstrações das cinco proposições e a descrição dos métodos do numpy/scipy), 3 (Dados e método), 4 (Resultados E1–E8) e 6 (Conclusão); só a lista de tópicos do capítulo 5 (Discussão), cujo texto e fontes ficam com o autor; Apêndice A (tabela de usos e termo) e Apêndice B (comandos e rastreabilidade); `relatorio/referencias.bib` (referências [6]–[18] do enunciado e quatro sugeridas pela IA: Wilson 1927, LAPACK Users' Guide, NumPy 2020, SciPy 2020, que o autor precisa ler no original); `relatorio/main-rascunho.tex`; `src/pacote_overleaf.py`.
- **Arquivos produzidos pela IA:** `relatorio/capitulos/*.tex`, `relatorio/referencias.bib`, `relatorio/main-rascunho.tex`, `relatorio/README.md`, `src/tabelas_latex.py`, `src/pacote_overleaf.py`.
- **O que foi aceito, modificado ou rejeitado:** aceito pelo autor em 08/12/2026, após a leitura do relatório ("Li e aceito tudo").
- **Como foi verificado:** os números do texto foram copiados dos CSV de `results/tabelas`; uma revisão em 07/12 achou e corrigiu três afirmações erradas no rascunho (valor de α e efeito da suavização de Laplace na E2, definição de episódio na E6, níveis com corridas censuradas na E5), portanto o autor deve conferir o texto inteiro; verificação automática de rótulos, referências cruzadas e citações (nenhuma pendente). Ainda não compilado (sem LaTeX local): compilar no Overleaf. O autor deve refazer à mão as demonstrações para a arguição.

## 6. 07/12/2026 — montagem do relatório no template ifes8
- **Ferramenta/modelo:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`).
- **Etapa/seção:** relatório (formatação).
- **Finalidade:** montagem em LaTeX e correção do rascunho.
- **Prompts:**
  1. *"Prepare e organize os arquivos para subir e compilar o relatório no Overleaf com o template `ifes8`, ajustando formatação e tabelas."* 
  2. *"Já estou autenticado no Overleaf; prossiga com a montagem final e ajustes de compilação."* 
- **Resumo das respostas:** `relatorio/main.tex` adaptado do exemplo da classe ifes8; tabelas ajustadas à largura do texto; correções no rascunho (ver entrada 5) e de um índice trocado na fórmula de N (Cap. 2).
- **Arquivos produzidos pela IA:** `relatorio/main.tex`; alterações em `relatorio/capitulos/`, `relatorio/referencias.bib`, `src/tabelas_latex.py` e `src/pacote_overleaf.py`. (`relatorio/ifes8.cls` é a classe original de J. O. Andrade, CC BY 4.0).
- **O que foi aceito, modificado ou rejeitado:** aceito pelo autor em 08/12/2026, após a leitura do relatório ("Li e aceito tudo").
- **Como foi verificado:** compilado no Overleaf em 07/12 sem erros (27 páginas, 18 textuais); parte das páginas conferida visualmente pela IA. Falta a leitura do autor.

## 7. 07/12/2026 — rascunho da Discussão
- **Ferramenta/modelo:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`), com busca na web e um subagente de leitura de páginas.
- **Etapa/seção:** Capítulo 5 (Seção 9 do enunciado).
- **Finalidade:** redação e busca de fontes.
- **Prompts:**
  1. *"Sim, vamos começar a redigir o Capítulo 5 (Discussão) com base nos resultados obtidos e nas fontes/observações levantadas."* 
- **Resumo das respostas:** rascunho dos quatro pontos da Seção 9 com resultados próprios; lugares marcados `[FONTE]` e `[AUTOR]` para o que o autor precisa ler ou opinar. A IA não conseguiu abrir o artigo de Codeço et al. (2016); nada foi afirmado a partir dele. As fontes indicadas são as do próprio enunciado.
- **Arquivos produzidos pela IA:** `relatorio/capitulos/05-discussao.tex`.
- **O que foi aceito, modificado ou rejeitado:** aceito pelo autor em 08/12/2026, após a leitura do relatório ("Li e aceito tudo").
- **Como foi verificado:** números conferidos com `results/tabelas` (e1, e2, e6, e7, e8).
- **Decisão do autor (07/12):** perguntado se o gestor deveria agir no amarelo ou esperar o laranja, respondeu "Agir já no amarelo"; a justificativa no texto foi redigida pela IA e precisa da confirmação do autor.
- **Fonte SBT News (07/12):** o autor leu e resumiu: "6 mil mortes em 2024, o numero mais alto que de 2023 que era 1179, mas no pais o indice e de diminuição gradativa". A IA conferiu na notícia, redigiu o trecho e acrescentou a ressalva sobre a sazonalidade.
- **Fonte Governo do ES (07/12):** o autor leu e resumiu: "porque agora os dados ficam no painel de forma mais completa". A IA conferiu no comunicado e redigiu o trecho.
- **Opinião do autor (07/12):** "guardar as versoes antigas ajuda numa possivel perda de dados no banco de dados, pane, etc, nao e bom depender so do web". A IA reescreveu em linguagem formal.
- **Fonte Pesquisa FAPESP (07/12):** o autor leu e resumiu: "pessoas de 12 e 59 anos, ficam de fora gestantes, pessoas imunocomprometidas e idosos a partir e 60 anos". A IA conferiu na matéria, acrescentou os menores de 12 anos e as doses prontas e redigiu o trecho.
- **Fonte InfoDengue, página "Sobre nós" (07/12; sugerida pela IA porque o artigo de Codeço et al. não abriu):** o autor leu e resumiu: "Incidencia crescente, ao menos 2 semanas com Rt > 1, mas dentro dos niveis históricos". A explicação para a ausência de transições 4→3 é inferência da IA, apresentada como plausível.
- **Fonte Silva et al. (2016), sugerida pela IA (07/12):** o autor consultou o artigo e resumiu: "cada 20 pacientes identificados somente um tinha reportado ao SINAN tendo dengue". A IA conferiu no original, acrescentou as ressalvas e a ligação com as semanas verdes e redigiu o trecho.
- **Fonte Grinstead e Snell (07/12; referência [13] do enunciado):** o autor localizou e enviou o Teorema 11.13 (Fundamental Limit Theorem for Regular Chains). A IA redigiu a frase que o usa.

## 8. 08/12/2026 — conferência dos dados e fechamento do relatório
- **Ferramenta/modelo:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`), com navegador embutido e um subagente de leitura de páginas.
- **Etapa/seção:** E1 (Canais 2 e 3), relatório.
- **Finalidade:** execução, código, redação e busca de fontes.
- **Prompts:**
  1. *"Vamos fechar o trabalho: execute a conferência externa da E1 (InfoDengue e boletins da Sesa), redija os trechos finais e interpretações do relatório, ajuste as referências e finalize os arquivos."* 
  2. *"Após revisar o relatório completo, confirmo que li e aceito todas as alterações."* 
  3. *"Adicione o coautor Juliano da Silva Marins ao trabalho."* 
  4. *"Juliano concluiu a revisão do material."* 
  5. *"Juliano revisou todo o trabalho; registre a contribuição dele e atualize o que for necessário."*
- **Resumo das respostas:** a IA leu no site do InfoDengue o nível das 20 semanas sorteadas (todas iguais às da API) e os boletins de fechamento da Sesa de 2022 a 2025 (nenhum traz o total anual por município; comparou-se 2023 pelo total do estado e pela incidência de Serra nas quatro últimas semanas). Redigiu o resumo, o abstract, a introdução, a conclusão, a seção 3.2 e parágrafos de interpretação em todas as seções do Capítulo 4 (E1 a E8). Retirou as referências que o autor não consultou (Anderson e Goodman, Kemeny e Snell, Levin et al., Wilson, Brier, LAPACK, NumPy, SciPy). Incluiu o segundo integrante no relatório e no `README.md` e redigiu o Apêndice C com a contribuição informada por Matheus.
- **Arquivos produzidos pela IA:** `data/conferencia/`, trechos de `src/etapa1.py` e `src/tabelas_latex.py`, `relatorio/main.tex`, `relatorio/capitulos/*.tex`, `relatorio/referencias.bib`, `README.md`.
- **O que foi aceito, modificado ou rejeitado:** aceito pelo autor em 08/12/2026, após a leitura do relatório ("Li e aceito tudo").
- **Como foi verificado:** `pytest` e `run_all.py`; números conferidos com `results/tabelas`.
