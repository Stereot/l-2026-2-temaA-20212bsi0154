"""Baixa UMA VEZ a população residente do Censo 2022 (IBGE/SIDRA, tabela 4709, variável 93)
dos municípios do ES, usada na Etapa 8c, e acrescenta o arquivo ao data/MANIFEST.txt.

Uso: python src/download_censo.py
"""
# [IA] Claude Code (claude-opus-5-5) – 2026-12-04 – download único da população do Censo 2022 e registro no manifesto
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parents[1]
ARQ = RAIZ / "data" / "raw" / "censo2022_populacao_es.json"
MANIFEST = RAIZ / "data" / "MANIFEST.txt"
URL = "https://apisidra.ibge.gov.br/values/t/4709/n6/in%20n3%2032/v/93/p/2022"


def main():
    if ARQ.exists():
        sys.exit("Censo 2022 já congelado. Não baixe de novo.")
    r = requests.get(URL, timeout=120)
    r.raise_for_status()
    ARQ.write_bytes(r.content)
    n = len(json.loads(ARQ.read_text(encoding="utf-8"))) - 1  # a 1ª linha do SIDRA é o cabeçalho
    h = hashlib.sha256(ARQ.read_bytes()).hexdigest()
    quando = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    with MANIFEST.open("a", encoding="utf-8") as f:
        f.write(f"# Censo 2022 baixado em {quando}\n")
        f.write(f"{ARQ.name} | {n} | {h} | {URL}\n")
    print(f"Censo 2022: {n} municípios; manifesto atualizado")


if __name__ == "__main__":
    main()
# [/IA]
