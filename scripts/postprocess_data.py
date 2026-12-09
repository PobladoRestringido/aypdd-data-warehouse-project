"""Python tasks called by Pentaho: external metadata download and macro plots."""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("macro", "refresh-wikidata"))
    parser.add_argument("data_dir", type=Path)
    args = parser.parse_args()
    if args.mode == "refresh-wikidata":
        from enrich_wikidata import refresh
        refresh()
    else:
        subprocess.run([
            sys.executable, str(ROOT / "diagrama_caja.py"),
            str(args.data_dir / "transformed_data/macro/clean"), "value",
            "--pattern", "*_clean.csv", "--group-by", "geo_code", "indicator",
            "--output-dir", str(args.data_dir / "transformed_data/macro/boxplots"),
            "--no-show",
        ], check=True)


if __name__ == "__main__":
    main()
