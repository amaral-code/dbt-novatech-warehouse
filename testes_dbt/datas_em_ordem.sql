select ticket_id as id from {{ ref('lim_tickets') }} where fechado_em < aberto_em
union all
select assinatura_id from {{ ref('lim_assinaturas') }} where fim <= inicio
union all
select oportunidade_id from {{ ref('lim_oportunidades') }} where fechada_em < criada_em
