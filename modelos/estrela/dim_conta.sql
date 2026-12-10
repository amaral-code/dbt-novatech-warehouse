-- depends_on: {{ ref('lim_oportunidades') }}
-- depends_on: {{ ref('lim_assinaturas') }}
-- depends_on: {{ ref('lim_faturas') }}
-- depends_on: {{ ref('lim_tickets') }}
-- Não lê estas tabelas. Um teste de relação (relationships) lê duas tabelas, e o dbt só bloqueia o modelo que
-- depende das duas: sem estas linhas, uma conta apagada na origem era pega e a dimensão publicada sem ela.
-- estado atual (SCD tipo 1): a origem não guarda histórico de mudança da conta
select conta_id, conta, setor, porte, funcionarios, uf, canal, criada_em
from {{ ref('lim_contas') }}
