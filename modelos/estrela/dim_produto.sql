select produto_id, produto, categoria, preco_mensal
from {{ ref('lim_produtos') }}
