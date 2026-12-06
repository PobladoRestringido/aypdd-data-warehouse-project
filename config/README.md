# ETL configuration

These files are inputs used to create the dimension CSVs and assign investment
geography. Change the catalogs here rather than editing the generated dimensions.

| File | Contents |
| --- | --- |
| `assets.json` | Asset identifiers, tickers and known attributes using SQL column names |
| `geographies.json` | Geography codes, countries, regions, continents and development classification |
| `asset_geography.json` | Investment/reference geography assigned to each asset |
| `wikidata_assets.json` | Wikidata entity ID and properties to read for each asset |
| `wikidata_snapshot.json` | Downloaded metadata used during normal, offline runs |

## Asset attributes

Use `0/1` for boolean flags and `YYYY-MM-DD` for dates. Leave unknown attributes
empty or omit them. Use `N/A` for text attributes that do not apply. Unknown
exposure percentages must not be replaced with zero.

For Bitcoin and VIX, zero country-portfolio exposure is a project convention
because they do not represent a fund portfolio. It is not a measurement of their
economic relationship with those countries.

Values already supplied in `assets.json` take precedence over downloaded metadata.
Country-based domicile attributes can be completed using `geographies.json`.

## Investment geography

`asset_geography.json` describes where the asset invests, not where the fund is
legally domiciled or where it trades. For example, SPY uses `USA` and EWJ uses
`JPN`, even though both trade in USD. VIX uses `USA` as its reference market.

Keep `geo_code` values consistent with the facts and RDF scripts. Codes such as
`GLOBAL`, `EUROPE` and `EMERGING_GLOBAL` are analytical groupings.

When adding an asset, add its catalog entry, its investment geography and its
source CSV. Add a Wikidata entry only when the entity is known to represent that
asset rather than its issuer or benchmark.

## Wikidata

The configured properties are:

| Property | Target attribute |
| --- | --- |
| `P571` | `creation_date` |
| `P17` | `country_domicile`, for configured funds |
| `P414` | `bolsa_domicile` |

Bitcoin only requests its creation date: its Wikidata country statements concern
legal-tender jurisdictions, not domicile. Dates without day precision and
ambiguous country/exchange values remain pending.

To update the saved download, run [../jobs/job_dimensiones.kjb](../jobs/job_dimensiones.kjb)
in Spoon with `MODE=refresh-wikidata`. Normal runs use the saved download.
Imported values and their sources are written to the enrichment report.

Current entities: [SPY](https://www.wikidata.org/wiki/Q17082716),
[Bitcoin](https://www.wikidata.org/wiki/Q131723),
[GLD](https://www.wikidata.org/wiki/Q2207539) and
[VIX](https://www.wikidata.org/wiki/Q1022987).
Coverage is incomplete; exchange information may need review when listings change.
