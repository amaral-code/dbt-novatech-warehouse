-- grão: um mês. Começo + novo + expansão - cancelado = fim
with meses as (
    select data as fim_do_mes, date_trunc('month', data)::date as mes
    from {{ ref('dim_data') }}
    where ultimo_do_mes and data between '2023-03-01' and '{{ var("hoje") }}'
),

mov as (
    select
        m.mes,
        m.fim_do_mes,
        coalesce(sum(a.mrr) filter (where a.inicio between m.mes and m.fim_do_mes and a.tipo = 'novo_negocio'), 0) as novo,
        coalesce(sum(a.mrr) filter (where a.inicio between m.mes and m.fim_do_mes and a.tipo = 'expansao'), 0) as expansao,
        coalesce(sum(a.mrr) filter (where a.fim between m.mes and m.fim_do_mes), 0) as cancelado,
        coalesce(sum(a.mrr) filter (where a.inicio <= m.fim_do_mes and (a.fim is null or a.fim > m.fim_do_mes)), 0) as mrr_final,
        count(distinct a.conta_id) filter (where a.inicio <= m.fim_do_mes and (a.fim is null or a.fim > m.fim_do_mes)) as contas_ativas
    from meses as m
    left join {{ ref('fct_assinaturas') }} as a on a.inicio <= m.fim_do_mes
    group by 1, 2
)

select
    mes,
    coalesce(lag(mrr_final) over (order by mes), 0)::numeric(14, 2) as mrr_inicial,
    novo::numeric(14, 2)      as novo,
    expansao::numeric(14, 2)  as expansao,
    cancelado::numeric(14, 2) as cancelado,
    mrr_final::numeric(14, 2) as mrr_final,
    contas_ativas::integer    as contas_ativas
from mov
