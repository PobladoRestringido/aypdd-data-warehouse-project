"""Download the available asset metadata from Wikidata."""

import csv
import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def get_entity(qid):
    url = f"https://www.wikidata.org/wiki/Special:EntityData/{qid}.json"
    request = urllib.request.Request(url, headers={"User-Agent": "UniversityFinancialDW/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)["entities"][qid]


def property_values(entity, property_id):
    claims = entity.get("claims", {}).get(property_id, [])
    claims = [claim for claim in claims if claim.get("rank") != "deprecated"
              and "P582" not in claim.get("qualifiers", {})]
    preferred = [claim for claim in claims if claim.get("rank") == "preferred"]
    return [claim["mainsnak"]["datavalue"]["value"] for claim in (preferred or claims)
            if "datavalue" in claim["mainsnak"]]


def refresh(config_dir=ROOT / "config"):
    mapping = json.loads((config_dir / "wikidata_assets.json").read_text(encoding="utf-8"))
    data = {"retrieved_at": datetime.now(timezone.utc).isoformat(), "assets": {}}

    for asset, settings in mapping.items():
        qid = settings["qid"]
        entity = get_entity(qid)
        fields = {}
        for column, property_id in settings["fields"].items():
            values = property_values(entity, property_id)
            if column == "creation_date":
                # Do not turn a year-only statement into an invented full date.
                values = [value["time"][1:11] for value in values
                          if value.get("precision") == 11 and value["time"].startswith("+")
                          and value.get("calendarmodel", "").endswith("Q1985727")]
            else:
                ids = {value["id"] for value in values}
                values = []
                if len(ids) == 1:
                    time.sleep(0.5)
                    linked = get_entity(ids.pop())
                    label = linked.get("labels", {}).get("en", {}).get("value")
                    if label:
                        values = [label]
            # Multiple different values need manual interpretation.
            if len(set(values)) == 1:
                fields[column] = {"value": values[0], "property": property_id}

        data["assets"][asset] = {
            "source_url": f"https://www.wikidata.org/wiki/Special:EntityData/{qid}.json",
            "fields": fields,
        }
        print(f"{asset}: {len(fields)} metadata values.")
        time.sleep(0.5)

    # Keep the previous download if an earlier HTTP request failed.
    (config_dir / "wikidata_snapshot.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # This CSV is downloaded source metadata, not a dimension table.
    with (config_dir / "wikidata_snapshot.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=[
            "asset_id", "column", "property", "value", "retrieved_at", "source_url",
        ])
        writer.writeheader()
        for asset, source in data["assets"].items():
            for column, claim in source["fields"].items():
                writer.writerow({"asset_id": asset, "column": column,
                                 "property": claim["property"], "value": claim["value"],
                                 "retrieved_at": data["retrieved_at"], "source_url": source["source_url"]})


if __name__ == "__main__":
    refresh()
