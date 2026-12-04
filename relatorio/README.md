# Relatório (template ifes8 no Overleaf)

1. `python run_all.py` (regenera tabelas e figuras) e depois `python -m src.pacote_overleaf`.
2. No Overleaf, abrir o template **Trabalhos Acadêmicos do Ifes (ifes8)** e enviar o
   `relatorio/overleaf.zip` (Upload → Upload zip): cria `capitulos/`, `tabelas/`, `figuras/`,
   `referencias.bib` e `main-rascunho.tex`.
3. No `main.tex` do template: preencher capa, folha de rosto e resumo; acrescentar
   `\usepackage{booktabs}` e `\graphicspath{{figuras/}}` no preâmbulo; trocar os capítulos de
   exemplo pelos `\input{capitulos/...}` de `main-rascunho.tex`; apontar a bibliografia para
   `referencias.bib`.
4. Pendências do autor (marcadas com `% autor` ou `% PENDENTE` nos .tex):
   - Capítulo 5 (Discussão): escrever o texto com ≥ 5 fontes lidas;
   - Capítulo 3: resultado da conferência dos Canais 2 e 3;
   - resumo; páginas e revisão no Apêndice A; assinar o termo;
   - ler no original as referências sugeridas pela IA (fim de `referencias.bib`).
5. PDF final: `AL-2026-2-TemaA-20212bsi0154.pdf`, 15 a 20 páginas textuais.
