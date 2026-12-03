"""Baixa UMA VEZ os dados do InfoDengue dos 78 municípios do ES (2015-2025) e congela.

Uso: python src/download.py
Não é chamado por run_all.py: as análises usam só a cópia em data/raw/.
Grava os bytes da resposta sem edição e registra data/hora, URL, linhas e SHA-256
de cada arquivo em data/MANIFEST.txt.
"""
# [IA] Claude Code (claude-opus-5-5) – 2026-12-03 – download único, congelamento e manifesto SHA-256
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parents[1]
RAW = RAIZ / "data" / "raw"
MANIFEST = RAIZ / "data" / "MANIFEST.txt"
URL_IBGE = "https://servicodados.ibge.gov.br/api/v1/localidades/estados/32/municipios"
URL = ("https://info.dengue.mat.br/api/alertcity?geocode={g}&disease=dengue"
       "&format=csv&ew_start=1&ew_end=53&ey_start=2015&ey_end=2025")
PAUSA_S = 1.0


def sha256(caminho):
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def baixar(url, tentativas=4):
    for k in range(tentativas):
        try:
            r = requests.get(url, timeout=120)
            if r.status_code == 200 and r.content:
                return r.content
            erro = f"HTTP {r.status_code}"
        except requests.RequestException as e:
            erro = str(e)
        time.sleep(5 * (k + 1))
    raise RuntimeError(f"falhou após {tentativas} tentativas: {url} ({erro})")


def main():
    if any(RAW.glob("*.csv")) and "--forcar" not in sys.argv:
        sys.exit("data/raw já tem dados congelados. Não baixe de novo (use --forcar só se for refazer tudo).")
    RAW.mkdir(parents=True, exist_ok=True)
    inicio = datetime.now(timezone.utc).astimezone()
    linhas_manifesto = [
        "# Manifesto dos dados congelados",
        f"# Download iniciado em {inicio.isoformat(timespec='seconds')}",
        "# arquivo | linhas (sem cabeçalho) | sha256 | url",
    ]

    ibge = RAW / "ibge_municipios_es.json"
    ibge.write_bytes(baixar(URL_IBGE))
    municipios = json.loads(ibge.read_text(encoding="utf-8"))
    linhas_manifesto.append(f"{ibge.name} | {len(municipios)} | {sha256(ibge)} | {URL_IBGE}")
    print(f"IBGE: {len(municipios)} municípios")

    for i, m in enumerate(sorted(municipios, key=lambda x: x["id"]), 1):
        g = m["id"]
        url = URL.format(g=g)
        arq = RAW / f"{g}.csv"
        arq.write_bytes(baixar(url))
        n = max(0, len(arq.read_bytes().decode("utf-8").splitlines()) - 1)
        linhas_manifesto.append(f"{arq.name} | {n} | {sha256(arq)} | {url}")
        print(f"[{i:2d}/78] {g} {m['nome']}: {n} linhas")
        time.sleep(PAUSA_S)

    fim = datetime.now(timezone.utc).astimezone()
    linhas_manifesto.insert(2, f"# Download terminado em {fim.isoformat(timespec='seconds')}")
    MANIFEST.write_text("\n".join(linhas_manifesto) + "\n", encoding="utf-8")
    print("MANIFEST.txt gravado")


if __name__ == "__main__":
    main()
# [/IA]
