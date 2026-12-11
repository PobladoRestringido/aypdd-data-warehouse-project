# Pentaho jobs

Start with [job_etl.kjb](job_etl.kjb). It calls the other jobs automatically.

## Main execution order

```text
job_etl.kjb
  -> job_limpieza_assets.kjb
       -> job_dimensiones.kjb (MODE=catalogs)
       -> clean_all_junk_rows_in_yfinance_data.kjb
       -> job_serie_asset.kjb (once per asset)
       -> consolidate asset facts and create box plots
       -> job_dimensiones.kjb (MODE=dimensions)
  -> job_limpieza_macro.kjb
       -> job_dimensiones.kjb (MODE=catalogs)
       -> job_serie_macro.kjb (once per configured series)
       -> consolidate macro facts
       -> job_dimensiones.kjb (MODE=dimensions)
       -> create macro box plots
  -> job_cargar_dw.kjb (when LOAD_TO_DB=Y)
       -> create database and missing tables
       -> execute generated dimension load SQL
       -> load asset facts, then macro facts
       -> save the five database row counts
```

Source CSVs and [../config](../config/README.md) must be available before running.
Generated dimension CSVs are created by the catalog step; they are not required
as manually prepared inputs.

## Parameters

`DATA_DIR` and `PYTHON_EXECUTABLE` apply to preparation jobs. Database
parameters are declared by `job_etl.kjb` and `job_cargar_dw.kjb`; `LOAD_TO_DB`
is a switch on the main job only. Set them in Spoon as applicable:

| Parameter | Meaning |
| --- | --- |
| `DATA_DIR` | Absolute path to the data root containing `original_data/`; default resolves to the repository's `data` folder |
| `PYTHON_EXECUTABLE` | Python command or absolute executable path; default is `python`. This environment needs pandas and matplotlib |
| `LOAD_TO_DB` | Main job only: `Y` (default) includes the MySQL load; `N` skips it |
| `DB_HOST` / `DB_PORT` | MySQL address, defaults `localhost` / `3306` |
| `DB_NAME` | MySQL schema, default `financial_dw`; use a new name for a clean test |
| `DB_USER` / `DB_PASSWORD` | MySQL user (default `root`) and password (empty by default) |

The parent jobs pass the file paths and series parameters to their child jobs.
The `MODE` parameter displayed by `job_etl.kjb` can keep its default value;
the pipeline chooses the required catalog and postprocessing modes itself.

## Running and checking in Spoon

1. Open `job_etl.kjb`, select `Pentaho local` and use `Basic` logging.
2. Set `DATA_DIR`, `PYTHON_EXECUTABLE`, the MySQL parameters and `LOAD_TO_DB=Y`,
   then run the job. You do not need to execute SQL manually first.
3. Check that the final `Success`, `assets` and `macro` entries finish with
   `result=[true]`, and that no step reports an error. The `carga_dw` entry and
   its final `Success` must also succeed when loading is enabled.
4. Check the [final results](../data/README.md#final-results) inside the selected
   data root: both fact CSVs, all three dimensions, reports, box plots, the VIX
   fear-category CSV, enrichment report, dimension load SQL and
   `transformed_data/dw/conteos_carga.csv`. Open MySQL Workbench, refresh Schemas
   and query the target database to see the inserted rows.

For a separate test, create `data_prueba/original_data/` with the required source
files and keep their original subfolders. Set `DATA_DIR` to the absolute path
of `data_prueba`; configuration still comes from the repository's `config/`.
The jobs generate their working files and results automatically. Running again
rewrites the configured output files, so deleting results first is unnecessary.

Python calls use [job_ejecutar_python.kjb](job_ejecutar_python.kjb), which
launches the executable and its arguments through Java ProcessBuilder. No
Windows command shell, batch file or Unix shell is required. Paths with spaces
are passed as individual arguments; do not add quote characters to the parameter
values in Spoon. File URIs are converted using Java's native path handling.
The launcher writes Python output to the job log and fails on a nonzero exit
code. It sets UTF-8 output and Matplotlib's Agg backend for headless plotting.
After editing KJB/KTR files outside Spoon, reopen them before running.

See [check the results](../transformations/README.md#check-the-results) for the
expected row counts and output files for the supplied sources and catalogs.
These counts may change when the inputs change.

## Job responsibilities

| Job | Purpose |
| --- | --- |
| `job_etl.kjb` | Run assets, macros and optionally the MySQL load |
| `job_ejecutar_python.kjb` | Shared Windows/Linux/macOS launcher; execute the command supplied by one result row and propagate failures |
| `job_cargar_dw.kjb` | Create the target schema/tables if absent, load dimensions, resolve keys and insert/update both facts, then save table counts |
| `job_limpieza_assets.kjb` | Prepare catalogs, clean Yahoo files, process each asset, consolidate facts and create asset box plots |
| `clean_all_junk_rows_in_yfinance_data.kjb` | Remove Yahoo metadata rows, calculate daily returns and add VIX fear categories |
| `job_serie_asset.kjb` | Produce one asset's facts and report unusual daily returns |
| `job_limpieza_macro.kjb` | Process the configured macro series, consolidate their facts and create grouped box plots |
| `job_serie_macro.kjb` | Adapt a source, map geography, validate, deduplicate and report outliers |
| `job_dimensiones.kjb` | Create shared dimension catalogs, refresh Wikidata or generate calendar/load SQL, depending on MODE |

The macro job processes GDP, World Bank unemployment, US unemployment, OECD
inflation, Japanese inflation, policy rates for the US/Canada/euro area/China/Japan,
and VIX. Each series passes its adapter, source filename, indicator and validation
limits to `job_serie_macro.kjb`.

## Dimension job modes

| MODE | Action |
| --- | --- |
| `catalogs` | Generate asset/geography catalogs, investment mapping and enrichment report |
| `dimensions` | Also generate the date dimension and dimension load SQL from available fact dates |
| `refresh-wikidata` | Download Wikidata metadata, save it and regenerate catalogs |

`dimensions` is the default when running the dimension job by itself and needs
at least one available fact CSV. Each main pipeline calls `catalogs` before it
processes source data and generates the full dimension outputs at the end.

Dimension preparation is implemented in the six `dim_01` through `dim_06`
[Pentaho transformations](../transformations/README.md#shared-dimensions).
They read CSV catalogs, join downloaded Wikidata values, generate calendar rows
and write dimension CSVs and SQL. Python is used only for downloading Wikidata
and plotting; `MODE=catalogs` and `MODE=dimensions` do not invoke Python.

Outlier detection preserves the observations and copies anomalies to reports.
Validation rejections and duplicates have separate reports. `job_cargar_dw`
executes the generated dimension SQL and loads facts natively. RDF generation
and analytical visualization notebooks remain separate.

## MySQL connection

Install MySQL 8 and run its server. Place
[MySQL Connector/J 8.4.0](https://repo.maven.apache.org/maven2/com/mysql/mysql-connector-j/8.4.0/mysql-connector-j-8.4.0.jar)
in the Pentaho installation's `lib/` folder and restart Spoon. The jar is a
local dependency, not a repository file. The loading job connects first to
`information_schema`, creates `DB_NAME` if necessary, and selects it for loading.
The configured user needs permission to create the schema/tables and to select,
insert and update their rows. If these permissions are managed separately, an
administrator can create the schema/tables first.

Enter your own password in Spoon's run parameters; do not commit it. The saved
connections use `${DB_PASSWORD}`. After editing a KJB/KTR outside Spoon, reopen
it so Spoon reads the saved file.

## Test the complete preparation and load

1. Copy only the 23 required downloaded CSVs, preserving their subfolders, to a
   new data root such as `data_prueba/original_data/`. Use the source list in
   [data/README.md](../data/README.md#required-sources). Generated dimensions,
   previous facts and plots are not inputs for this test.
2. Open `job_etl.kjb`. Set `DATA_DIR` to the absolute path of `data_prueba`,
   `PYTHON_EXECUTABLE` to your installed Python, `LOAD_TO_DB=Y`, and
   `DB_NAME=financial_dw_prueba`. Keep `DB_HOST=localhost`, `DB_PORT=3306` and
   enter your MySQL user/password. Choose an unused database name to start empty.
3. Run with `Pentaho local` and `Basic` logging. The job prepares all CSVs and
   plots, loads dimensions before facts, and writes the counts file. With the
   supplied sources the expected counts are:

   | Table | Rows |
   | --- | ---: |
   | `dim_asset` | 13 |
   | `dim_geography_of_analysis` | 9 |
   | `dim_date` | 13,439 |
   | `fact_asset_performace` | 80,078 |
   | `fact_macro_observations` | 15,637 |

4. In Workbench select `financial_dw_prueba`, refresh its tables and run e.g.
   `SELECT * FROM fact_asset_performace LIMIT 20;`. Check the counts against
   `transformed_data/dw/conteos_carga.csv` and both fact CSVs. The SQL asset
   table keeps the original schema spelling `performace`.
5. Run `job_cargar_dw.kjb` again with the same `DATA_DIR` and database parameters.
   Counts must remain the same: existing composite keys are updated, not
   duplicated. You do not need to delete the first results.

`job_cargar_dw.kjb` alone needs the two consolidated fact CSVs and the generated
`transformed_data/dimensions/load_dimensions.sql`. Use it when preparation is
already complete. It never invokes Python. A missing dimension lookup stops
the load rather than inventing a key. Loading commits in batches of 1,000;
if interrupted, correct the cause and rerun. Rows absent from a later input
are not deleted automatically: use a new database for a comparison from zero.

`LOAD_TO_DB=N` lets you prepare CSVs/plots without MySQL. The final main-job
success then refers only to file preparation, not database loading.

## Windows, Linux and macOS setup

Use Pentaho Data Integration with a Java runtime supported by that PDI version
(the project is tested with PDI 10.2 and Java 17). Install a PDI distribution
matching your system and processor, particularly on Apple Silicon. Install
Python 3.11 or later and run `python -m pip install -r requirements.txt` from
the repository root; on Linux/macOS the command may be `python3` instead.
A virtual environment is supported and avoids changing global packages.

Set `PYTHON_EXECUTABLE` to that environment's executable, for example:

| Platform | Example parameter value |
| --- | --- |
| Windows | `C:/path/to/venv/Scripts/python.exe` |
| Linux | `/home/user/venv/bin/python` |
| macOS | `/Users/user/venv/bin/python` |

An executable name on PATH, such as `python` or `python3`, also works. This
parameter is one executable, not a command containing flags. `DATA_DIR` is the
absolute local path to the data root on that machine. Keep the repository's
folder layout and filename capitalization. Normal ETL runs use saved Wikidata
metadata and do not require Internet access; refreshing Wikidata does.

For MySQL, copy Connector/J to that PDI installation's `lib/`, restart Spoon,
and set the host, port, schema and credentials belonging to the professors'
installation. These connection values are not portable credentials. Run
`job_etl.kjb` with `LOAD_TO_DB=Y` to include loading. The same row-count checks
and repeat-load instructions above apply on every supported platform.

The complete file-preparation flow (`LOAD_TO_DB=N`) has been tested with PDI
10.2 and Java 17 on Windows and Ubuntu under WSL. Both runs generated the same
fact CSVs, three dimensions, dimension SQL and outlier reports byte for byte,
and each produced 38 box plots. A deliberate Python exit code 7 was also
checked to fail the parent job. MySQL loading uses the unchanged native PDI
steps documented above. The launcher and path handling support macOS too,
but no run on a Mac has been performed in this environment.
