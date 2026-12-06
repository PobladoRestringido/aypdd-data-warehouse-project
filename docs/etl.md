# Running the ETL

Open `jobs/job_etl.kjb` in Spoon. It runs the asset job first and the macro job
afterwards. Set `DATA_DIR` to the absolute path of the data root containing
`original_data/`, and `PYTHON_EXECUTABLE` to your Python executable if its default
value does not work. Python needs pandas and matplotlib. The
[job README](../jobs/README.md) explains the Windows Shell settings and run checks.

All jobs are in jobs/ and all transformations are in transformations/. The Python
files in scripts/ are called by the jobs; you do not have to run them separately.

## Dimensions

The input catalogs are in config/. The jobs read these files and the saved Wikidata
data to create dim_asset.csv, dim_geography_of_analysis.csv and asset_geography.csv.
Change the config files instead of editing the generated CSVs.

To download Wikidata again, run job_dimensiones.kjb with MODE=refresh-wikidata.
Normal runs use the saved data, so an Internet connection is not required.
Only existing columns are filled. Missing fund attributes remain empty.

The calendar covers every date between the earliest and latest available fact date.
It includes weekends and leap days. date_key is YYYYMMDD and day is the full date.

## Main outputs

| Folder/file under DATA_DIR | Contents |
| --- | --- |
| original_data/dimensions/ | The three dimension CSVs |
| original_data/enrichment/ | Source of the imported Wikidata values |
| transformed_data/VIX_with_fear_bins.csv | VIX with fear categories |
| transformed_data/assets/fact_asset_performance.csv | Consolidated asset facts |
| transformed_data/macro/fact_macro_observations.csv | Consolidated macro facts |
| transformed_data/assets/informes/, transformed_data/macro/informes/ | Outlier reports |
| transformed_data/assets/boxplots/, transformed_data/macro/boxplots/ | Box plots |
| transformed_data/macro/rechazos/ | Validation rejections and discarded duplicates, when produced |
| transformed_data/dimensions/load_dimensions.sql | SQL to load dimensions |

The original downloaded files and config/ are inputs. The other CSVs and box plots
in this workflow are generated through jobs. Box plots use 1.5 IQR. Pentaho outlier
reports also use |z| > 3, so they can contain additional observations.

Outliers keep their original values in both fact CSVs. The detector copies them
to reports without removing or capping them. The asset detector uses daily
returns; the macro detector uses each geography/indicator series.

## Verified run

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

There are earlier local changes to the asset RDF files: Wikidata `sameAs` links
use `Q17082716` for SPY instead of `Q499460`, and `Q131723` for Bitcoin instead
of `Q131`. These changes appear in the asset generator and Turtle; the SPY
sample link also changed in its validator and JSON-LD. The Turtle diff changes
only these two links, not observation values or project identifiers.

Local crisis notebooks and figures were unchanged from the local HEAD during
this comparison. GitHub has a newer inflation notebook and inflation figure;
that upstream difference is separate from the ETL changes. The asset notebook
and figure matched GitHub. No pull or push was performed.

The notebooks currently read `../data/transformed_data/...`. A test run into
`data_prueba` does not switch their inputs automatically; change their CSV paths
if you want to analyze those test outputs. The notebooks and RDF validators were
not rerun as part of this verification.

## MySQL

Select financial_dw and execute models/migrate_dimensions.sql, then the generated
load_dimensions.sql. The jobs generate this SQL but do not execute it against MySQL.
Use the migration for an existing database; the structure dump contains DROP TABLE.

Fact CSVs keep their date, asset_id and geo_code columns for the RDF scripts.
Database fact loading still needs key lookups and a MySQL connection.

The removed old ETL files are listed in removed_legacy_etl.md and can be recovered
from Git. The original source data and RDF/visualization files were retained.
