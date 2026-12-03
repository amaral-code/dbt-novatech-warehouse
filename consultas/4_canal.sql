-- Qual canal trouxe o MRR ativo de hoje? (drill-across: conta e assinatura)
select c.canal, count(distinct a.conta_id) as contas, sum(a.mrr) as mrr, round(100 * sum(a.mrr) / sum(sum(a.mrr)) over (), 1) as pct
from fct_assinaturas as a
join dim_conta as c using (conta_id)
where a.ativa
group by 1
order by 3 desc;
