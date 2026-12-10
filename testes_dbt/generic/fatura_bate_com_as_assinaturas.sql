-- Teste genérico, preso à tabela de assinaturas da camada limpa. Um teste avulso com duas tabelas não fica preso
-- a nenhum modelo: quando falhava, o dbt ainda gravava fct_assinaturas e mrr_mensal com o MRR errado. Preso aqui,
-- a falha faz o dbt pular tudo o que vem de lim_assinaturas, e o painel continua com o número de ontem.
{% test fatura_bate_com_as_assinaturas(model, faturas) %}
select f.fatura_id, f.valor, coalesce(sum(s.mrr), 0) as contratado
from {{ faturas }} as f
left join {{ model }} as s
    on s.conta_id = f.conta_id and s.inicio <= f.faturada_em and (s.fim is null or s.fim > f.faturada_em)
group by 1, 2
having abs(f.valor - coalesce(sum(s.mrr), 0)) > 0.01
{% endtest %}
