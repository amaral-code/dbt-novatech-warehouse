"""python conferir_org.py [alias]: a estrela bate com a org Salesforce? Só lê, dos dois lados.

O warehouse é carregado do gerador (01); a org foi carregada do mesmo gerador pela migração (03). Se alguém mudar
um contrato no CRM, ou a migração perder linha, os números deixam de bater, e o painel mostraria uma coisa e o CRM outra.
Sai com 1 se algo diferir.
"""
import json
import subprocess
import sys

import psycopg

PERGUNTAS = {
    "assinaturas ativas": ("SELECT COUNT(Id) n FROM Assinatura__c WHERE Status__c = 'Ativa'",
                           "select count(*) from estrela.fct_assinaturas where ativa"),
    "MRR ativo": ("SELECT SUM(MRR__c) n FROM Assinatura__c WHERE Status__c = 'Ativa'",
                  "select sum(mrr) from estrela.fct_assinaturas where ativa"),
    "contas com assinatura ativa": ("SELECT COUNT_DISTINCT(Conta__c) n FROM Assinatura__c WHERE Status__c = 'Ativa'",
                                    "select count(distinct conta_id) from estrela.fct_assinaturas where ativa"),
    "negócios ganhos": ("SELECT COUNT(Id) n FROM Opportunity WHERE IsWon = true AND ID_NovaTech__c != null",
                        "select count(*) from estrela.fct_oportunidades where ganha"),
    "negócios perdidos": ("SELECT COUNT(Id) n FROM Opportunity WHERE IsClosed = true AND IsWon = false AND ID_NovaTech__c != null",
                          "select count(*) from estrela.fct_oportunidades where fechada and not ganha"),
}


def org(alias: str, soql: str) -> float:
    r = subprocess.run(f'sf data query -o {alias} -q "{soql}" --json', shell=True, capture_output=True, text=True,
                       encoding="utf-8", stdin=subprocess.DEVNULL)
    d = json.loads(r.stdout)
    if d["status"]:
        raise RuntimeError(d.get("name"))
    return float(d["result"]["records"][0]["n"] or 0)


def main(alias: str = "novatech") -> int:
    diferencas = 0
    with psycopg.connect() as con:
        for nome, (soql, sql) in PERGUNTAS.items():
            a, b = org(alias, soql), float(con.execute(sql).fetchone()[0] or 0)
            ok = abs(a - b) < 0.01
            diferencas += not ok
            print(f"{'igual' if ok else 'DIFERENTE':9} {nome}: org {a:,.2f} · warehouse {b:,.2f}")
    return 1 if diferencas else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
