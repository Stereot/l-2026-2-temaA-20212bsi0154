"""Monta relatorio/overleaf.zip para enviar ao Overleaf.

Inclui capitulos/, referencias.bib, main.tex, a classe ifes8.cls, as tabelas de results/latex (em tabelas/)
e as figuras de results/figuras (em figuras/). Rodar depois de `python run_all.py`.
"""
# [IA] Claude Code (claude-opus-5-5) – 2026-12-04 – empacotamento do relatório para o Overleaf
import io
import zipfile

from PIL import Image

from src import dados as dd

REL = dd.RAIZ / "relatorio"


def main():
    saida = REL / "overleaf.zip"
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted((REL / "capitulos").glob("*.tex")):
            z.write(f, f"capitulos/{f.name}")
        for nome in ("referencias.bib", "main.tex", "ifes8.cls"):
            z.write(REL / nome, nome)
        for f in sorted((dd.RAIZ / "results" / "latex").glob("*.tex")):
            z.write(f, f"tabelas/{f.name}")
        for f in sorted((dd.RAIZ / "results" / "figuras").glob("*.png")):
            b = io.BytesIO()  # tons de cinza sem transparência: o Overleaf compila mais rápido
            Image.open(f).convert("L").save(b, "PNG", optimize=True)
            z.writestr(f"figuras/{f.name}", b.getvalue())
    print(f"Pacote: {saida} ({len(zipfile.ZipFile(saida).namelist())} arquivos)")


if __name__ == "__main__":
    main()
# [/IA]
