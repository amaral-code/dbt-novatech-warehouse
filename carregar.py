"""Extrai do gerador (01) e carrega o schema bruto: tudo texto, como um CSV do sistema chegaria.

python carregar.py
"""
import io
from functools import lru_cache

import pandas as pd
import psycopg
from novatech.config import Config
from novatech.generate import generate

TABELAS = ["leads", "accounts", "products", "sales_reps", "opportunities", "opportunity_line_items", "subscriptions",
           "invoices", "tickets"]
SEM_DADO_PESSOAL = {"leads": ["lead_id", "channel"], "sales_reps": ["rep_id", "name", "region"]}


@lru_cache(maxsize=1)
def _gerar() -> dict:
    d = generate(Config())
    return {t: d[t][SEM_DADO_PESSOAL.get(t, list(d[t].columns))] for t in TABELAS}


def dados(ate: str | None = None) -> dict[str, pd.DataFrame]:
    """Com `ate`, os chamados saem como o sistema os mostraria no fim daquele dia."""
    d = {t: v.copy() for t, v in _gerar().items()}
    if ate:
        corte = pd.Timestamp(ate) + pd.Timedelta(days=1)
        t = d["tickets"] = d["tickets"][d["tickets"]["opened_at"] < corte].copy()
        aberto = t["closed_at"] >= corte
        t.loc[aberto, ["closed_at", "csat"]] = [pd.NaT, pd.NA]
        t.loc[aberto, "status"] = "aberto"
    return d


def carregar(d: dict[str, pd.DataFrame]) -> dict[str, int]:
    """TRUNCATE e não DROP: as views da camada limpa dependem destas tabelas."""
    with psycopg.connect() as con, con.cursor() as cur:
        cur.execute("create schema if not exists bruto")
        for t in TABELAS:
            colunas = ", ".join(f'"{c}"' for c in d[t].columns)
            tipos = ", ".join(f'"{c}" text' for c in d[t].columns)
            cur.execute(f"create table if not exists bruto.{t} ({tipos})")
            cur.execute(f"truncate bruto.{t}")
            csv = io.StringIO()
            d[t].to_csv(csv, index=False, header=False, lineterminator="\n")
            with cur.copy(f"copy bruto.{t} ({colunas}) from stdin with (format csv)") as copia:
                copia.write(csv.getvalue())
    return {t: len(d[t]) for t in TABELAS}


if __name__ == "__main__":
    for tabela, n in carregar(dados()).items():
        print(f"{tabela:26s}{n:>7d}")
