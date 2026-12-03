select assinatura_id as id from {{ ref('lim_assinaturas') }} where (status = 'cancelada') <> (fim is not null)
union all
select ticket_id from {{ ref('lim_tickets') }} where (status = 'resolvido') <> (fechado_em is not null)
union all
select oportunidade_id from {{ ref('lim_oportunidades') }} where (etapa like 'Fechada%') <> (fechada_em is not null)
