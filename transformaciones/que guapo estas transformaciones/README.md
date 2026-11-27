# `transformations/`

This folder contains a bunch of `.ktr` Pentaho transformations, which will later be
orchestrated via jobs and actually used to transform the data.

There's NO need to run these right now. Not until we also learn about Pentaho jobs.

Current transformations with brief explanation:

- `add_daily_returns.ktr`: This transformation takes a given ``ANALYSIS_COLUMN`` as input, then
  creates a new column with the porcentual "row-to-row growth" of said ``ANALYSIS_COLUMN``. This
  "growth" is computed as the difference between the current and previous values of
  `ANALYSIS_COLUMN`, divided by the previous value.

- `remove_junk_headers.ktr`: removes the first couple junk rows from the `yfinance`
  financial time series Jorge downloaded. Also renames column appropriately, and
  switches the Price_Close and Price_Open columns.

- `add_fear_bins.ktr`: performs binning on VIX time series and labels days as "Low
  Fear", "Medium Fear" and "High Fear".

- `outliers.ktr`: analyzes a configurable numeric column and detects outliers using
  the interquartile range (IQR). Values below `Q1 - 1.5 * IQR` or above
  `Q3 + 1.5 * IQR` are flagged and capped at the corresponding limit. The original
  values are preserved and the corrected values are written to a new CSV file.

- `nulos.ktr`: analyzes a configurable numeric column, flags its null values and
  replaces them with the column mean. The original values are preserved and the
  corrected values are written to a new CSV file.
