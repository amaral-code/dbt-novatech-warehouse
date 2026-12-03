select
    subscription_id          as assinatura_id,
    account_id               as conta_id,
    product_id               as produto_id,
    opportunity_id           as oportunidade_id,
    start_date::date         as inicio,
    end_date::date           as fim,
    mrr::numeric(10, 2)      as mrr,
    status
from {{ source('bruto', 'subscriptions') }}
