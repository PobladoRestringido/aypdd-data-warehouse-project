# Financial Data Warehouse

University project for preparing financial asset and macroeconomic time series
with Pentaho Data Integration (PDI). The project also includes RDF/Schema.org
exports and visualizations of financial crises.

The ETL prepares asset prices and trading volumes, macroeconomic observations,
shared dimensions, outlier reports and box plots. It also calculates daily returns,
adds fear categories to the VIX and enriches available asset attributes with Wikidata.

Pentaho transformations also prepare the shared dimensions, calendar and dimension
load SQL. Python is reserved for downloading Wikidata metadata and drawing box plots.
Pentaho also creates the MySQL schema when absent, loads dimensions, resolves
foreign keys and inserts or updates both fact tables.

## Run the ETL

1. Install Pentaho Data Integration and a Python environment with the dependencies
   listed in [requirements.txt](requirements.txt).
2. Start MySQL 8 and install MySQL Connector/J in Pentaho's `lib/` directory,
   then restart Spoon. See [connection setup](jobs/README.md#mysql-connection).
3. Keep the downloaded source CSVs under [data/original_data](data/original_data).
   The required source names are listed in the [data README](data/README.md).
4. Check the asset and geography catalogs in [config](config/README.md).
5. Open [jobs/job_etl.kjb](jobs/job_etl.kjb) in Spoon.
6. Set these parameters if their defaults do not match your installation:

   | Parameter | Meaning |
   | --- | --- |
   | `DATA_DIR` | Absolute path to the data root containing `original_data/`; defaults to the repository's `data` directory |
   | `PYTHON_EXECUTABLE` | Python command or absolute path to the Python executable |
   | `LOAD_TO_DB` | `Y` loads MySQL after preparing CSVs; `N` prepares CSVs and plots only |
   | `DB_HOST`, `DB_PORT` | MySQL address; defaults `localhost`, `3306` |
   | `DB_NAME` | Target schema; default `financial_dw`. Use `financial_dw_prueba` for a separate test |
   | `DB_USER`, `DB_PASSWORD` | Your MySQL credentials; do not save passwords in versioned files |

7. Run the job. It executes assets, macros and the MySQL load in that order.
   The jobs also invoke the Python helpers, so no separate Python execution is
   needed for the normal workflow.

Python is launched through a shared Java ProcessBuilder job on Windows, Linux
and macOS. Set `PYTHON_EXECUTABLE` to the Python executable on the machine that
runs Spoon (or a name on its PATH). No Windows command shell is hard-coded.

Normal runs use the saved Wikidata data and do not require a Wikidata connection.
To download metadata again, run [job_dimensiones.kjb](jobs/job_dimensiones.kjb)
with `MODE=refresh-wikidata`.

To test separately, copy the required original sources into
`data_prueba/original_data/` and set `DATA_DIR` to the absolute path of
`data_prueba`. The jobs create their outputs there using the repository's config.
You do not need to copy previous results or generated dimensions. See the
[job instructions](jobs/README.md) for Windows, Linux and macOS settings and completion checks.

See [the transformation README](transformations/README.md#check-the-results)
for the expected outputs and checks after execution.

## Main results

- `dim_asset.csv`, `dim_geography_of_analysis.csv` and `dim_date.csv`.
- `fact_asset_performance.csv`: one observation per asset, date and investment geography.
- `fact_macro_observations.csv`: one row per date and geography, with indicator columns.
- Asset and macro outlier reports and box plots.
- Macro validation rejection and duplicate reports.
- `VIX_with_fear_bins.csv`: VIX data with Low, Medium or High Fear categories.
- Asset enrichment report and SQL to load the dimensions.
- Populated MySQL dimensions and fact tables, and `transformed_data/dw/conteos_carga.csv`.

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
| [models](models/README.md) | Conceptual/logical diagrams and MySQL schema |
| [rdf](rdf/README.md) | Triplet generators, validators and Schema.org examples |
| [visualization](visualization/README.md) | Crisis analysis notebooks and figures |

The RDF and analytical visualization scripts are separate from `job_etl.kjb`.
[download_yfinance_data.py](download_yfinance_data.py) is a standalone Yahoo
Finance download example: currently it downloads VT to `data/VT.csv`. It is not
the batch acquisition step for all ETL inputs; the ETL reads the supplied source
CSVs listed in the data README.

## MySQL

[job_cargar_dw.kjb](jobs/job_cargar_dw.kjb), called by the main job, creates
missing tables using [the schema](models/asset_database_estructura.sql),
executes Pentaho's generated `load_dimensions.sql`, and runs the two native
fact-loading transformations. Database lookup steps resolve `date`, `asset_id`
and `geo_code` to their database keys; Insert/update steps preserve the composite
keys on repeat runs. Existing tables are not dropped. A different existing table
layout must be brought into agreement with the schema before loading.

CSV facts keep their natural identifiers for RDF and notebooks. SQL loading
preserves null measurements and outliers. The final transformation saves the
five table counts. With the supplied data these are 13 assets, 9 geographies,
13,439 dates, 80,078 asset facts and 15,637 macro facts.

[financial_dw_completo.sql](models/financial_dw_completo.sql) is a restorable
export of the five populated tables. It is an alternative delivery artifact;
normal preparation and loading run through Pentaho. See the
[job README](jobs/README.md) for a complete test and rerun instructions.

## Report

The final [report](informe/informe_practica.pdf), its
[LaTeX source](informe/informe_practica.tex) and figures are
in [informe](informe/). The [ZIP](informe/informe_practica_latex.zip)
contains the files needed to compile it on another computer or in Overleaf.
The report uses a single-column article layout: 10 content pages, plus cover,
index and references. Compile `informe_practica.tex` with pdfLaTeX twice to update
the index and figure references.

## License

Original project code and documentation are licensed under the [MIT License](LICENSE).
Third-party datasets, libraries and templates retain their original licenses
and terms of use; the project license does not replace those conditions.
