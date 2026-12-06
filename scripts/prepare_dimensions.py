"""Create dimension CSVs, the calendar and their MySQL load file."""

import argparse
import csv
import json
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET_COLUMNS = [
    "asset_id", "ticker", "asset_class", "sub_asset_class", "currency_listed",
    "creation_date", "vehicle_type", "replication_method", "distribution_policy",
    "bolsa_domicile", "country_domicile", "region_domicile", "continent_domicile",
    "development_domicile", "spain_exposure", "china_exposure", "us_exposure",
    "japan_exposure", "canada_exposure", "america_exposure", "asia_exposure",
    "europe_exposure", "developed_exposure", "emerging_exposure", "is_global",
    "is_commodity",
]
GEO_COLUMNS = ["geo_code", "country", "region", "continent", "development"]


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def write_csv(path, records, columns):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(records)


def build_catalogs(data_dir, config_dir):
    assets = read_json(config_dir / "assets.json")
    geographies = read_json(config_dir / "geographies.json")
    mapping = read_json(config_dir / "asset_geography.json")
    wikidata = read_json(config_dir / "wikidata_snapshot.json")
    sources = []

    for asset in assets:
        source = wikidata["assets"].get(asset["asset_id"], {})
        for column, claim in source.get("fields", {}).items():
            # Fill missing attributes; keep values already entered in the catalog.
            if not asset.get(column):
                asset[column] = claim["value"]
            if asset[column] == claim["value"]:
                sources.append({
                    "asset_id": asset["asset_id"], "column": column,
                    "property": claim["property"], "value": claim["value"],
                    "retrieved_at": wikidata["retrieved_at"],
                    "source_url": source["source_url"],
                })

        # Domicile attributes come from its country, not its investment market.
        for geography in geographies:
            if geography["country"] != "N/A" and geography["country"] == asset.get("country_domicile"):
                for column, field in [
                    ("region_domicile", "region"), ("continent_domicile", "continent"),
                    ("development_domicile", "development"),
                ]:
                    if not asset.get(column):
                        asset[column] = geography[field]

        for column in ASSET_COLUMNS:
            asset.setdefault(column, "")

    dimensions = data_dir / "original_data/dimensions"
    write_csv(dimensions / "dim_asset.csv", assets, ASSET_COLUMNS)
    write_csv(dimensions / "dim_geography_of_analysis.csv", geographies, GEO_COLUMNS)
    write_csv(data_dir / "original_data/mappings/asset_geography.csv",
              [{"asset_id": asset, "geo_code": geo} for asset, geo in mapping.items()],
              ["asset_id", "geo_code"])
    write_csv(data_dir / "original_data/enrichment/wikidata_asset_metadata.csv", sources,
              ["asset_id", "column", "property", "value", "retrieved_at", "source_url"])
    return assets, geographies


def sql_value(value):
    if value in (None, "", "N/A"):
        return "NULL"
    return "'" + str(value).replace("\\", "\\\\").replace("'", "''") + "'"


def insert_sql(table, records, key):
    columns = list(records[0])
    sql = f"INSERT INTO `{table}` (" + ",".join(f"`{c}`" for c in columns) + ") VALUES\n"
    sql += ",\n".join("(" + ",".join(sql_value(row[c]) for c in columns) + ")" for row in records)
    # Update existing rows without changing their keys or erasing known values.
    updates = [f"`{c}`=COALESCE(VALUES(`{c}`),`{c}`)" for c in columns if c != key]
    return sql + "\nON DUPLICATE KEY UPDATE " + ",".join(updates) + ";\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    parser.add_argument("--config-dir", type=Path, default=ROOT / "config")
    parser.add_argument("--catalogs-only", action="store_true")
    parser.add_argument("--refresh-wikidata", action="store_true")
    args = parser.parse_args()

    if args.refresh_wikidata:
        from enrich_wikidata import refresh
        refresh(args.config_dir)
    assets, geographies = build_catalogs(args.data_dir, args.config_dir)
    if args.catalogs_only:
        print("Asset and geography catalogs created.")
        return

    dates = []
    for name in ["assets/fact_asset_performance.csv", "macro/fact_macro_observations.csv"]:
        path = args.data_dir / "transformed_data" / name
        if path.exists():
            dates.extend(date.fromisoformat(row["date"]) for row in read_csv(path))
    if not dates:
        raise ValueError("Generate a fact CSV before creating the calendar.")

    calendar = []
    current, last = min(dates), max(dates)
    weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    while current <= last:
        calendar.append({
            "date_key": current.strftime("%Y%m%d"), "day": current.isoformat(),
            "week_day": weekdays[current.weekday()], "month": current.month,
            "quarter": (current.month - 1) // 3 + 1, "year": current.year,
        })
        current += timedelta(days=1)
    write_csv(args.data_dir / "original_data/dimensions/dim_date.csv", calendar, list(calendar[0]))

    sql = "-- Select financial_dw and apply models/migrate_dimensions.sql first.\nSTART TRANSACTION;\n"
    sql += insert_sql("dim_asset", assets, "asset_id")
    sql += insert_sql("dim_geography_of_analysis", geographies, "geo_code")
    sql += insert_sql("dim_date", calendar, "date_key")
    sql += "COMMIT;\n"
    output = args.data_dir / "transformed_data/dimensions"
    output.mkdir(parents=True, exist_ok=True)
    (output / "load_dimensions.sql").write_text(sql, encoding="utf-8")
    print(f"Dimensions and SQL created. Calendar: {len(calendar)} days.")


if __name__ == "__main__":
    main()
