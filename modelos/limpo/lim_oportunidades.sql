select
    opportunity_id           as oportunidade_id,
    account_id               as conta_id,
    rep_id                   as vendedor_id,
    type                     as tipo,
    stage                    as etapa,
    created_date::date       as criada_em,
    expected_close_date::date as fechamento_previsto,
    closed_date::date        as fechada_em,
    amount::numeric(12, 2)   as valor_anual,
    loss_reason              as motivo_da_perda
from {{ source('bruto', 'opportunities') }}
