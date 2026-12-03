select
    d::date                                   as data,
    extract(year from d)::integer             as ano,
    extract(quarter from d)::integer          as trimestre,
    extract(month from d)::integer            as mes,
    to_char(d, 'YYYY-MM')                     as ano_mes,
    extract(isodow from d)::integer           as dia_da_semana,
    extract(isodow from d) in (6, 7)          as fim_de_semana,
    d::date = (date_trunc('month', d) + interval '1 month - 1 day')::date as ultimo_do_mes
from generate_series('2023-01-01'::date, '2027-12-31'::date, interval '1 day') as d
