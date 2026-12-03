select f.fatura_id, f.valor, coalesce(sum(s.mrr), 0) as contratado
from {{ ref('lim_faturas') }} as f
left join {{ ref('fct_assinaturas') }} as s
    on s.conta_id = f.conta_id and s.inicio <= f.faturada_em and (s.fim is null or s.fim > f.faturada_em)
group by 1, 2
having abs(f.valor - coalesce(sum(s.mrr), 0)) > 0.01
