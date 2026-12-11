# Pentaho jobs

Execution parameters and commands are centralized in [instrucciones.md](../instrucciones.md).
Source definitions and outputs are in [data](../data/README.md).

## Workflow

```text
job_etl
  -> job_limpieza_assets
       -> job_dimensiones (catalogs)
       -> clean_all_junk_rows_in_yfinance_data
       -> job_serie_asset (per catalog asset)
       -> consolidate facts / asset box plots
       -> job_dimensiones (dimensions)
  -> job_limpieza_macro
       -> job_dimensiones (catalogs)
       -> job_serie_macro (11 configured series)
       -> consolidate facts / dimensions / macro box plots
  -> job_cargar_dw (LOAD_TO_DB=Y)
       -> create schema/tables if missing
       -> execute generated dimension SQL
       -> load asset facts / macro facts
       -> query and save the five table counts
```

| Job | Responsibility |
| --- | --- |
| `job_etl.kjb` | Coordinate preparation and optional MySQL loading |
| `job_limpieza_assets.kjb` | Prepare catalogs, clean Yahoo, process assets, consolidate facts and draw boxes |
| `clean_all_junk_rows_in_yfinance_data.kjb` | Remove metadata rows, reorder OHLC fields, calculate returns and classify VIX fear |
| `job_serie_asset.kjb` | Prepare one asset's facts and report unusual daily returns |
| `job_limpieza_macro.kjb` | Configure adapters/series, consolidate macro facts and draw grouped boxes |
| `job_serie_macro.kjb` | Adapt, map geography, validate, deduplicate and report anomalies |
| `job_dimensiones.kjb` | Prepare native Pentaho dimensions or request a Wikidata refresh |
| `job_ejecutar_python.kjb` | Execute one prepared argument row with Java ProcessBuilder; log output and propagate a failed exit code |
| `job_cargar_dw.kjb` | Create missing structures, load dimensions, resolve fact keys and insert/update facts |

## Dimension modes

- `catalogs`: geography/assets/mapping/enrichment from reviewed catalogs and saved Wikidata.
- `dimensions`: also generate the date range, daily calendar and dimension SQL; requires available fact dates.
- `refresh-wikidata`: download metadata with Python, then regenerate catalogs.

Main pipelines choose these modes internally; leave their top-level MODE default.
The six `dim_01` to `dim_06` transformations implement preparation in Pentaho.

## Loading rules

The loading job executes `models/asset_database_estructura.sql` and the generated
`load_dimensions.sql`. `CREATE TABLE IF NOT EXISTS` preserves current tables;
it does not migrate an incompatible old schema. Facts use Database lookup and
Insert/update with their composite keys. Missing dimension keys fail the load.
Measurements commit every 1,000 rows; an interrupted run can be corrected and
repeated. Rows absent from later input are not deleted automatically.
Use a new database name when testing from zero.

## Portability and scope

The Python launcher passes separate arguments without cmd.exe or shell quoting.
File URIs use Java path conversion; UTF-8 output and Agg plotting are configured.
Preparation with the supplied sources was tested on Windows and Ubuntu/WSL:
facts, dimensions, dimension SQL and reports matched byte for byte; both runs
produced 38 plots. Mac uses the same portable launcher but was not run locally.
MySQL loading was tested separately with the documented counts and a repeat load.

RDF generators, analytical scripts and notebooks are separate from `job_etl`.
