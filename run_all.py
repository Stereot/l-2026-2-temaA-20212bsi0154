"""Regenera todas as tabelas e figuras a partir dos dados congelados, sem internet.

Uso: python run_all.py
"""
# [IA] Claude Code (claude-opus-5-5) – 2026-12-03 – orquestração das etapas
import time

from src import dados, etapa1, etapa2, etapa3, etapa4, etapa5, etapa6, etapa7, etapa8, tabelas_latex


def main():
    t0 = time.time()
    dados.verificar_manifesto()
    print("Manifesto: hashes conferem.")
    aud = etapa1.main()
    Cs = etapa2.main(aud)
    etapa3.main(Cs)
    etapa4.main(Cs)
    etapa5.main(Cs)
    etapa6.main(Cs)
    etapa7.main()
    etapa8.main(aud)
    tabelas_latex.main()
    print(f"Concluído em {time.time() - t0:.1f} s.")


if __name__ == "__main__":
    main()
# [/IA]
