# Python helpers

These scripts support the [Pentaho jobs](../jobs/README.md). During the normal
ETL they run automatically through job Shell entries using `PYTHON_EXECUTABLE`.

Python handles Wikidata requests, dimension/calendar/SQL generation and plotting.
The time-series cleaning, return calculations, validation, deduplication and
outlier detection are implemented in Pentaho transformations.

## Scripts

### `prepare_dimensions.py`

Reads the [configuration catalogs](../config/README.md), fills missing asset
attributes with the saved Wikidata values and writes the dimensions, investment
mapping and enrichment report. Catalog values already entered take precedence.

It builds `dim_date.csv` from the earliest to latest available fact date, including
weekends and leap days. It also generates `load_dimensions.sql` for MySQL.

Options:

- `--data-dir`: data root; defaults to the repository's data directory.
- `--config-dir`: catalog directory; defaults to config/.
- `--catalogs-only`: generate catalogs without requiring fact files.
- `--refresh-wikidata`: download metadata before preparing the catalogs.

Blank values and N/A become SQL NULL. The SQL inserts or updates dimension rows
while preserving database-assigned keys. The script does not connect to MySQL.

### `enrich_wikidata.py`

Reads each configured Wikidata entity and the properties mapped to existing
asset columns. It downloads available inception, country and exchange values
and saves them in `config/wikidata_snapshot.json`.

Only full-date inception values and unambiguous countries/exchanges are imported.
Bitcoin does not request country metadata. Missing properties remain unfilled.
Normal jobs reuse the saved download; run the dimension job with
`MODE=refresh-wikidata` when you want to update it.

This script uses the Python standard library and needs Internet access to download.

### `postprocess_data.py`

Receives a mode and the data directory from Pentaho:

| Mode | Action |
| --- | --- |
| `catalogs` | Generate catalogs |
| `refresh-wikidata` | Update Wikidata and generate catalogs |
| `assets` or `dimensions` | Generate catalogs, calendar and dimension SQL |
| `macro` | Generate dimensions/SQL and then macro box plots |

Asset box plots are called separately by the asset job. Subprocess errors are
returned to the parent job.

### `diagrama_caja.py`

Draws a numeric column from one CSV or a directory of CSVs. It uses pandas and
matplotlib and saves a PNG with quartiles, median and 1.5 IQR limits.

```powershell
python scripts/diagrama_caja.py path/to/file.csv column_name --output plot.png --no-show
```

For multiple plots, use `--output-dir`. `--assets-file` selects the asset files
from their catalog, and `--group-by geo_code indicator` separates macro series.
Other options include `--pattern`, `--delimiter`, `--decimal` and `--encoding`.

Missing/non-numeric values are excluded from the plot. The script does not modify
source values. Box plots use IQR only; Pentaho outlier reports also use z-scores,
so their anomaly counts can differ.
