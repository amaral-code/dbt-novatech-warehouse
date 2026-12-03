-- sem e-mail e sem skill (variável da simulação, que nenhuma análise deve usar)
select
    rep_id                   as vendedor_id,
    name                     as vendedor,
    region                   as regiao
from {{ source('bruto', 'sales_reps') }}
