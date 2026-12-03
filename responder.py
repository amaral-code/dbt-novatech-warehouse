"""Roda as consultas sobre o esquema estrela e escreve docs/resultados.md."""
from pathlib import Path

import psycopg

RAIZ = Path(__file__).parent


def valor(v) -> str:
    return "" if v is None else str(v).replace(".", ",") if not isinstance(v, str) else v


def texto() -> str:
    s = ["# Resultados\n\nGerado por `python responder.py` sobre o schema `estrela`.\n"]
    with psycopg.connect(options="-c search_path=estrela") as con:
        for q in sorted((RAIZ / "consultas").glob("*.sql")):
            sql = q.read_text(encoding="utf-8")
            c = con.execute(sql)
            s += [f"## {sql.splitlines()[0].removeprefix('-- ')}\n", f"[`{q.name}`](../consultas/{q.name})\n",
                  "| " + " | ".join(d.name for d in c.description) + " |", "| " + " | ".join("---" for _ in c.description) + " |"]
            s += ["| " + " | ".join(map(valor, r)) + " |" for r in c.fetchall()] + [""]
    return "\n".join(s)


if __name__ == "__main__":
    (RAIZ / "docs").mkdir(exist_ok=True)
    (RAIZ / "docs" / "resultados.md").write_text(texto(), encoding="utf-8", newline="\n")
