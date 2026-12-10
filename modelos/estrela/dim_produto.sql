-- depends_on: {{ ref('lim_itens') }}
-- depends_on: {{ ref('lim_assinaturas') }}
-- Não lê estas tabelas. Um teste de relação (relationships) lê duas tabelas, e o dbt só bloqueia o modelo que
-- depende das duas: sem estas linhas, uma conta apagada na origem era pega e a dimensão publicada sem ela.
select produto_id, produto, categoria, preco_mensal
from {{ ref('lim_produtos') }}
