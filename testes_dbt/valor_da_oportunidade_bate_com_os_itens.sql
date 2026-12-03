select o.oportunidade_id, o.valor_anual, sum(i.preco_mensal) * 12 as itens
from {{ ref('lim_oportunidades') }} as o
left join {{ ref('lim_itens') }} as i using (oportunidade_id)
group by 1, 2
having abs(o.valor_anual - coalesce(sum(i.preco_mensal) * 12, 0)) > 0.01 * greatest(count(*), 1)
