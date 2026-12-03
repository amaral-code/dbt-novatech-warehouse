select
    line_item_id             as item_id,
    opportunity_id           as oportunidade_id,
    product_id               as produto_id,
    monthly_price::numeric(10, 2) as preco_mensal,
    discount::numeric(4, 2)  as desconto
from {{ source('bruto', 'opportunity_line_items') }}
