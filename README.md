# Financial Data Warehouse

University project for preparing financial asset and macroeconomic time series
with Pentaho Data Integration (PDI). The project also includes RDF/Schema.org
exports and visualizations of financial crises.

The ETL prepares asset prices and trading volumes, macroeconomic observations,
shared dimensions, outlier reports and box plots. It also calculates daily returns,
adds fear categories to the VIX and enriches available asset attributes with Wikidata.

## Run the ETL

1. Install Pentaho Data Integration and a Python environment with the dependencies
   listed in [requirements.txt](requirements.txt).
2. Keep the downloaded source CSVs under [data/original_data](data/original_data).
   The required source names are listed in the [data README](data/README.md).
3. Check the asset and geography catalogs in [config](config/README.md).
4. Open [jobs/job_etl.kjb](jobs/job_etl.kjb) in Spoon.
5. Set these parameters if their defaults do not match your installation:

   | Parameter | Meaning |
   | --- | --- |
   | `DATA_DIR` | Absolute path to the data root containing `original_data/`; defaults to the repository's `data` directory |
   | `PYTHON_EXECUTABLE` | Python command or absolute path to the Python executable |

6. Run the job. It executes the asset pipeline first and the macro pipeline next.
   The jobs also invoke the Python helpers, so no separate Python execution is
   needed for the normal workflow.

Normal runs use the saved Wikidata data and do not require a Wikidata connection.
To download metadata again, run [job_dimensiones.kjb](jobs/job_dimensiones.kjb)
with `MODE=refresh-wikidata`.

To test separately, copy the required original sources into
`data_prueba/original_data/` and set `DATA_DIR` to the absolute path of
`data_prueba`. The jobs create their outputs there using the repository's config.
You do not need to copy previous results or generated dimensions. See the
[job instructions](jobs/README.md) for Windows settings and completion checks.

The full run checked on 2026-12-06 reproduced the GitHub macro fact, its 11
prepared series and its 11 outlier reports byte for byte. The asset fact and
VIX fear-category CSV also matched. The comparison revision and scope are
recorded in [the transformation README](transformations/README.md#verified-run).

## Main results

- `dim_asset.csv`, `dim_geography_of_analysis.csv` and `dim_date.csv`.
- `fact_asset_performance.csv`: one observation per asset, date and investment geography.
- `fact_macro_observations.csv`: one row per date and geography, with indicator columns.
- Asset and macro outlier reports and box plots.
- Macro validation rejection and duplicate reports.
- `VIX_with_fear_bins.csv`: VIX data with Low, Medium or High Fear categories.
- Asset enrichment report and SQL to load the dimensions.

Outliers remain in the fact outputs with their original values. The ETL copies
them to separate reports; it does not automatically cap or remove them.

## Project components

| Location | Purpose |
| --- | --- |
| [config](config/README.md) | Input catalogs, investment geography and Wikidata settings |
| [jobs](jobs/README.md) | Execution order and job parameters |
| [transformations](transformations/README.md) | Extraction, preparation and validation steps |
| [scripts](scripts/README.md) | Python helpers invoked by the jobs |
| [data](data/README.md) | Source files and final results |
| [models](models) | Conceptual/logical diagrams and MySQL schema |
| [rdf](rdf) | Triplet generators, validators and Schema.org examples |
| [visualization](visualization/README.md) | Crisis analysis notebooks and figures |

The RDF and analytical visualization scripts are separate from `job_etl.kjb`.

## MySQL

The ETL generates `data/transformed_data/dimensions/load_dimensions.sql`; it does
not execute it against MySQL. In an authenticated `financial_dw` session, apply
[models/migrate_dimensions.sql](models/migrate_dimensions.sql) and then the
generated load file. Use the migration for an existing database; the structure
dump contains `DROP TABLE` statements.

CSV facts keep `date`, `asset_id` and `geo_code` for the RDF workflow. Loading
facts into MySQL still requires lookups for the database keys and table output.
