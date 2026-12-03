# Data warehouse com dbt · NovaTech

[![CI](https://github.com/amaral-code/dbt-novatech-warehouse/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/dbt-novatech-warehouse/actions/workflows/ci.yml) [![Release](https://github.com/amaral-code/dbt-novatech-warehouse/actions/workflows/release.yml/badge.svg)](https://github.com/amaral-code/dbt-novatech-warehouse/actions/workflows/release.yml)

[English below](#english)

Warehouse em esquema estrela com **dbt e PostgreSQL**: 16 modelos, 93 testes de dados e 2 testes unitários. Doze defeitos são plantados de propósito na origem, e o dbt para em todos. Os dados são sintéticos, do [gerador](https://github.com/amaral-code/novatech-data-generator) (01); a NovaTech é fictícia. É o projeto 07 da série.

## Problema

Cada painel da empresa refaz as próprias junções e chega a um número diferente. E um erro na origem só aparece quando alguém estranha o gráfico.

## Solução

```mermaid
flowchart LR
    G[gerador 01] -->|carregar.py| B[bruto<br/>tudo texto]
    B --> L[limpo<br/>8 views, tipos e nomes]
    L -->|testes passam| E[estrela<br/>4 dimensões, 3 fatos e o MRR mensal]
    L -->|teste falha| X[para: o fato fica como estava]
    E --> C[consultas e painéis]
```

| Fato | Grão | Dimensões |
| --- | --- | --- |
| `fct_oportunidades` | uma oportunidade | conta, vendedor, data |
| `fct_assinaturas` | um contrato de um produto | conta, produto, vendedor, data |
| `fct_tickets` (incremental) | um chamado | conta, data |

| Decisão | Motivo |
| --- | --- |
| Camada bruta sem tipo e sem restrição | quem valida é o dbt, com o nome do erro |
| Contrato em todas as tabelas da estrela | coluna nova ou tipo trocado falha na construção |
| `merge` pela chave em `fct_tickets` | o chamado volta quando fecha, e a linha antiga é trocada |
| Chave da origem, sem chave substituta | há uma só origem e a conta não guarda histórico (SCD tipo 1) |
| Sem e-mail, telefone e nome de pessoa do cliente | nenhuma análise daqui precisa |

## Resultado

**1. Os testes pegam defeito de verdade.** 12 de 12 defeitos foram barrados:

| Defeito plantado | Quem pegou |
| --- | --- |
| oportunidade repetida | `unique` |
| ticket de conta que não existe; conta apagada na origem | `relationships` |
| oportunidade sem vendedor | `not_null` |
| etapa nova sem aviso; nota fora da escala | `accepted_values` |
| valor da oportunidade diferente dos itens | teste próprio |
| fatura diferente do contrato | teste próprio |
| ticket fechado antes de abrir | teste próprio |
| assinatura cancelada sem data | teste próprio |
| ticket depois do cancelamento | teste próprio |
| texto no lugar do valor | conversão de tipo |

Com uma etapa desconhecida na origem, `fct_oportunidades` ficou idêntico ao que era antes.

**2. O incremental dá o mesmo que refazer tudo.** Carga até 31/08/2026, depois a completa: `fct_tickets` ficou igual à reconstrução, linha por linha, e rodar de novo não mudou nada.

**3. Os números fecham.** As 8.199 faturas batem com as assinaturas vigentes, e o MRR fecha mês a mês (começo + novo + expansão - cancelado = fim). Em 30/11/2026 são 390 contas e **R$ 929.329** de MRR contratado. Os projetos [09](https://github.com/amaral-code/sql-revops-analytics) e [11](https://github.com/amaral-code/powerbi-revops-kpis) mostram R$ 928.579, que é o faturado: a diferença de R$ 750 é uma expansão de 23/11, depois da fatura do mês daquela conta.

**4. Quatro perguntas com uma junção por dimensão,** em [`docs/resultados.md`](docs/resultados.md). Exemplos: o Nordeste ganha 44,2% das oportunidades fechadas e o Norte, 33,5%; Google Ads e LinkedIn Ads somam 38,7% do MRR ativo.

## Documentação

`dbt docs generate` gera o catálogo com a linhagem. A versão em um arquivo só, `documentacao_dbt.html`, vai em cada [release](https://github.com/amaral-code/dbt-novatech-warehouse/releases).

## Limites

- **Dados sintéticos e pequenos** (2 mil chamados). O incremental está aqui pela correção, não por economia de tempo.
- **Linha apagada na origem continua em `fct_tickets`** até um `--full-refresh`. O teste de contagem avisa.
- **Erro que passa pela camada limpa e só é pego depois** (como fatura e contrato) marca a construção como falha, mas o fato já foi escrito.
- **Dimensão de conta sem histórico:** porte e setor são os de hoje, mesmo em venda antiga.
- **Os 12 defeitos foram escolhidos por quem escreveu os testes.** Provam que eles funcionam, não que cobrem tudo.

## CI/CD

| Workflow | Quando | O que faz |
| --- | --- | --- |
| CI | push e pull request | ruff, warehouse do zero num PostgreSQL 18, `dbt build`, os 16 testes com defeitos e a documentação |
| Release | tag `v*` | reconstrói, confere os resultados e publica a documentação |
| Dependabot | todo mês | pull request de dependências, testado pelo CI |

## Como usar

Precisa de um PostgreSQL com um banco `novatech`. A conexão vem de `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD` e `PGDATABASE`.

```bash
python -m venv .venv
source .venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python carregar.py                   # schema bruto
dbt build --profiles-dir .           # constrói e testa
python responder.py                  # docs/resultados.md
pytest -q                            # planta os defeitos (uns 7 minutos)
```

**Use um banco só para isto:** o `pytest` recarrega e reconstrói os schemas `bruto`, `limpo` e `estrela`.

---

## English

Star-schema data warehouse for NovaTech, a fictional B2B SaaS (synthetic data), built with **dbt and PostgreSQL**: 16 models, 93 data tests and 2 unit tests. Project 07 of a series.

**Result.** Twelve defects planted in the source (duplicates, orphans, unknown stages, amounts that do not match line items, invoices that do not match contracts, text in a number column and others) were all caught, and with an unknown stage in the source the opportunities fact stayed exactly as it was. The incremental tickets model gives the same rows as a full rebuild and is idempotent. All 8,199 invoices match active subscriptions, MRR reconciles month by month, and contracted MRR is R$ 929,329 over 390 accounts on 2026-11-30. Enforced contracts on every star table; the dbt docs ship in each release.

## Licença · License

MIT
