select
    invoice_id               as fatura_id,
    account_id               as conta_id,
    invoice_date::date       as faturada_em,
    amount::numeric(12, 2)   as valor
from {{ source('bruto', 'invoices') }}
