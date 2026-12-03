select
    a.account_id             as conta_id,
    a.name                   as conta,
    nullif(a.industry, '')   as setor,
    a.company_size           as porte,
    a.employees::integer     as funcionarios,
    a.state                  as uf,
    l.channel                as canal,
    a.created_date::date     as criada_em
from {{ source('bruto', 'accounts') }} as a
left join {{ source('bruto', 'leads') }} as l on l.lead_id = a.source_lead_id
