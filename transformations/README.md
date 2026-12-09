# Pentaho transformations

The [jobs](../jobs/README.md) supply parameters and run these KTR files in order.
Most file-based transformations receive `INPUT_FILE` and `OUTPUT_FILE`.
Output names and locations come from the parent job.

## CSV formats and parameters

Some source CSVs use `;` rather than `,`. Check the delimiter in the input and
output steps for the source being processed. Reuse transformations through
parameters such as `${INPUT_FILE}` and `${OUTPUT_FILE}` instead of hard-coding
individual filenames.

## Yahoo Finance and assets

| Transformation | Purpose |
| --- | --- |
| `list_yfinance_files.ktr` | List Yahoo CSV inputs, excluding names containing `mierdecilla`, and pass file paths to the job |
| `remove_junk_headers.ktr` | Remove Yahoo metadata rows and write prices in Date/Open/High/Low/Close/Volume order |
| `add_daily_returns.ktr` | Obtain the previous close with LAG and calculate `100 * (close - previous_close) / previous_close` |
| `add_fear_bins.ktr` | Add Low Fear below 20, Medium Fear from 20 to 30 inclusive, and High Fear above 30 |
| `asset_01_list_series.ktr` | Read the investment-geography mapping and create one parameter row per asset |
| `asset_02_prepare_fact_and_returns.ktr` | Produce fact observations and adapt non-null returns to the detector's input format |
| `asset_05_consolidar_fact.ktr` | Combine per-asset observations into `fact_asset_performance.csv` |
| `asset_06_boxplot_arguments.ktr` | Prepare Python arguments to draw `Daily_Return_%` boxes for the cataloged assets |

`remove_junk_headers` writes the prepared rows that `add_daily_returns` reads.
The first observation has no previous close and therefore no return.

`asset_01_list_series` receives `DATA_DIR`. For each asset it builds the source,
fact, return and report paths passed to `job_serie_asset`.
`asset_02_prepare_fact_and_returns` receives `ASSET_ID`, `GEO_CODE`,
`FACT_OUTPUT_FILE` and `OUTLIER_INPUT_FILE` in addition to `INPUT_FILE`.
The return file uses `date,geo_code,indicator,value`, with the asset ID as
`indicator`, so the macro detector can be reused.

The fact branch renames `Price_Close` to `close_price` and `Volume` to
`trading_volume`. Volume is copied from the source; it is not multiplied by price.
The branch does not filter observations based on their return outlier status.

## Macroeconomic source adapters

| Transformation | Source preparation |
| --- | --- |
| `adapt_worldbank.ktr` | Convert annual country/year columns to rows |
| `adapt_ocde_sdmx.ktr` | Select the required OECD inflation series and construct monthly dates |
| `adapt_fred.ktr` | Read FRED observations and remove empty/pre-1990 values |
| `adapt_bis.ktr` | Extract BIS geography codes and construct monthly dates |
| `adapt_yfinance_close.ktr` | Read Yahoo VIX closes as macro observations |

Annual observations are dated January 1; monthly observations use the first day
of the month. These dates represent the reporting period, not a daily measurement.

## Shared macro preparation

| Transformation | Purpose |
| --- | --- |
| `macro_01_mapear_geo.ktr` | Map source geography codes and add the configured indicator |
| `macro_02_tipos_validacion.ktr` | Convert types, validate values and apply the configured range |
| `macro_03_deduplicar.ktr` | Remove repeated observations by key and record discarded duplicates |
| `macro_04_marcar_outliers.ktr` | Calculate series statistics and copy anomalies to a report |
| `macro_05_consolidar_fact.ktr` | Turn prepared indicator rows into `fact_macro_observations.csv` |

The first stages write the prepared observations consumed by the next stage.
Validation receives `VALUE_MIN`, `VALUE_MAX` and the three `REJECT_*_FILE`
paths. Deduplication receives `DUPLICATES_FILE`.

The detector groups by geography and indicator. It flags a value when
`abs(z) > 3` **or** it lies outside `[Q1 - 1.5*IQR, Q3 + 1.5*IQR]`.
It receives `OUTLIER_REPORT_FILE` for the flagged rows and writes **all** input
observations to its main output. That output is then consolidated or used for
plots. No winsorization is applied in the main ETL.

## Shared dimensions

The dimension job runs these native Pentaho transformations:

| Transformation | Purpose |
| --- | --- |
| `dim_01_catalogos.ktr` | Read geography and investment-mapping CSV catalogs and write their prepared outputs |
| `dim_02_assets.ktr` | Join assets, downloaded Wikidata values and country geography with Stream lookup steps; fill missing attributes and write `dim_asset.csv` |
| `dim_03_enrichment_report.ktr` | Report the downloaded values actually used in the asset dimension |
| `dim_04_rango_fechas.ktr` | Find minimum/maximum fact dates with Group by and pass the calendar range to the job |
| `dim_05_fecha.ktr` | Generate one row per calendar day with Generate rows and Add sequence, calculate date attributes and write `dim_date.csv` |
| `dim_06_sql.ktr` | Generate dimension INSERT/update statements from the prepared CSVs without executing SQL |

Catalogs in `config/` use CSV so they can be read with standard Pentaho steps.
Reviewed asset attributes take precedence over downloaded values. The SQL maps
blank values and `N/A` to NULL, preserves zero and updates existing rows without
changing database-assigned keys. Preparation does not require Python or a MySQL
connection. Database loading remains a separate operation.

## Calling Python

`postprocess_arguments.ktr` builds one ordered row of arguments from
`SCRIPT_PATH`, `DATA_DIR`, `MODE` and `PYTHON_EXECUTABLE`. The job's Shell
entry uses that row to execute the [Python helper](../scripts/README.md) for
Wikidata downloading or macro plotting. It does not prepare dimensions.
`asset_06_boxplot_arguments.ktr` does the equivalent for asset box plots, using
`INPUT_DIR`, `OUTPUT_DIR` and `ASSET_FILE`.

## Optional standalone utilities

These files are available for separate use; the main jobs do not call them.

| Transformation | Action |
| --- | --- |
| `outliers.ktr` | Flag IQR outliers and cap a separate corrected value at the IQR limits |
| `nulos.ktr` | Flag null values and fill a separate corrected value with the column mean |
| `fix_price_errors.ktr` | Repair missing/inconsistent OHLC prices and report unrecoverable rows |
| `normalizar_delimitador_csv.ktr` | Read and rewrite a CSV using the step's delimiter settings |
| `remove_volume_column.ktr` | Remove the Volume field |

For `outliers` and `nulos`, set `COLUMNA`, `DELIMITER`, `INPUT_FILE` and
`OUTPUT_FILE`. The optional outlier utility declares `Z_LIMIT`, but its current
capping rule uses IQR, not that threshold. For delimiter normalization, configure
the variables and settings used by its input/output steps.

## Running the ETL

Open `jobs/job_etl.kjb` in Spoon. It runs the asset job first and the macro job
afterwards. Set `DATA_DIR` to the absolute path of the data root containing
`original_data/`, and `PYTHON_EXECUTABLE` to your Python executable if its default
value does not work. Python needs pandas and matplotlib. The
[job README](../jobs/README.md) explains the Windows Shell settings and run checks.

All jobs are in `jobs/` and all transformations are in `transformations/`. The
Python files in `scripts/` are called by the jobs; you do not have to run them
separately.

## Dimensions

The CSV input catalogs are in [config](../config/README.md). The dimension
transformations read these files and the saved Wikidata values to create `dim_asset.csv`,
`dim_geography_of_analysis.csv` and `asset_geography.csv`. Change the config files
instead of editing the generated CSVs.

To download Wikidata again, run `job_dimensiones.kjb` with
`MODE=refresh-wikidata`. Normal runs use the saved data, so an Internet connection
is not required. Only existing columns are filled. Missing fund attributes remain
empty.

The calendar covers every date between the earliest and latest available fact
date. It includes weekends and leap days. `date_key` is YYYYMMDD and `day` is the
full date.

## Main outputs

| Folder/file under DATA_DIR | Contents |
| --- | --- |
| `original_data/dimensions/` | The three dimension CSVs |
| `original_data/enrichment/` | Source of the imported Wikidata values |
| `transformed_data/VIX_with_fear_bins.csv` | VIX with fear categories |
| `transformed_data/assets/fact_asset_performance.csv` | Consolidated asset facts |
| `transformed_data/macro/fact_macro_observations.csv` | Consolidated macro facts |
| `transformed_data/assets/informes/`, `transformed_data/macro/informes/` | Outlier reports |
| `transformed_data/assets/boxplots/`, `transformed_data/macro/boxplots/` | Box plots |
| `transformed_data/macro/rechazos/` | Validation rejections and discarded duplicates, when produced |
| `transformed_data/dimensions/load_dimensions.sql` | SQL to load dimensions |

The original downloaded files and `config/` are inputs. The other CSVs and box
plots in this workflow are generated through jobs. Box plots use 1.5 IQR. Pentaho
outlier reports also use |z| > 3, so they can contain additional observations.

Outliers keep their original values in both fact CSVs. The detector copies them
to reports without removing or capping them. The asset detector uses daily
returns; the macro detector uses each geography/indicator series.

## Verified run

On 2026-12-08, the full `job_etl.kjb` was also run from copies of the original
sources with the native dimension transformations. It finished without errors.
All three dimension CSVs, the investment mapping and enrichment report retained
the same columns and values. The two fact CSVs, VIX fear-category CSV and all 24
outlier report files were byte-identical to the previous outputs. The run
generated 13 asset box plots and 25 macro box plots. Dimension SQL was generated
by Pentaho, with INSERT/update statements for 13 assets, 9 geographies and 13,439
calendar dates; it was not executed against MySQL.

On 2026-12-06, `job_etl.kjb` completed in Spoon using `DATA_DIR=data_prueba`
(passed as an absolute path). The supplied log contained no errors and ended
with `Success`, `assets` and `macro` all reporting `result=[true]`.

| Output | Observed result |
| --- | --- |
| Asset fact | 80,078 rows |
| Macro fact | 15,637 rows |
| Asset dimension | 13 assets |
| Geography dimension | 9 geographies |
| Date dimension | 13,439 dates, from 1990-01-01 through 2026-10-17 |
| Asset box plots / outlier report files | 13 / 13 |
| Macro box plots / outlier report files | 25 / 11 |

These counts describe the sources and configuration at the time of this run.
An outlier report can be empty if no observations meet the detection rules.

GitHub was checked read-only at
[revision 8ebbba9](https://github.com/PobladoRestringido/aypdd-data-warehouse-project/commit/8ebbba90e3883c8e1f4e3c4a4621c92b0954e579).
The SHA-256 hashes of the test outputs matched the content hashes recorded in
Git LFS for the macro fact, all 11 prepared macro series and all 11 macro outlier
reports. The asset fact and `VIX_with_fear_bins.csv` also matched byte for byte.
The existing copies in `data/` matched these GitHub files as well.

## RDF, Schema.org and analytical visualizations

`job_etl.kjb` generates the CSV inputs used by these tools. It does not execute
the RDF generators, validators or crisis notebooks, or overwrite their TTL,
JSON-LD and visualization files. SQL dimension keys do not replace the natural
`date`, `asset_id` and `geo_code` identifiers in the fact CSVs.

The macro RDF script, validator, Turtle and JSON-LD sample matched the checked
GitHub revision. Since the macro fact was identical too, the ETL preserved the
input consumed by that workflow. The asset fact likewise retained its content
and columns.

Compared with that revision, the asset RDF files update Wikidata `sameAs` links
to use `Q17082716` for SPY instead of `Q499460`, and `Q131723` for Bitcoin instead
of `Q131`. These changes appear in the asset generator and Turtle; the SPY
sample link also changed in its validator and JSON-LD. The Turtle diff changes
only these two links, not observation values or project identifiers.

During the comparison, local crisis notebooks and figures were unchanged from
the local HEAD. GitHub's newer inflation notebook and figure were subsequently
pulled without changing the ETL files. The asset notebook and figure already
matched GitHub. The comparison itself used read-only queries.

The notebooks currently read `../data/transformed_data/...`. A test run into
`data_prueba` does not switch their inputs automatically; change their CSV paths
if you want to analyze those test outputs. The notebooks and RDF validators were
not rerun as part of this verification.

## MySQL

For a fresh installation, create and select `financial_dw`, execute
[the current structure](../models/asset_database_estructura.sql), and then execute
the generated `load_dimensions.sql`. The jobs generate this SQL but do not
execute it against MySQL. The structure script drops existing tables and their
data. If the current tables already exist, select `financial_dw` and execute only
`load_dimensions.sql` to insert or update their dimension rows.

Fact CSVs keep their `date`, `asset_id` and `geo_code` columns for the RDF scripts.
Database fact loading still needs key lookups and a MySQL connection.
