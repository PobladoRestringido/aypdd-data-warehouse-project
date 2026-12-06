"""Postprocessing called by Pentaho: shared calendar/SQL and macro box plots."""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("assets", "macro", "dimensions", "catalogs", "refresh-wikidata"))
    parser.add_argument("data_dir", type=Path)
    args = parser.parse_args()
    command = [sys.executable, str(ROOT / 'prepare_dimensions.py'),
               '--data-dir', str(args.data_dir)]
    if args.mode in ('catalogs', 'refresh-wikidata'):
        command.append('--catalogs-only')
    if args.mode == 'refresh-wikidata':
        command.append('--refresh-wikidata')
    subprocess.run(command, check=True)
    if args.mode == "macro":
        subprocess.run([
            sys.executable, str(ROOT / "diagrama_caja.py"),
            str(args.data_dir / "transformed_data/macro/clean"), "value",
            "--pattern", "*_clean.csv", "--group-by", "geo_code", "indicator",
            "--output-dir", str(args.data_dir / "transformed_data/macro/boxplots"),
            "--no-show",
        ], check=True)


if __name__ == "__main__":
    main()
