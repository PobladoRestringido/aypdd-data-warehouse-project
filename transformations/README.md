# `transformations/`

This folder contains a bunch of `.ktr` Pentaho transformations, which will later be
orchestrated via jobs and actually used to transform the data.

There's NO need to run these right now. Not until we also learn about Pentaho jobs.

Current transformations with brief explanation:

- `remove_junk_headers.ktr`: removes the first couple junk rows from the `yfinance`
  financial time series Jorge downloaded. Also renames column appropriately, and
  switches the Price_Close and Price_Open columns.

- `add_fear_bins.ktr`: performs binning on VIX time series and labels days as "Low
  Fear", "Medium Fear" and "High Fear".
