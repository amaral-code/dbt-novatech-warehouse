# Runbook

## Rotina

`python carregar.py` e `dbt build --profiles-dir .`. Se a construção falhar, a estrela **continua com o dia anterior**:
nenhuma tabela que o painel lê muda (15 defeitos testados). O painel fica um dia atrasado, não errado.

## A construção falhou

1. Veja o que falhou: `target/run_results.json`, ou a saída do `dbt build` (linhas `FAIL` e `ERROR`).
2. Veja as linhas: `dbt test --select <nome do teste> --store-failures --profiles-dir .` grava as linhas ruins numa
   tabela de auditoria; o nome dela aparece na saída.
3. Erro na origem (o caso comum): corrija no sistema de origem e carregue de novo. Não mude o teste para passar.
4. Regra que não vale mais (etapa nova de verdade, por exemplo): mude o `accepted_values` ou o teste, com o motivo no commit.
5. Rode `dbt build` de novo. Os modelos que foram pulados (`SKIP`) são construídos agora.

## Avisos e o que querem dizer

| Teste | O que quer dizer | Onde olhar |
| --- | --- | --- |
| `unique`, `not_null` | linha repetida ou chave vazia na origem | a tabela bruta com o mesmo nome |
| `relationships_*` | aponta para conta, produto ou vendedor que não existe, ou que foi apagado | se foi apagado, as dimensões ficam como estavam até decidir |
| `accepted_values_*` | valor novo numa lista fechada (etapa, nota) | pergunte ao dono do processo antes de aceitar |
| `fatura_bate_com_as_assinaturas` | fatura diferente do contrato, ou MRR com tipo errado | `lim_faturas` e `lim_assinaturas` da conta |
| `mrr_fecha_mes_a_mes` | a conta do MRR não fecha | `mrr_mensal`, mês a mês |
| `nenhuma_linha_se_perde_no_fato` | linha da camada limpa que não chegou ao fato | junção ou filtro novo no fato |

## Linha apagada na origem

`fct_tickets` é incremental e não apaga. Um chamado apagado na origem continua no fato até
`dbt build --full-refresh --select fct_tickets --profiles-dir .`; o teste de contagem avisa.

## Teste novo que lê duas tabelas

O dbt só pula, quando ele falha, o modelo que depende das duas. Prenda o teste ao modelo da camada limpa que o painel usa
(teste genérico em `testes_dbt/generic/`) e, se o modelo da estrela não ler a outra tabela, declare
`-- depends_on: {{ ref('...') }}` no topo. `pytest` confere, para cada defeito, que nenhuma tabela da estrela muda.

## Conferir com a org

`python conferir_org.py` compara, só lendo, assinaturas ativas, MRR, contas e negócios ganhos da org Salesforce com a estrela.
Sai com 1 se algo diferir.
