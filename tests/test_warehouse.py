"""Estraga o dado bruto de propósito e confere que o dbt para, e que o fato não recebe o erro."""
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd
import psycopg
import pytest

from carregar import carregar, dados

RAIZ = Path(__file__).parents[1]


def dbt(*args) -> subprocess.CompletedProcess:
    r = subprocess.run([sys.executable, "-X", "utf8", "-m", "dbt.cli.main", *args, "--profiles-dir", ".", "--no-use-colors"],
                       cwd=RAIZ, capture_output=True, text=True, encoding="utf-8")
    return r


def falhas() -> set[str]:
    r = json.loads((RAIZ / "target" / "run_results.json").read_text(encoding="utf-8"))["results"]
    return {x["unique_id"].split(".")[2] for x in r if x["status"] in ("fail", "error")}


def consulta(sql: str) -> list[tuple]:
    with psycopg.connect() as con:
        return con.execute(sql).fetchall()


@pytest.fixture(scope="module")
def pronto():
    carregar(dados())
    r = dbt("build", "--full-refresh")
    assert r.returncode == 0, r.stdout[-3000:]
    return digitais()


@pytest.fixture
def recuperar(pronto):
    yield
    carregar(dados())
    assert dbt("build", "--full-refresh").returncode == 0


def _troca(t, col, linha, valor):
    def f(d):
        d[t] = d[t].astype(object)
        d[t].iloc[linha, d[t].columns.get_loc(col)] = valor
    return f


def _duplica(d):
    d["opportunities"] = pd.concat([d["opportunities"], d["opportunities"].head(1)])


def _ticket_depois_de_cancelar(d):
    s = d["subscriptions"].dropna(subset=["end_date"]).iloc[0]
    t = d["tickets"].iloc[[0]].copy()
    t["ticket_id"], t["account_id"] = "TIC-999999", s["account_id"]
    t["opened_at"] = s["end_date"] + pd.Timedelta(days=10)
    t["closed_at"] = s["end_date"] + pd.Timedelta(days=11)
    d["tickets"] = pd.concat([d["tickets"], t])


def _some_conta(d):
    d["accounts"] = d["accounts"].iloc[1:]


def _some(t, chave):
    def f(d):
        usado = d["opportunities"][chave].iloc[0] if chave == "rep_id" else d["subscriptions"][chave].iloc[0]
        d[t] = d[t][d[t][chave] != usado]
    return f


def _mrr_dez_vezes(d):
    s = d["subscriptions"]
    linha = s.index.get_loc(s.index[s["end_date"].isna()][0])
    _troca("subscriptions", "mrr", linha, float(s["mrr"].iloc[linha]) * 10)(d)


DEFEITOS = {
    "oportunidade repetida": (_duplica, "unique_lim_oportunidades_oportunidade_id"),
    "ticket de conta que não existe": (_troca("tickets", "account_id", 0, "ACC-X"), "relationships_lim_tickets"),
    "conta apagada na origem": (_some_conta, "relationships_lim_oportunidades_conta"),
    "oportunidade sem vendedor": (_troca("opportunities", "rep_id", 0, None), "not_null_lim_oportunidades_vendedor_id"),
    "etapa nova sem aviso": (_troca("opportunities", "stage", 0, "Em análise"), "accepted_values_lim_oportunidades_etapa"),
    "nota fora da escala": (_troca("tickets", "csat", 0, 9), "accepted_values_lim_tickets_csat"),
    "valor não bate com os itens": (_troca("opportunities", "amount", 0, 1.0), "valor_da_oportunidade_bate_com_os_itens"),
    "fatura não bate com o contrato": (_troca("invoices", "amount", 0, 1.0), "fatura_bate_com_as_assinaturas"),
    "ticket fechado antes de abrir": (_troca("tickets", "closed_at", 0, "2020-01-01"), "datas_em_ordem"),
    "cancelada sem data": (_troca("subscriptions", "status", 0, "cancelada"), "status_combina_com_a_data"),
    "ticket depois de cancelar": (_ticket_depois_de_cancelar, "nada_depois_do_cancelamento"),
    # a conversão de tipo agora estoura no primeiro teste que lê a assinatura, antes do fato
    "texto no lugar do valor": (_troca("subscriptions", "mrr", 0, "R$ 10"), "fatura_bate_com_as_assinaturas"),
    "MRR 10 vezes maior": (_mrr_dez_vezes, "fatura_bate_com_as_assinaturas"),
    "produto apagado na origem": (_some("products", "product_id"), "relationships_lim_"),
    "vendedor apagado na origem": (_some("sales_reps", "rep_id"), "relationships_lim_oportunidades_vendedor"),
}
ESTRELA = ["dim_conta", "dim_data", "dim_produto", "dim_vendedor", "fct_oportunidades", "fct_assinaturas", "fct_tickets", "mrr_mensal"]


def digitais() -> dict[str, str]:
    """md5 de cada tabela da estrela: o que o painel lê."""
    return {t: consulta(f"select md5(coalesce(string_agg(x::text, '|' order by x::text), '')) from estrela.{t} as x")[0][0] for t in ESTRELA}


@pytest.mark.parametrize("nome", DEFEITOS)
def test_defeito_e_pego_e_nada_e_publicado(nome, pronto, recuperar):
    estraga, esperado = DEFEITOS[nome]
    d = dados()
    estraga(d)
    carregar(d)
    # como a rotina roda, sem --full-refresh
    assert dbt("build").returncode == 1
    assert any(f.startswith(esperado) for f in falhas()), falhas()
    # pegar não basta: nenhuma tabela que o painel lê pode mudar
    assert {t for t, h in digitais().items() if h != pronto[t]} == set()


def test_erro_na_camada_limpa_nao_chega_ao_fato(recuperar):
    antes = consulta("select * from estrela.fct_oportunidades order by 1")
    d = dados()
    _troca("opportunities", "stage", 0, "Em análise")(d)
    carregar(d)
    dbt("build")
    assert consulta("select * from estrela.fct_oportunidades order by 1") == antes


def test_incremental_da_o_mesmo_que_refazer_tudo(recuperar):
    cheio = consulta("select * from estrela.fct_tickets order by 1")
    carregar(dados("2026-08-31"))
    assert dbt("run", "--full-refresh", "--select", "fct_tickets").returncode == 0
    parcial = consulta("select count(*), count(*) filter (where status = 'aberto') from estrela.fct_tickets")[0]
    assert parcial[0] < len(cheio) and parcial[1] > 0
    carregar(dados())
    for _ in range(2):
        assert dbt("run", "--select", "fct_tickets").returncode == 0
        assert consulta("select * from estrela.fct_tickets order by 1") == cheio


def test_numeros_batem_com_o_gerador(pronto):
    d = dados()
    s, o = d["subscriptions"], d["opportunities"]
    mrr, contas = consulta("select mrr_final, contas_ativas from estrela.mrr_mensal where mes = '2026-11-01'")[0]
    assert float(mrr) == pytest.approx(s.loc[s["end_date"].isna(), "mrr"].sum())
    assert contas == s.loc[s["end_date"].isna(), "account_id"].nunique() == 390
    assert consulta("select count(*) from estrela.fct_oportunidades where ganha")[0][0] == (o["stage"] == "Fechada Ganha").sum()


def test_sem_dado_pessoal_no_warehouse(pronto):
    cols = {c for (c,) in consulta("select column_name from information_schema.columns where table_schema in ('bruto', 'limpo', 'estrela')")}
    assert not cols & {"email", "phone", "first_name", "last_name", "skill"}

