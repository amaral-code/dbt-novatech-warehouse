# Data warehouse with dbt · NovaTech

[![CI](https://github.com/amaral-code/dbt-novatech-warehouse/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/dbt-novatech-warehouse/actions/workflows/ci.yml) [![Release](https://github.com/amaral-code/dbt-novatech-warehouse/actions/workflows/release.yml/badge.svg)](https://github.com/amaral-code/dbt-novatech-warehouse/actions/workflows/release.yml)

[Português](README.md)

Star-schema data warehouse for NovaTech, a fictional B2B SaaS (synthetic data), built with **dbt and PostgreSQL**: 16 models, 93 data tests and 2 unit tests. Project 07 of a series.

## Explain it in 1 minute

1. **Problem:** every dashboard redid its own joins and got a different number, and a source error only showed up when someone found a chart odd.
2. **Decision:** dbt on PostgreSQL in three layers:
   - untyped raw;
   - clean views;
   - a star schema in tables with enforced contracts.

   One number lives in one place.
3. **Engineering:**
   - 93 data tests and 2 unit tests;
   - an incremental fact with `merge`;
   - MRR that reconciles month by month;
   - docs with lineage in every release;
   - the warehouse is rebuilt from scratch on every push.
4. **Proof:**
   - 15 of 15 planted defects stop the build, and none of the 8 star tables changes;
   - the star matches the Salesforce org on MRR, accounts and deals.
5. **What went wrong:** catching the error was not enough. With one subscription's MRR ten times too big, dbt failed, but the dashboard already showed **R$ 940,939 instead of R$ 929,329**. dbt only skips a model that depends on every table the test reads.

## Details

Every dashboard re-did its own joins. dbt on PostgreSQL in three layers (untyped raw, typed views, star tables with enforced contracts). **What went wrong:** catching an error was not enough. With one subscription's MRR ten times too big, the build failed but the dashboard already showed R$ 940,939 instead of R$ 929,329: dbt only skips a model that depends on every table a multi-table test reads. The invoice rule became a generic test attached to the clean subscriptions model, the fact declares its dependency on invoices, and dimensions declare the tables that point to them. Now 15 of 15 planted defects stop the build and none of the 8 star tables changes (md5 of all rows). The star matches the Salesforce org on MRR, accounts and won/lost deals. Decisions and alternatives in `docs/decisoes.md`, incident steps in `docs/runbook.md`.

## Result

Fifteen defects planted in the source (duplicates, orphans, unknown stages, amounts that do not match line items, invoices that do not match contracts, text in a number column and others) were all caught, and with an unknown stage in the source the opportunities fact stayed exactly as it was. The incremental tickets model gives the same rows as a full rebuild and is idempotent. All 8,199 invoices match active subscriptions, MRR reconciles month by month, and contracted MRR is R$ 929,329 over 390 accounts on 2026-11-30. Enforced contracts on every star table; the dbt docs ship in each release.

## License

MIT
