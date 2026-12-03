select vendedor_id, vendedor, regiao
from {{ ref('lim_vendedores') }}
