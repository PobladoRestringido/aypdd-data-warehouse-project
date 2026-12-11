# Financial Data Warehouse

University project integrating financial asset prices and macroeconomic context
with Pentaho Data Integration, MySQL, RDF/Schema.org and analytical visualizations.

**Authors:** Mohamed Arahouani Khallada, Pablo Reig Sánchez,
Julio Alfonso de la Torre León and Jorge Izquierdo Baeza.

## Questions

1. Which asset classes offer higher returns and better Sharpe/Sortino ratios, and how does this vary by region and period?
2. Which assets perform best/worst in crises?
3. Which assets are more volatile over short, medium and long horizons?
4. Which assets beat inflation over short and long horizons?
5. Do crises coincide with high inflation?
6. How do asset correlations change between calm and crisis periods?

The report develops questions 2 and 5, implemented in the
[visualization notebooks](visualization/README.md), separately from the ETL.
The other questions guide the warehouse design.

[![Conceptual model](informe/figuras/diagrama_conceptual.png)](models/conceptual_star_diagram.xml)

## Quick start

1. Retrieve the data with Git LFS; install PDI/Java, Python dependencies and MySQL Connector/J.
2. Open `jobs/job_etl.kjb`, configure the local data/Python paths and database connection, and run.
3. Follow [instrucciones.md](instrucciones.md) for exact parameters, success checks, RDF and graph commands.

The launcher supports Windows, Linux and macOS. File preparation has been tested
on Windows and Ubuntu; a native Mac run is not claimed. Normal ETL runs reuse
saved Wikidata metadata. Outliers remain in the facts and are copied to reports.
The supplied inputs produce 80,078 asset facts, 15,637 macro rows and three shared
dimensions. Data licences and acquisition references are documented with the sources.

Temporary ETL files and local execution logs are intentionally omitted from Git.
Running `jobs/job_etl.kjb` regenerates the intermediate files and all ETL results
from the supplied original data and `config/`: dimensions, facts, reports and
box plots, plus MySQL loading when `LOAD_TO_DB=Y`. RDF and the analytical
notebooks are run separately as described in the instructions.

## Repository map

| Location | Purpose |
| --- | --- |
| [data](data/README.md) | Source URLs, series codes, acquisition references, discarded inputs, units, coverage and results |
| [config](config/README.md) | Reviewed catalogs, investment geography and Wikidata settings |
| [jobs](jobs/README.md) | Workflow and job responsibilities |
| [transformations](transformations/README.md) | Every transformation and its business rules |
| [scripts](scripts/README.md) | Wikidata and box-plot helpers |
| [models](models/README.md) | Warehouse diagrams, schema and populated SQL export |
| [rdf](rdf/README.md) | Triplet generation and validation |
| [visualization](visualization/README.md) | Two analytical notebooks and report charts |
| [download_yfinance_data.py](download_yfinance_data.py) | Standalone Yahoo VT download example |
| [informe](informe/informe_practica.pdf) | Report; LaTeX source and compilation ZIP alongside it |

## Licence

Original code/documentation use the [MIT licence](LICENSE). Provider datasets keep
their own terms, listed in [data](data/README.md#source-terms). The MIT licence does
not grant new rights over Yahoo, FRED, BIS or other providers' data.
