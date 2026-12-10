# Decisões

## O que foi decidido

| Decisão | Motivo |
| --- | --- |
| Camada bruta sem tipo e sem restrição | quem valida é o dbt, com o nome do erro; o carregamento nunca para por causa de um dado ruim |
| Camada limpa em views, estrela em tabelas | a limpa é só tipo e nome, barata de recalcular; a estrela é o que o painel lê, e fica parada até a próxima construção boa |
| Contrato (`contract: enforced`) em todas as tabelas da estrela | coluna nova ou tipo trocado falha na construção, não no painel |
| `merge` pela chave em `fct_tickets`, com 7 dias de folga | o chamado volta quando fecha, e a linha antiga é trocada |
| Chave da origem, sem chave substituta | uma só origem, e a conta não guarda histórico (SCD tipo 1) |
| MRR mensal como modelo, com a conta fechando mês a mês | começo + novo + expansão - cancelado = fim; um teste confere |
| Sem e-mail, telefone e nome de pessoa do cliente | nenhuma análise daqui precisa |
| **Teste que lê duas tabelas fica preso ao modelo que o painel usa** (desvio 1) | o dbt só pula o modelo que depende das duas tabelas do teste |

## Alternativas e custo

| Pergunta | Escolhido | Alternativas | O que custou a escolha |
| --- | --- | --- | --- |
| Ferramenta | dbt Core | SQL em scripts; procedures; Dataform; SQLMesh | dbt dá linhagem, testes e documentação de graça, mas o modelo de execução tem regras que pegaram aqui (desvio 1). SQLMesh tem ambiente virtual e publicação atômica nativos; ficou de fora por ser menos comum no mercado |
| Banco | PostgreSQL 18 | Snowflake; BigQuery; DuckDB | Roda local e no CI de graça. Não é colunar: com milhões de linhas, as consultas do painel pediriam um banco analítico; os modelos são SQL comum e mudam pouco |
| Modelagem | estrela (Kimball) | tabelão único (OBT); Data Vault | A estrela pede junções, mas as dimensões são reaproveitadas pelos 3 fatos e cada número tem um lugar só. Data Vault seria exagero para uma origem só |
| Como não publicar erro | teste preso ao modelo e dependência declarada | escrever em outro schema e trocar no fim (write-audit-publish, blue-green); `dbt build --fail-fast` | A troca no fim protege tudo de uma vez, mas exige macro própria e o dobro de espaço. Com 16 modelos, prender cada teste ao modelo certo resolve; acima disso, a troca no fim passa a valer a pena. `--fail-fast` para a construção, mas não desfaz o que já foi gravado |
| Histórico da conta | SCD tipo 1 | snapshot do dbt (SCD tipo 2) | Porte e setor são os de hoje, mesmo em venda antiga. O snapshot é a troca se alguém perguntar "como era a carteira em março" |
| Incremental | só `fct_tickets` | tudo incremental; nada | Com 2 mil chamados não economiza tempo; está aqui para mostrar o `merge` e provar que dá o mesmo que refazer |

## Desvios

1. **Erro pego, número publicado.** O README dizia que um erro pego depois da camada limpa "marca a construção como falha,
   mas o fato já foi escrito". Medido em 10/12/2026: com o MRR de uma assinatura dez vezes maior na origem, o teste da
   fatura falhava, mas `fct_assinaturas` e `mrr_mensal` eram gravados, e o MRR de novembro passava de R$ 929.329 para
   R$ 940.939. Mover o teste para a camada limpa não bastou: o dbt só pula um modelo quando ele depende de **todas** as
   tabelas que o teste lê. O teste virou genérico, preso a `lim_assinaturas`, e o fato declara a dependência das faturas.
   A mesma varredura achou a conta apagada na origem: o dbt falhava e `dim_conta` era publicada sem ela, com os fatos ainda
   apontando para a conta. As três dimensões declaram as tabelas que apontam para elas. Hoje, 15 de 15 defeitos são pegos e
   nenhuma tabela da estrela muda.
