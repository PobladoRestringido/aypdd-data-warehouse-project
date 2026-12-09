# Financial visualizations

These notebooks read the fact CSVs produced by the Pentaho ETL. They derive
monthly series for analysis without modifying the facts, dimensions or RDF files.
They are run separately from `jobs/job_etl.kjb`.

## Inflation during crises

`crisis_and_inflation.ipynb` answers: **Do crisis periods come with higher inflation?**

The **last cell is the final version**. It includes its own imports, data
preparation and plotting code, so it can be run in a fresh kernel. Earlier cells
and their outputs are retained as development history; they are not the current
analysis and do not need to be executed. There is no `crisis_inflation.py` script.

The final cell reads `data/transformed_data/macro/fact_macro_observations.csv` and:

- Aggregates daily US VIX observations to a monthly mean.
- Builds monthly inflation series from `CPI_level`, which contains year-on-year
  percentage changes, rather than a price-index level.
- Uses annual real GDP growth to label each country's months, carrying each
  annual crisis flag forward within the year.
- Keeps two separate definitions: a **local crisis** is negative GDP growth for
  that geography; a **global crisis** is monthly-average VIX **at least 30**.
  Missing crisis flags are treated as false in the current calculation.
- Draws a VIX timeline and two box-plot panels comparing inflation in calm and
  crisis periods. The box plots show medians, means, individual observations and
  1.5-IQR whiskers; the timeline shades global-crisis months.

The final chart uses a light background with blue for calm periods and red for
crisis periods. The cell displays it and overwrites `crisis_inflation.png` at
200 dpi. The PNG is the exported version of this final cell.

With the current fact CSV, pooled median inflation is 2.18% in local calm periods
versus 0.96% in local crises, and 2.11% in global calm periods versus 1.50% in
global crises. The correlation between monthly VIX and inflation is about -0.10.
These are descriptive comparisons across the available country-month
observations; they do not establish that crises cause lower inflation.

## Asset performance during crises

`crisis_and_asset_performance.ipynb` reads both fact CSVs:

- `data/transformed_data/assets/fact_asset_performance.csv`
- `data/transformed_data/macro/fact_macro_observations.csv`

It uses monthly VIX to identify global-crisis periods and derives monthly asset
returns from month-end prices. It exports `crisis_asset_performance.png`. This
notebook is independent of the historical inflation cells.

## Running the notebooks

Install Jupyter support together with `numpy`, `pandas` and `matplotlib`. Open
the notebooks with `visualization/` as the working directory. For inflation,
execute only the last cell; it also supports the repository root as the working
directory. The asset notebook uses paths relative to `visualization/`.

The notebooks read the main `data/` results. A job run into a test directory does
not switch these inputs automatically. Change the input path explicitly when
analyzing test results. No Internet connection or SQL database is needed to draw
the charts from the existing fact CSVs.
