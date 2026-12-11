# Python helpers

These scripts support the [Pentaho jobs](../jobs/README.md). During the normal
ETL they run automatically through `job_ejecutar_python.kjb` using
`PYTHON_EXECUTABLE`. The shared launcher uses Java ProcessBuilder on Windows,
Linux and macOS and selects a headless plotting backend.

Python handles Wikidata requests and plotting. Pentaho transformations prepare
the dimensions, calendar, investment mapping, enrichment report and load SQL,
as well as time-series cleaning, return calculations, validation, deduplication
and outlier detection.

## Scripts

### `enrich_wikidata.py`

Reads each configured Wikidata entity and the properties mapped to existing
asset columns. It downloads available inception, country and exchange values
and saves the source download in `config/wikidata_snapshot.json` and the values
and provenance in `config/wikidata_snapshot.csv`. Pentaho reads this CSV and
combines it with the reviewed catalogs to generate the dimensions.

Only full-date inception values and unambiguous countries/exchanges are imported.
Bitcoin does not request country metadata. Missing properties remain unfilled.
Normal jobs reuse the saved download; run the dimension job with
`MODE=refresh-wikidata` when you want to update it.

This script uses the Python standard library and needs Internet access to download.

### `postprocess_data.py`

Receives a mode and the data directory from Pentaho:

| Mode | Action |
| --- | --- |
| `refresh-wikidata` | Download Wikidata metadata; Pentaho prepares the catalogs afterwards |
| `macro` | Generate macro box plots |

Asset box plots are called separately by the asset job. This helper does not
generate dimensions, calendar rows or SQL, or connect to MySQL. Subprocess errors
are returned to the parent job.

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
