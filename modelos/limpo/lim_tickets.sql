select
    ticket_id                as ticket_id,
    account_id               as conta_id,
    opened_at::timestamp     as aberto_em,
    closed_at::timestamp     as fechado_em,
    coalesce(closed_at::timestamp, opened_at::timestamp) as atualizado_em,
    category                 as categoria,
    priority                 as prioridade,
    status,
    csat::smallint           as csat
from {{ source('bruto', 'tickets') }}
