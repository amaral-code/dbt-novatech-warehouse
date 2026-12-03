-- Quanto demora e quanto agrada o atendimento, por prioridade?
select prioridade, count(*) as chamados, round(percentile_cont(0.5) within group (order by horas_ate_fechar)::numeric, 1) as horas_mediana,
       round(avg(csat), 2) as csat_medio, count(csat) as com_nota
from fct_tickets
group by 1
order by 3;
