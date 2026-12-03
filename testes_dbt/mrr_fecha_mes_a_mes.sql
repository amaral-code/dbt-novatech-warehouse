select * from {{ ref('mrr_mensal') }}
where abs(mrr_inicial + novo + expansao - cancelado - mrr_final) > 0.01
