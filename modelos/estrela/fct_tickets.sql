-- grão: um chamado. Incremental: o chamado volta quando fecha, e a linha antiga é trocada (merge pela chave)
{{ config(materialized='incremental', unique_key='ticket_id', incremental_strategy='merge', on_schema_change='fail') }}

select
    ticket_id,
    conta_id,
    aberto_em::date                                        as aberto_dia,
    aberto_em,
    fechado_em,
    atualizado_em,
    categoria,
    prioridade,
    status,
    round(extract(epoch from fechado_em - aberto_em) / 3600, 2)::numeric(8, 2) as horas_ate_fechar,
    csat
from {{ ref('lim_tickets') }}
{% if is_incremental() %}
-- sete dias de folga para o que chegar atrasado
where atualizado_em >= (select max(atualizado_em) - interval '7 days' from {{ this }})
{% endif %}
