-- estado atual (SCD tipo 1): a origem não guarda histórico de mudança da conta
select conta_id, conta, setor, porte, funcionarios, uf, canal, criada_em
from {{ ref('lim_contas') }}
