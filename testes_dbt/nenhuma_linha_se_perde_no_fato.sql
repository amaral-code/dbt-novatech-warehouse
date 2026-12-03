select 'oportunidades' as fato where (select count(*) from {{ ref('lim_oportunidades') }}) <> (select count(*) from {{ ref('fct_oportunidades') }})
union all
select 'assinaturas' where (select count(*) from {{ ref('lim_assinaturas') }}) <> (select count(*) from {{ ref('fct_assinaturas') }})
union all
select 'tickets' where (select count(*) from {{ ref('lim_tickets') }}) <> (select count(*) from {{ ref('fct_tickets') }})
