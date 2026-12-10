"""Para cada defeito plantado: o dbt pega, mas alguma tabela da estrela muda mesmo assim?

Pegar o erro não basta: o painel lê a estrela. Para cada um dos defeitos de tests/test_warehouse.py, tira a
impressão digital (md5 das linhas) de cada tabela da estrela, planta o defeito, roda `dbt build` como a rotina
rodaria (sem --full-refresh) e compara. Tabela que mudou com a construção falhando = número errado publicado.

    python experimentos/publicacao.py          # grava resultados/publicacao.csv (uns 10 minutos)
"""
import csv
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "tests")]

from test_warehouse import DEFEITOS, consulta, dbt  # noqa: E402

from carregar import carregar, dados  # noqa: E402

ESTRELA = ["dim_conta", "dim_data", "dim_produto", "dim_vendedor", "fct_oportunidades", "fct_assinaturas", "fct_tickets", "mrr_mensal"]


def digitais() -> dict[str, str]:
    return {t: consulta(f"select md5(coalesce(string_agg(x::text, '|' order by x::text), '')) from estrela.{t} as x")[0][0] for t in ESTRELA}


def main() -> None:
    carregar(dados())
    assert dbt("build", "--full-refresh").returncode == 0
    limpo = digitais()
    linhas = []
    for nome, (estraga, _) in DEFEITOS.items():
        d = dados()
        estraga(d)
        carregar(d)
        r = dbt("build")
        mudou = [t for t, h in digitais().items() if h != limpo[t]]
        linhas.append({"defeito": nome, "dbt_falhou": r.returncode != 0, "tabelas_que_mudaram": " ".join(mudou) or "-"})
        print(linhas[-1], flush=True)
        carregar(dados())
        assert dbt("build", "--full-refresh").returncode == 0
    (RAIZ / "resultados").mkdir(exist_ok=True)
    with open(RAIZ / "resultados" / "publicacao.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader()
        w.writerows(linhas)


if __name__ == "__main__":
    main()
