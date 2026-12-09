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
```

Source CSVs and [../config](../config/README.md) must be available before running.
Generated dimension CSVs are created by the catalog step; they are not required
as manually prepared inputs.

## Parameters

Set these in Spoon for the main job or either individual pipeline:

| Parameter | Meaning |
| --- | --- |
| `DATA_DIR` | Absolute path to the data root containing `original_data/`; default resolves to the repository's `data` folder |
| `PYTHON_EXECUTABLE` | Python command or absolute executable path; default is `python`. This environment needs pandas and matplotlib |

The parent jobs pass the file paths and series parameters to their child jobs.
The `MODE` parameter displayed by `job_etl.kjb` can keep its default value;
the pipeline chooses the required catalog and postprocessing modes itself.

## Running and checking in Spoon

1. Open `job_etl.kjb`, select `Pentaho local` and use `Basic` logging.
2. Set `DATA_DIR` and `PYTHON_EXECUTABLE` if necessary, then run the job.
3. Check that the final `Success`, `assets` and `macro` entries finish with
   `result=[true]`, and that no step reports an error.
4. Check the [final results](../data/README.md#final-results) inside the selected
   data root: both fact CSVs, all three dimensions, reports, box plots, the VIX
   fear-category CSV, enrichment report and dimension load SQL.

For a separate test, create `data_prueba/original_data/` with the required source
files and keep their original subfolders. Set `DATA_DIR` to the absolute path
of `data_prueba`; configuration still comes from the repository's `config/`.
The jobs generate their working files and results automatically. Running again
rewrites the configured output files, so deleting results first is unnecessary.

The Python Shell entries currently use `C:/Windows/System32/cmd.exe`. Adjust
this path in `job_dimensiones`, `job_limpieza_assets` and `job_limpieza_macro`
if Windows is installed elsewhere. `${SystemRoot}` was not expanded by PDI
in the tested setup. After editing job files externally, reopen them in Spoon
before running to use the saved version.

The full test on 2026-12-06 produced 80,078 asset fact rows, 15,637 macro fact
rows, 13 asset box plots and 25 macro box plots. Counts describe the current
sources and catalogs; they may change when the inputs change. See the
[verified run](../transformations/README.md#verified-run) for the GitHub comparison.

## Job responsibilities

| Job | Purpose |
| --- | --- |
| `job_etl.kjb` | Run assets followed by macros |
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
Validation rejections and duplicates have separate reports. The jobs generate
SQL files but do not execute SQL against MySQL, and do not run the RDF or
analytical visualization notebooks.
