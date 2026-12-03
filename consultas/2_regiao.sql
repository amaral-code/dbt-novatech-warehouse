-- Quanto cada região ganha das oportunidades fechadas?
select v.regiao, count(*) as fechadas, round(100.0 * avg(o.ganha::int), 1) as ganho_pct,
       round(avg(o.ciclo_dias) filter (where o.ganha), 1) as ciclo_da_ganha,
       sum(o.valor_anual) filter (where o.ganha) as valor_ganho
from fct_oportunidades as o
join dim_vendedor as v using (vendedor_id)
where o.fechada
group by 1
order by 5 desc;
