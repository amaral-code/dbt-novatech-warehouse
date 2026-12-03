# Resultados

Gerado por `python responder.py` sobre o schema `estrela`.

## De onde veio o crescimento do MRR nos últimos 12 meses?

[`1_mrr.sql`](../consultas/1_mrr.sql)

| ano | trimestre | meses | novo | expansao | cancelado | mrr_final |
| --- | --- | --- | --- | --- | --- | --- |
| 2025 | 4 | 1 | 37975,50 | 3546,50 | 8313,50 | 633773,50 |
| 2026 | 1 | 3 | 83815,50 | 9246,00 | 42638,00 | 684197,00 |
| 2026 | 2 | 3 | 94197,50 | 7719,50 | 30239,50 | 755874,50 |
| 2026 | 3 | 3 | 154201,00 | 11773,50 | 48501,50 | 873347,50 |
| 2026 | 4 | 2 | 64495,50 | 5835,00 | 14349,00 | 929329,00 |

## Quanto cada região ganha das oportunidades fechadas?

[`2_regiao.sql`](../consultas/2_regiao.sql)

| regiao | fechadas | ganho_pct | ciclo_da_ganha | valor_ganho |
| --- | --- | --- | --- | --- |
| Norte | 606 | 33,5 | 48,6 | 4836114,00 |
| Nordeste | 453 | 44,2 | 48,5 | 4418862,00 |
| Centro-Oeste | 467 | 37,7 | 51,9 | 4156452,00 |
| Sul | 274 | 43,8 | 50,6 | 2513058,00 |

## Quanto demora e quanto agrada o atendimento, por prioridade?

[`3_tickets.sql`](../consultas/3_tickets.sql)

| prioridade | chamados | horas_mediana | csat_medio | com_nota |
| --- | --- | --- | --- | --- |
| baixa | 666 | 9,0 | 3,51 | 402 |
| média | 831 | 9,3 | 3,49 | 515 |
| alta | 454 | 10,3 | 3,44 | 264 |
| urgente | 182 | 11,7 | 3,55 | 111 |

## Qual canal trouxe o MRR ativo de hoje? (drill-across: conta e assinatura)

[`4_canal.sql`](../consultas/4_canal.sql)

| canal | contas | mrr | pct |
| --- | --- | --- | --- |
| google_ads | 85 | 183911,00 | 19,8 |
| linkedin_ads | 67 | 175695,00 | 18,9 |
| indicacao | 62 | 149961,50 | 16,1 |
| email | 51 | 127784,50 | 13,8 |
| webinar | 51 | 125166,00 | 13,5 |
| organico | 43 | 93259,00 | 10,0 |
| evento | 31 | 73552,00 | 7,9 |
