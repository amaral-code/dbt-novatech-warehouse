-- grão: uma oportunidade
with itens as (
    select oportunidade_id, count(*)::integer as itens, sum(preco_mensal) as mensal,
           sum(preco_mensal / (1 - desconto)) as mensal_de_tabela
    from {{ ref('lim_itens') }}
    group by 1
)

select
    o.oportunidade_id,
    o.conta_id,
    o.vendedor_id,
    o.criada_em,
    o.fechada_em,
    o.tipo,
    o.etapa,
    o.motivo_da_perda,
    o.etapa = 'Fechada Ganha'                              as ganha,
    o.fechada_em is not null                               as fechada,
    (o.fechada_em - o.criada_em)::integer                  as ciclo_dias,
    o.valor_anual,
    i.itens,
    round(1 - i.mensal / i.mensal_de_tabela, 4)::numeric(6, 4) as desconto_medio
from {{ ref('lim_oportunidades') }} as o
left join itens as i using (oportunidade_id)
