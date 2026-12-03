with fim as (
    select conta_id, max(fim) as dia from {{ ref('lim_assinaturas') }} group by 1 having bool_and(fim is not null)
)

select t.ticket_id as id from {{ ref('lim_tickets') }} as t join fim using (conta_id) where t.aberto_em::date >= fim.dia
union all
select f.fatura_id from {{ ref('lim_faturas') }} as f join fim using (conta_id) where f.faturada_em >= fim.dia
