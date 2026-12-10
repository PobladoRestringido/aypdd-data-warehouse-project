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

Its first code cell contains the complete analysis; the following cell is empty.
It resamples US VIX to a monthly mean and defines global-crisis months as VIX
at least 30. Asset prices are the last available close each month; simple returns
are `price / previous_price - 1`. The crisis flag is aligned to the monthly return
index. Assets need at least 24 observed returns, three crisis months and six calm
months to enter the comparison.

The exported `crisis_asset_performance.png` has three panels:

- A VIX timeline with the threshold and shaded crisis episodes.
- Median monthly returns in crisis and calm, sorted by crisis performance;
  color indicates gain/loss and opacity distinguishes the two regimes.
- A heat map of cumulative returns in each consecutive crisis episode, calculated
  as `product(1 + monthly_return) - 1`. Empty cells mean no asset observations.

The cell also prints the median comparison, positive-return proportions, sample
sizes and episode returns. Bitcoin has the highest crisis median in this sample
(7.37%), but only six crisis months; commodities have the lowest (-3.19%). Gold
has a 2.89% crisis median and long Treasuries 1.22%. Outcomes vary by episode:
in the 2008 episode SPY falls about 26.6% while gold gains about 17.7%.
The current graph uses closing-price returns, not a separately calculated
reinvested-dividend total-return series. These comparisons describe the available
history; the notebooks do not change asset prices or remove ETL outliers.

This notebook is independent of the historical inflation cells. It saves the
PNG in the working directory and displays the figure.

## Running the notebooks

Install Jupyter support together with `numpy`, `pandas` and `matplotlib`. Open
the notebooks with `visualization/` as the working directory. For inflation,
execute only the last cell; it also supports the repository root as the working
directory. The asset notebook uses paths relative to `visualization/`.

The notebooks read the main `data/` results. A job run into a test directory does
not switch these inputs automatically. Change the input path explicitly when
analyzing test results. No Internet connection or SQL database is needed to draw
the charts from the existing fact CSVs.
