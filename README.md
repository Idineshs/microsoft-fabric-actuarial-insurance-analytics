# Brazilian motor insurance analytics

**Dinesan Salimkumar** · [LinkedIn](https://www.linkedin.com/in/idineshs/) · [GitHub](https://github.com/Idineshs)

How much premium would disappear from the analysis if we dropped records with no vehicle group? In the 2011 portfolio, **19 of 25,089 vehicle keys** had no group. They accounted for **360,723,879.13 in premium (4.92%)** and **56,078 claims**. The vehicle notebook retains the original fields, adds missing-value flags and gives these records a visible category in Power BI.

## Data flow

```mermaid
flowchart LR
  CSV[Four insurance CSV files] --> B[01 Validate] --> S[02 Type and reshape] --> G[03 Build facts and dimensions]
  G --> V[17 Enrich vehicles]
  API[IBGE REST API] --> R[12 Store JSON and log run] --> T[13 Transform locations] --> E[14 Match municipalities]
  G -->|Base geography| E
  G -->|Facts and dimensions| M[Direct Lake model]
  E --> M
  V --> M
  M --> P[Power BI report]
```

The two pipelines have separate triggers. The geography enrichment reads the base geography created by V1. The diagram shows this data dependency. V2 passes the same ingestion UUID from Bronze through Silver to Gold. [Validation notebook 15](notebooks/validation/nb_15_api_pipeline_validation.ipynb) checks lineage, table history and missing vehicle attributes separately.

## Reconciliation

The source has 2,667,752 insurance records. Silver expands each record into four claim categories, producing 10,671,008 rows including zero counts. **Sum claim_count to count claims.** Joining both facts on record ID before summing premium would repeat each premium four times. The model filters both facts through shared geography and vehicle dimensions. Claim type filters claims only.

| Portfolio measure | Original run |
|---|---:|
| Premium | 7,329,003,417.35 |
| Exposure | 6,253,638.69 |
| Claims | 1,478,296 |
| Claim amount | 4,574,511,149.00 |
| Loss ratio | 62.42% |
| Claims per 100 exposure units | 23.64 |
| Average claim severity | 3,094.45 |
| Pure premium | 731.50 |

The known-age chart excludes unknown ages locally. Financial totals retain them. The original geography snapshot had 3,813 accepted matches and 753 records requiring review. Current IBGE data can change and may differ from historical boundaries.

## Validation evidence

[Browse all 15 screenshots](screenshots/README.md) from the original Fabric workspace. Follow the [municipality recovery backtest](screenshots/02-data-validation/api-26-gold-recovery-backtesting.png) through to the [Gold checks](screenshots/08-financial-reconciliation/api-36-gold-automated-financial-validation.png) and [Power BI totals](screenshots/08-financial-reconciliation/pbi-38-final-dax-financial-validation.png).

![Premium and exposure by municipality matching status, with unknown vehicle premium](screenshots/07-powerbi-dashboard/pbi-37-data-quality-final.png)

## Run in a development workspace

1. Create a schema-enabled Microsoft Fabric Lakehouse. Obtain the four [CASdatasets brvehins2 partitions](https://github.com/dutangc/CASdatasets/blob/master/man/brvehins.Rd) and export as comma-separated CSVs with the original headers, no row index and decimal points. Place only these files in `Files/bronze/motor_insurance/brazil/2011/`. Source data is excluded.
2. Import the eight [notebooks](notebooks/) as IPYNB and attach the same default Lakehouse to each. Verify Python and Spark SQL cell languages and the parameter tags on the first code cells of notebooks 13 and 14.
3. Use the [pipeline JSON](pipelines/) as activity templates. In Fabric create notebook activities in the indicated order with **On success** dependencies. Select your workspace and corresponding notebooks for each activity. For API-based deployment replace WORKSPACE_ID and each NB_nn_ID with actual IDs in a private copy. The JSON files contain pipeline content only. Configure schedules separately.
4. Run V1 in order **01 → 02 → 03 → 17**. Compare both facts with the totals above and check for zero unmatched vehicle keys. Bronze baseline and Silver insurance tables use CREATE TABLE IF NOT EXISTS. Use a fresh development Lakehouse when changing CSV inputs to avoid stale data. Gold rebuilds tables.
5. Run [bootstrap.sql](sql/bootstrap.sql) in Spark SQL before the first V2 run. This starter schema was inferred from the notebook 12 audit writer. Compare existing schemas before reuse. Enable access to the [IBGE Localidades API](https://servicodados.ibge.gov.br/api/docs/localidades).
6. Run V2 **12 → 13 → 14**. Preserve the activity names and dynamic run_id expressions from the V2 JSON. Silver and Gold overwrite snapshot tables. Avoid overlapping runs. In notebook 15 replace YOUR_SUCCESSFUL_RUN_ID with the ingestion UUID from notebook 12 and adjust the example failure_start UTC time and snapshot counts for your run.
7. The failure test deliberately supplies INVALID_RUN_ID_TEST to Silver. Run it separately in development. Expect Silver to fail and Gold to be skipped. Check Delta history for unexpected writes.
8. Follow the [Power BI setup and measure guide](powerbi/README.md). Compare the unfiltered results of [check-totals.dax](powerbi/check-totals.dax) with the table above. Verify the seven known age bands appear in order and the unknown group retains its premium.

## Verification and scope

Run `python3 tools/check.py` from the repository root for offline structural checks. The figures above come from the original Fabric run. This portable copy requires configuration and has not been redeployed. Review policy and data access before running in a shared workspace.

ChatGPT assisted with code, report generation and documentation. The report was refined and checked in Fabric. © 2026 Dinesan Salimkumar. All rights reserved for original contributions. Third-party materials remain subject to their own terms.
