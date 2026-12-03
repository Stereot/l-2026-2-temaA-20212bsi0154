"""Leitura dos dados congelados (data/raw), conferência do manifesto e séries limpas.

Regras de tratamento (Seção 5 do enunciado):
- uma semana é identificada por SE (AAAASS) e pela data de início (data_iniSE);
- duas semanas são consecutivas se as datas de início diferem exatamente 7 dias
  (isso trata corretamente os anos com SE 53);
- duplicatas (mesmo município e mesma SE): fica o registro com a versao_modelo
  mais recente; empate -> o primeiro na ordem do arquivo. A contagem é registrada;
- transição válida: par de semanas consecutivas, ambas com nível 1..4.
"""
# [IA] Claude Code (claude-opus-5-5) – 2026-12-03 – leitura, manifesto, limpeza e séries por município
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src import markov as mk

RAIZ = Path(__file__).resolve().parents[1]
RAW = RAIZ / "data" / "raw"
MANIFEST = RAIZ / "data" / "MANIFEST.txt"
TABELAS = RAIZ / "results" / "tabelas"
FIGURAS = RAIZ / "results" / "figuras"
SERRA = 3205002
ESCOLHIDO = 3205309  # Vitória (ver README: escolha e elegibilidade)
ANO_INI, ANO_FIM = 2015, 2025


def verificar_manifesto():
    """Confere o SHA-256 de cada arquivo listado no manifesto. Erro se divergir."""
    problemas = []
    for linha in MANIFEST.read_text(encoding="utf-8").splitlines():
        if not linha or linha.startswith("#"):
            continue
        nome, _, h, _ = [x.strip() for x in linha.split("|", 3)]
        arq = RAW / nome
        if not arq.exists():
            problemas.append(f"{nome}: ausente")
        elif hashlib.sha256(arq.read_bytes()).hexdigest() != h:
            problemas.append(f"{nome}: hash diferente do manifesto")
    if problemas:
        raise RuntimeError("Dados não conferem com o manifesto: " + "; ".join(problemas))
    return True


def municipios():
    """DataFrame com geocode e nome dos 78 municípios (IBGE)."""
    js = json.loads((RAW / "ibge_municipios_es.json").read_text(encoding="utf-8"))
    return pd.DataFrame({"geocode": [m["id"] for m in js], "nome": [m["nome"] for m in js]}).sort_values("geocode").reset_index(drop=True)


def ler_bruto(geocode):
    return pd.read_csv(RAW / f"{geocode}.csv")


def serie(geocode):
    """Série limpa do município, ordenada no tempo.

    Devolve (df, n_duplicatas). df tem: SE, ano, semana, data, nivel (Int64, pode
    ter <NA>), versao_modelo, consecutiva (bool: semana anterior existe e está a 7 dias).
    """
    df = ler_bruto(geocode)
    df = df[["data_iniSE", "SE", "nivel", "versao_modelo", "casos", "pop"]].copy()
    df["data"] = pd.to_datetime(df["data_iniSE"])
    df = df[(df["SE"] // 100 >= ANO_INI) & (df["SE"] // 100 <= ANO_FIM)]
    antes = len(df)
    df = df.sort_values(["SE", "versao_modelo"], ascending=[True, False], kind="stable")
    df = df.drop_duplicates("SE", keep="first")
    n_dup = antes - len(df)
    df = df.sort_values("data").reset_index(drop=True)
    df["ano"] = df["SE"] // 100
    df["semana"] = df["SE"] % 100
    df["nivel"] = pd.to_numeric(df["nivel"], errors="coerce").where(lambda s: s.isin([1, 2, 3, 4])).astype("Int64")
    dif = df["data"].diff().dt.days
    df["consecutiva"] = dif.eq(7).fillna(False).astype(bool)
    return df, n_dup


def niveis_lista(df):
    return [None if pd.isna(x) else int(x) for x in df["nivel"]]


def contagens(df):
    """Matriz C de transições válidas da série limpa."""
    return mk.contar_transicoes(niveis_lista(df), df["consecutiva"].tolist())


DATA_INI = pd.Timestamp("2015-01-04")  # início da SE 201501 (domingo)
DATA_FIM = pd.Timestamp("2025-12-28")  # início da SE 202553, última de 2025


def semanas_esperadas():
    """Número de semanas epidemiológicas de 201501 a 202553 pelo calendário: (fim - ini)/7 + 1."""
    return int((DATA_FIM - DATA_INI).days // 7 + 1)


def contagens_todos():
    """Dict geocode -> C (contagens) para os 78 municípios."""
    return {g: contagens(serie(g)[0]) for g in municipios()["geocode"]}
# [/IA]
