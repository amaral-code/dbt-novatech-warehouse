-- grão: um contrato de um produto por uma conta
select
    s.assinatura_id,
    s.conta_id,
    s.produto_id,
    o.vendedor_id,
    s.oportunidade_id,
    s.inicio,
    s.fim,
    o.tipo,
    s.fim is null                                          as ativa,
    (coalesce(s.fim, '{{ var("hoje") }}'::date) - s.inicio)::integer as dias,
    s.mrr
from {{ ref('lim_assinaturas') }} as s
left join {{ ref('lim_oportunidades') }} as o using (oportunidade_id)
