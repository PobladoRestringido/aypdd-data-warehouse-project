"""Create CSV box plots, individually or grouped by country and indicator."""

import argparse
import re
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


def create_box_plot(values, label, csv_file, output_file, show):
    q1 = values.quantile(0.25)
    median = values.median()
    q3 = values.quantile(0.75)
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    outliers = values[(values < lower) | (values > upper)]

    figure, axis = plt.subplots(figsize=(11, 5.5))
    axis.boxplot(
        values.to_numpy(), vert=False, widths=0.45, whis=1.5, patch_artist=True,
        boxprops={"facecolor": "#f58f98", "edgecolor": "#666666", "linewidth": 1.5},
        medianprops={"color": "#ffd84d", "linewidth": 2.2},
        whiskerprops={"color": "#7777dd", "linewidth": 1.5},
        capprops={"color": "#555555", "linewidth": 1.5},
        flierprops={"marker": "o", "markerfacecolor": "#8bc99a",
                   "markeredgecolor": "#4f8a5b", "markersize": 6, "alpha": 0.8},
    )
    axis.set_yticks([1], [label])
    axis.set_xlabel(label)
    axis.set_title(
        f"Box plot of '{label}' - {csv_file.name}\n"
        f"Q1={q1:.6g} | Median={median:.6g} | Q3={q3:.6g} | "
        f"IQR={iqr:.6g} | Outliers={len(outliers)}"
    )
    axis.axvline(lower, color="#4f8a5b", linestyle="--", linewidth=1.2,
                 label=f"Lower limit: {lower:.6g}")
    axis.axvline(upper, color="#a64b4b", linestyle="--", linewidth=1.2,
                 label=f"Upper limit: {upper:.6g}")
    axis.grid(axis="x", linestyle=":", alpha=0.45)
    axis.legend(loc="best")
    figure.tight_layout()
    output_file.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output_file, dpi=160, bbox_inches="tight")
    if show:
        plt.show()
    plt.close(figure)
    print(f"Saved: {output_file} ({len(outliers)} outliers)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("column")
    parser.add_argument("--group-by", nargs="+", default=[])
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--pattern", default="*.csv")
    parser.add_argument("--assets-file", type=Path)
    parser.add_argument("--delimiter")
    parser.add_argument("--decimal", default=".")
    parser.add_argument("--encoding", default="utf-8-sig")
    parser.add_argument("--no-show", action="store_true")
    args = parser.parse_args()

    if args.csv_path.is_dir():
        if args.assets_file:
            assets = pd.read_csv(args.assets_file)
            files = [args.csv_path / f"{asset}_data.csv" for asset in assets["asset_id"].dropna()]
        else:
            files = sorted(args.csv_path.glob(args.pattern))
    else:
        files = [args.csv_path]
    if not files:
        raise FileNotFoundError("No matching CSV files.")
    if args.output and (len(files) != 1 or args.group_by):
        raise ValueError("Use --output-dir for multiple plots.")

    for csv_file in files:
        separator = "\t" if args.delimiter == r"\t" else args.delimiter
        data = pd.read_csv(csv_file, sep=separator, engine="python",
                           decimal=args.decimal, encoding=args.encoding)
        # Match column names without depending on capitalization or outer spaces.
        columns = {str(column).strip().lower(): column for column in data.columns}
        column = columns[args.column.strip().lower()]
        groups = [columns[name.strip().lower()] for name in args.group_by]
        if groups:
            series = data.groupby(groups, dropna=False, sort=True)
        else:
            series = [((), data)]

        for keys, frame in series:
            keys = keys if isinstance(keys, tuple) else (keys,)
            group = "_".join(str(key) for key in keys)
            label = f"{group}: {column}" if groups else column
            values = pd.to_numeric(frame[column], errors="coerce")
            values = values.replace([float("inf"), -float("inf")], float("nan")).dropna()
            if values.empty:
                print(f"No numeric values: {csv_file.name}, {label}")
                continue
            name = f"{group}_{column}" if groups else column
            safe_name = re.sub(r"[^A-Za-z0-9_-]+", "_", name).strip("_") or "column"
            directory = args.output_dir or csv_file.parent
            output = args.output or directory / f"{csv_file.stem}_{safe_name}_boxplot.png"
            create_box_plot(values, label, csv_file, output, show=not args.no_show)


if __name__ == "__main__":
    main()
