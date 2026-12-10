-- depends_on: {{ ref('lim_faturas') }}
-- Não lê as faturas. A linha acima existe porque o dbt só bloqueia, com um teste que lê duas tabelas, o modelo que
-- depende das duas: sem ela, a fatura que não bate com o contrato era pega, e o fato e o MRR mensal gravados assim mesmo.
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
