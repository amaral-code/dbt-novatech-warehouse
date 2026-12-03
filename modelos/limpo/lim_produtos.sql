select
    product_id               as produto_id,
    name                     as produto,
    category                 as categoria,
    monthly_price::numeric(10, 2) as preco_mensal
from {{ source('bruto', 'products') }}
