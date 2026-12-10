# Data warehouse com dbt · NovaTech

[![CI](https://github.com/amaral-code/dbt-novatech-warehouse/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/dbt-novatech-warehouse/actions/workflows/ci.yml) [![Release](https://github.com/amaral-code/dbt-novatech-warehouse/actions/workflows/release.yml/badge.svg)](https://github.com/amaral-code/dbt-novatech-warehouse/actions/workflows/release.yml)

[English below](#english)

Warehouse em esquema estrela com **dbt e PostgreSQL**: 16 modelos, 93 testes de dados e 2 testes unitários. Quinze defeitos são plantados de propósito na origem: o dbt para em todos, e **nenhuma tabela que o painel lê muda**. Os dados são sintéticos, do [gerador](https://github.com/amaral-code/novatech-data-generator) (01); a NovaTech é fictícia. É o projeto 07 da série.

## Como explicar em 1 minuto

1. **Problema:** cada painel refazia as próprias junções e chegava a um número diferente, e um erro na origem só aparecia quando alguém estranhava o gráfico.
2. **Decisão:** dbt com PostgreSQL, em três camadas (bruta sem tipo, limpa em views, estrela em tabelas com contrato), um número em um lugar só. Alternativas e custo em [docs/decisoes.md](docs/decisoes.md).
3. **Engenharia:** 93 testes de dados, 2 unitários, fato incremental com `merge`, MRR que fecha mês a mês, documentação com linhagem em cada release, warehouse do zero em cada push.
4. **Prova:** 15 de 15 defeitos plantados param a construção, e nenhuma das 8 tabelas da estrela muda; a estrela bate com a org Salesforce em MRR, contas e negócios.
5. **O que deu errado:** pegar o erro não bastava. Com o MRR de uma assinatura dez vezes maior, o dbt falhava, mas o painel já mostrava **R$ 940.939 em vez de R$ 929.329**. O dbt só pula um modelo quando ele depende de todas as tabelas que o teste lê.

## Onde ele entra

```mermaid
flowchart LR
    G["01 gerador"] -->|carregar.py| B["bruto<br/>tudo texto"]
    G --> M["03 migração"] --> ORG["Salesforce<br/>org dos projetos 02 a 04"]
    B --> L["limpo<br/>8 views, tipos e nomes"]
    L -->|testes passam| E["estrela<br/>4 dimensões, 3 fatos, MRR mensal"]
    L -->|teste falha| X["pula: a estrela fica como estava"]
    E --> C["consultas e painéis"]
    ORG -. "conferir_org.py" .-> E
```

## O que rodou e onde

| Peça | Ferramenta | Onde roda | Por quê |
| --- | --- | --- | --- |
| Carga | Python, `COPY` do psycopg 3 | local e CI | tudo texto: quem valida é o dbt |
| Transformação e testes | dbt Core 1.12, dbt-postgres | local e CI | linhagem, testes e documentação juntos |
| Banco | PostgreSQL 18 | Docker local e serviço do GitHub Actions | do zero em cada push |
| Defeitos plantados | pytest, 15 casos | CI, uns 10 minutos | prova que o teste pega e que nada é publicado |
| Conferência com a origem | `sf` CLI, só leitura | local, contra a org | o painel e o CRM dão o mesmo número |
| Documentação | `dbt docs generate --static` | release | linhagem num arquivo só |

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

**1. Os testes pegam defeito de verdade, e nada errado é publicado.** 15 de 15 defeitos foram barrados, e nas 15 vezes as 8 tabelas da estrela ficaram idênticas, conferidas pelo md5 das linhas ([varredura](experimentos/publicacao.py)):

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
| texto no lugar do valor | conversão de tipo, no primeiro teste que lê a assinatura |
| MRR dez vezes maior numa assinatura | teste da fatura |
| produto apagado na origem; vendedor apagado na origem | `relationships` |

Antes do conserto, dois deles passavam erro para o painel mesmo com o dbt falhando:

| Defeito | O que era publicado |
| --- | --- |
| MRR dez vezes maior | `fct_assinaturas` e `mrr_mensal`: MRR de novembro de R$ 929.329 para R$ 940.939 |
| conta apagada na origem | `dim_conta` sem a conta, com os fatos ainda apontando para ela |

**2. O incremental dá o mesmo que refazer tudo.** Carga até 31/08/2026, depois a completa: `fct_tickets` ficou igual à reconstrução, linha por linha, e rodar de novo não mudou nada.

**3. Os números fecham.** As 8.199 faturas batem com as assinaturas vigentes, e o MRR fecha mês a mês (começo + novo + expansão - cancelado = fim). Em 30/11/2026 são 390 contas e **R$ 929.329** de MRR contratado. Os projetos [09](https://github.com/amaral-code/sql-revops-analytics) e [11](https://github.com/amaral-code/powerbi-revops-kpis) mostram R$ 928.579, que é o faturado: a diferença de R$ 750 é uma expansão de 23/11, depois da fatura do mês daquela conta.

**4. A estrela bate com a org Salesforce.** `python conferir_org.py`, só leitura, em 10/12/2026:

| | Org | Warehouse |
| --- | ---: | ---: |
| Assinaturas ativas | 928 | 928 |
| MRR ativo | R$ 929.329 | R$ 929.329 |
| Contas com assinatura ativa | 390 | 390 |
| Negócios ganhos | 699 | 699 |
| Negócios perdidos | 1.101 | 1.101 |

**5. Quatro perguntas com uma junção por dimensão,** em [`docs/resultados.md`](docs/resultados.md). Exemplos: o Nordeste ganha 44,2% das oportunidades fechadas e o Norte, 33,5%; Google Ads e LinkedIn Ads somam 38,7% do MRR ativo.

## Falhas e achados

| O que aconteceu | Como apareceu | O que mudou |
| --- | --- | --- |
| Erro pego, número errado publicado: MRR de R$ 929.329 para R$ 940.939 | defeito novo, 10/12 | teste da fatura genérico, preso a `lim_assinaturas`, e o fato declara a dependência das faturas |
| Mover o teste para a camada limpa não bastou | o mesmo teste, depois da primeira tentativa | o dbt só pula o modelo que depende de todas as tabelas do teste |
| Conta apagada na origem: `dim_conta` publicada sem ela | [varredura](experimentos/publicacao.py) dos defeitos | as 3 dimensões declaram as tabelas que apontam para elas |
| O teste de cada defeito só olhava se o dbt falhava | revisão | agora também confere que nenhuma tabela da estrela mudou, rodando como a rotina (sem `--full-refresh`) |

## Documentação

`dbt docs generate` gera o catálogo com a linhagem. A versão em um arquivo só, `documentacao_dbt.html`, vai em cada [release](https://github.com/amaral-code/dbt-novatech-warehouse/releases).

## Limites

- **Dados sintéticos e pequenos** (2 mil chamados). O incremental está aqui pela correção, não por economia de tempo.
- **Linha apagada na origem continua em `fct_tickets`** até um `--full-refresh`. O teste de contagem avisa.
- **Proteção modelo a modelo:** cada teste que lê duas tabelas precisa estar preso ao modelo certo. Um teste novo mal colocado volta a publicar erro; o `pytest` pega só para os defeitos que existem nele. Com muito mais modelos, escrever em outro schema e trocar no fim seria mais seguro (ver [decisões](docs/decisoes.md)).
- **Construção falha = painel um dia atrasado.** Não há aviso automático além do CI; quem roda a rotina precisa olhar.
- **Dimensão de conta sem histórico:** porte e setor são os de hoje, mesmo em venda antiga.
- **A conferência com a org é manual:** não roda no CI, que não tem acesso à org.
- **Os 15 defeitos foram escolhidos por quem escreveu os testes.** Provam que eles funcionam, não que cobrem tudo.

## CI/CD

| Workflow | Quando | O que faz |
| --- | --- | --- |
| CI | push e pull request | ruff, warehouse do zero num PostgreSQL 18, `dbt build`, os 19 testes, 15 deles com defeitos e a documentação |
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
pytest -q                            # planta os defeitos (uns 10 minutos)
python conferir_org.py novatech      # compara com a org Salesforce, só leitura
python experimentos/publicacao.py    # resultados/publicacao.csv
```

**Use um banco só para isto:** o `pytest` recarrega e reconstrói os schemas `bruto`, `limpo` e `estrela`.

---

## English

Star-schema data warehouse for NovaTech, a fictional B2B SaaS (synthetic data), built with **dbt and PostgreSQL**: 16 models, 93 data tests and 2 unit tests. Project 07 of a series.

**One-minute pitch.** Every dashboard re-did its own joins. dbt on PostgreSQL in three layers (untyped raw, typed views, star tables with enforced contracts). **What went wrong:** catching an error was not enough. With one subscription's MRR ten times too big, the build failed but the dashboard already showed R$ 940,939 instead of R$ 929,329: dbt only skips a model that depends on every table a multi-table test reads. The invoice rule became a generic test attached to the clean subscriptions model, the fact declares its dependency on invoices, and dimensions declare the tables that point to them. Now 15 of 15 planted defects stop the build and none of the 8 star tables changes (md5 of all rows). The star matches the Salesforce org on MRR, accounts and won/lost deals. Decisions and alternatives in `docs/decisoes.md`, incident steps in `docs/runbook.md`.

**Result.** Fifteen defects planted in the source (duplicates, orphans, unknown stages, amounts that do not match line items, invoices that do not match contracts, text in a number column and others) were all caught, and with an unknown stage in the source the opportunities fact stayed exactly as it was. The incremental tickets model gives the same rows as a full rebuild and is idempotent. All 8,199 invoices match active subscriptions, MRR reconciles month by month, and contracted MRR is R$ 929,329 over 390 accounts on 2026-11-30. Enforced contracts on every star table; the dbt docs ship in each release.

## Licença · License

MIT
