"""Etapa 1 — Os dados contam a história que pensamos?

Gera:
- results/tabelas/e1_auditoria.csv (por município: semanas esperadas e observadas, lacunas,
  duplicatas, transições válidas, semanas por nível, versões do modelo, elegibilidade);
- results/tabelas/e1_verificacoes.csv (somas e checagens obrigatórias);
- results/tabelas/e1_conferencia_canal2.csv (10 semanas sorteadas, semente 2026, de Serra e do
  município escolhido, com o nível lido no site, de data/conferencia/canal2_site.csv);
- results/tabelas/e1_conferencia_canal3.csv (API contra o boletim da Sesa de 2023);
- results/figuras/e1_serra_niveis.png e e1_mapa_calor.png (escala de cinza).
"""
# [IA] Claude Code (claude-opus-5-5) – 2026-12-03 – auditoria da Etapa 1, verificações e figuras
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src import dados as dd  # noqa: E402


def auditoria():
    esperadas = dd.semanas_esperadas()
    linhas, verif = [], []
    for _, m in dd.municipios().iterrows():
        df, n_dup = dd.serie(m.geocode)
        C = dd.contagens(df)
        com_nivel = df["nivel"].notna()
        por_nivel = [int((df["nivel"] == k).sum()) for k in (1, 2, 3, 4)]
        lacunas = int((~df["consecutiva"]).sum()) - 1 if len(df) else 0  # a 1ª semana não tem anterior
        versoes = sorted(df["versao_modelo"].dropna().astype(str).unique())
        linhas.append({
            "geocode": m.geocode, "municipio": m.nome,
            "semanas_esperadas": esperadas, "semanas_observadas": len(df),
            "semanas_com_nivel": int(com_nivel.sum()),
            "lacunas": max(lacunas, 0), "duplicatas": n_dup,
            "transicoes_validas": int(C.sum()),
            "nivel_1": por_nivel[0], "nivel_2": por_nivel[1], "nivel_3": por_nivel[2], "nivel_4": por_nivel[3],
            "n_versoes_modelo": len(versoes),
            "versoes_modelo": ";".join(versoes),
            "elegivel": bool(min(por_nivel) >= 5 and C.sum() >= 400),
        })
        # verificações obrigatórias por município
        transicoes_manual = sum(
            1 for t in range(1, len(df))
            if df["consecutiva"].iat[t] and pd.notna(df["nivel"].iat[t]) and pd.notna(df["nivel"].iat[t - 1])
        )
        atravessa = sum(
            1 for t in range(1, len(df))
            if not df["consecutiva"].iat[t] and (df["data"].iat[t] - df["data"].iat[t - 1]).days == 7
        )
        verif.append({
            "geocode": m.geocode,
            "soma_niveis_igual_semanas_com_nivel": sum(por_nivel) == int(com_nivel.sum()),
            "transicoes_C_igual_contagem_direta": int(C.sum()) == transicoes_manual,
            "pares_a_7_dias_marcados_como_lacuna": atravessa,
        })
    return pd.DataFrame(linhas), pd.DataFrame(verif)


def figura_serra():
    df, _ = dd.serie(dd.SERRA)
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.step(df["data"], df["nivel"].astype(float), where="post", color="black", lw=0.8)
    ax.set_yticks([1, 2, 3, 4])
    ax.set_yticklabels(["1 verde", "2 amarelo", "3 laranja", "4 vermelho"])
    ax.set_xlabel("Semana epidemiológica (data de início)")
    ax.set_ylabel("Nível de alerta")
    ax.set_title("Serra (ES): nível de alerta semanal do InfoDengue, 2015–2025")
    ax.grid(axis="y", color="0.85", lw=0.5)
    fig.tight_layout()
    fig.savefig(dd.FIGURAS / "e1_serra_niveis.png", dpi=200)
    plt.close(fig)


def figura_mapa_calor(aud):
    anos = list(range(dd.ANO_INI, dd.ANO_FIM + 1))
    nomes, linhas = [], []
    for _, m in dd.municipios().iterrows():
        df, _ = dd.serie(m.geocode)
        lin = []
        for a in anos:
            s = df.loc[df["ano"] == a, "nivel"].dropna()
            lin.append(float((s >= 3).mean()) if len(s) else np.nan)
        nomes.append(m.nome)
        linhas.append(lin)
    M = pd.DataFrame(linhas, index=nomes, columns=anos)
    M.to_csv(dd.TABELAS / "e1_mapa_calor.csv", float_format="%.6f")
    fig, ax = plt.subplots(figsize=(8, 14))
    im = ax.imshow(M.values, aspect="auto", cmap="Greys", vmin=0, vmax=1)
    ax.set_xticks(range(len(anos)))
    ax.set_xticklabels(anos, rotation=90)
    ax.set_yticks(range(len(nomes)))
    ax.set_yticklabels(nomes, fontsize=5)
    ax.set_title("Fração de semanas com nível ≥ 3, por município e ano")
    fig.colorbar(im, ax=ax, fraction=0.03, label="fração de semanas")
    fig.tight_layout()
    fig.savefig(dd.FIGURAS / "e1_mapa_calor.png", dpi=200)
    plt.close(fig)


def sorteio_conferencia():
    rng = np.random.default_rng(2026)
    linhas = []
    for g in (dd.SERRA, dd.ESCOLHIDO):
        df, _ = dd.serie(g)
        df = df[df["nivel"].notna()]
        idx = np.sort(rng.choice(len(df), size=10, replace=False))
        for i in idx:
            linhas.append({"geocode": g, "SE": int(df["SE"].iat[i]), "data_inicio": df["data"].iat[i].date(),
                           "nivel_api": int(df["nivel"].iat[i])})
    site = pd.read_csv(dd.RAIZ / "data" / "conferencia" / "canal2_site.csv")
    conf = pd.DataFrame(linhas).merge(site, on=["geocode", "SE"], how="left", validate="one_to_one")
    conf["igual"] = conf["nivel_api"] == conf["nivel_site"]
    conf.to_csv(dd.TABELAS / "e1_conferencia_canal2.csv", index=False)


def conferencia_sesa():
    """Canal 3: casos da API contra o boletim de fechamento de 2023 da Sesa."""
    bol = pd.read_csv(dd.RAIZ / "data" / "conferencia" / "canal3_boletim.csv")["valor_boletim"]
    tot_es, serra4, serra_ano, inc4 = 0, 0, 0, 0.0
    for _, m in dd.municipios().iterrows():
        b = pd.read_csv(dd.RAIZ / "data" / "raw" / f"{m.geocode}.csv")
        tot_es += int(b.loc[b["SE"].between(202301, 202352), "casos"].sum())
        if m.geocode == dd.SERRA:
            u = b[b["SE"].between(202349, 202352)]
            serra4, inc4 = int(u["casos"].sum()), float(u["p_inc100k"].sum())
            serra_ano = int(b.loc[b["SE"].between(202301, 202352), "casos"].sum())
    pd.DataFrame([
        {"item": "ES 2023, casos notificados, SE 1-52", "api": tot_es, "boletim": bol[0]},
        {"item": "Serra 2023, incidência SE 49-52 por 100 mil", "api": round(inc4, 2), "boletim": bol[1]},
        {"item": "Serra 2023, casos notificados, SE 49-52", "api": serra4, "boletim": None},
        {"item": "Serra 2023, casos notificados, SE 1-52", "api": serra_ano, "boletim": None},
    ]).to_csv(dd.TABELAS / "e1_conferencia_canal3.csv", index=False)


def main():
    dd.TABELAS.mkdir(parents=True, exist_ok=True)
    dd.FIGURAS.mkdir(parents=True, exist_ok=True)
    aud, verif = auditoria()
    aud.to_csv(dd.TABELAS / "e1_auditoria.csv", index=False)
    verif.to_csv(dd.TABELAS / "e1_verificacoes.csv", index=False)
    assert verif["soma_niveis_igual_semanas_com_nivel"].all()
    assert verif["transicoes_C_igual_contagem_direta"].all()
    assert (verif["pares_a_7_dias_marcados_como_lacuna"] == 0).all()
    figura_serra()
    figura_mapa_calor(aud)
    sorteio_conferencia()
    conferencia_sesa()
    esc = aud[aud.geocode == dd.ESCOLHIDO].iloc[0]
    print(f"E1: {len(aud)} municípios; elegíveis: {int(aud.elegivel.sum())}; "
          f"{esc.municipio}: {esc.transicoes_validas} transições, níveis {esc.nivel_1}/{esc.nivel_2}/{esc.nivel_3}/{esc.nivel_4}, elegível={esc.elegivel}")
    return aud


if __name__ == "__main__":
    main()
# [/IA]
