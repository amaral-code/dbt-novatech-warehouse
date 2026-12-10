-- depends_on: {{ ref('lim_oportunidades') }}
-- Não lê estas tabelas. Um teste de relação (relationships) lê duas tabelas, e o dbt só bloqueia o modelo que
-- depende das duas: sem estas linhas, uma conta apagada na origem era pega e a dimensão publicada sem ela.
select vendedor_id, vendedor, regiao
from {{ ref('lim_vendedores') }}
