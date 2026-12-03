-- De onde veio o crescimento do MRR nos últimos 12 meses?
select d.ano, d.trimestre, count(*) as meses, sum(m.novo) as novo, sum(m.expansao) as expansao, sum(m.cancelado) as cancelado,
       (array_agg(m.mrr_final order by m.mes desc))[1] as mrr_final
from mrr_mensal as m
join dim_data as d on d.data = m.mes
where m.mes >= '2025-12-01'
group by 1, 2
order by 1, 2;
