"""Create an IQR box plot for a numeric column in a CSV file.

Example:
    python diagrama_caja.py data/file.csv Close
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import pandas as pd


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Create a box plot and detect outliers using the same IQR rule as "
            "the Pentaho transformation: Q1 - 1.5*IQR and Q3 + 1.5*IQR."
        )
    )
    parser.add_argument("csv_file", type=Path, help="Path to the input CSV file.")
    parser.add_argument("column", help="Name of the numeric column to plot.")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Output PNG path. By default it is saved next to the CSV file.",
    )
    parser.add_argument(
        "--delimiter",
        help="CSV delimiter. If omitted, pandas attempts to detect it automatically.",
    )
    parser.add_argument(
        "--decimal",
        choices=(".", ","),
        default=".",
        help="Decimal separator used by the CSV (default: '.').",
    )
    parser.add_argument(
        "--encoding",
        default="utf-8-sig",
        help="CSV encoding (default: utf-8-sig).",
    )
    parser.add_argument(
        "--no-show",
        action="store_true",
        help="Save the plot without opening a window.",
    )
    return parser.parse_args()


def read_csv(csv_file: Path, delimiter: str | None, decimal: str, encoding: str) -> pd.DataFrame:
    if not csv_file.is_file():
        raise FileNotFoundError(f"CSV file not found: {csv_file}")

    options: dict[str, object] = {
        "decimal": decimal,
        "encoding": encoding,
    }
    if delimiter is None:
        options.update({"sep": None, "engine": "python"})
    else:
        options["sep"] = "\t" if delimiter == r"\t" else delimiter

    return pd.read_csv(csv_file, **options)


def find_column(dataframe: pd.DataFrame, requested_name: str) -> str:
    """Find a column exactly, ignoring surrounding whitespace as a fallback."""
    if requested_name in dataframe.columns:
        return requested_name

    normalized = {
        str(column).strip().casefold(): str(column)
        for column in dataframe.columns
    }
    match = normalized.get(requested_name.strip().casefold())
    if match is not None:
        return match

    available = ", ".join(map(str, dataframe.columns))
    raise KeyError(
        f"Column '{requested_name}' was not found. Available columns: {available}"
    )


def default_output_path(csv_file: Path, column: str) -> Path:
    safe_column = re.sub(r"[^A-Za-z0-9_-]+", "_", column).strip("_") or "column"
    return csv_file.with_name(f"{csv_file.stem}_{safe_column}_boxplot.png")


def create_box_plot(
    values: pd.Series,
    column: str,
    csv_file: Path,
    output_file: Path,
    show_plot: bool,
) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError as error:
        raise RuntimeError(
            "matplotlib is required. Install it with: pip install matplotlib"
        ) from error

    q1 = float(values.quantile(0.25))
    median = float(values.median())
    q3 = float(values.quantile(0.75))
    iqr = q3 - q1
    lower_limit = q1 - 1.5 * iqr
    upper_limit = q3 + 1.5 * iqr
    outliers = values[(values < lower_limit) | (values > upper_limit)]

    figure, axis = plt.subplots(figsize=(11, 5.5))
    axis.boxplot(
        values.to_numpy(),
        vert=False,
        widths=0.45,
        whis=1.5,
        patch_artist=True,
        boxprops={"facecolor": "#f58f98", "edgecolor": "#666666", "linewidth": 1.5},
        medianprops={"color": "#ffd84d", "linewidth": 2.2},
        whiskerprops={"color": "#7777dd", "linewidth": 1.5},
        capprops={"color": "#555555", "linewidth": 1.5},
        flierprops={
            "marker": "o",
            "markerfacecolor": "#8bc99a",
            "markeredgecolor": "#4f8a5b",
            "markersize": 6,
            "alpha": 0.8,
        },
    )
    axis.set_yticks([1], [column])
    axis.set_xlabel(column)
    axis.set_title(
        f"Box plot of '{column}' — {csv_file.name}\n"
        f"Q1={q1:.6g} | Median={median:.6g} | Q3={q3:.6g} | "
        f"IQR={iqr:.6g} | Outliers={len(outliers)}"
    )
    axis.axvline(lower_limit, color="#4f8a5b", linestyle="--", linewidth=1.2,
                 label=f"Lower limit: {lower_limit:.6g}")
    axis.axvline(upper_limit, color="#a64b4b", linestyle="--", linewidth=1.2,
                 label=f"Upper limit: {upper_limit:.6g}")
    axis.grid(axis="x", linestyle=":", alpha=0.45)
    axis.legend(loc="best")
    figure.tight_layout()

    output_file.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output_file, dpi=160, bbox_inches="tight")

    print(f"Rows used: {len(values)}")
    print(f"Q1: {q1}")
    print(f"Median: {median}")
    print(f"Q3: {q3}")
    print(f"IQR: {iqr}")
    print(f"Lower limit: {lower_limit}")
    print(f"Upper limit: {upper_limit}")
    print(f"Outliers: {len(outliers)}")
    print(f"Plot saved to: {output_file.resolve()}")

    if show_plot:
        plt.show()
    plt.close(figure)


def main() -> int:
    arguments = parse_arguments()

    try:
        dataframe = read_csv(
            arguments.csv_file,
            arguments.delimiter,
            arguments.decimal,
            arguments.encoding,
        )
        column = find_column(dataframe, arguments.column)
        numeric_values = pd.to_numeric(dataframe[column], errors="coerce")
        invalid_or_null = int(numeric_values.isna().sum())
        numeric_values = numeric_values.dropna()

        if numeric_values.empty:
            raise ValueError(f"Column '{column}' does not contain numeric values.")

        if invalid_or_null:
            print(
                f"Warning: {invalid_or_null} null or non-numeric values were ignored.",
                file=sys.stderr,
            )

        output_file = arguments.output or default_output_path(arguments.csv_file, column)
        create_box_plot(
            numeric_values,
            column,
            arguments.csv_file,
            output_file,
            show_plot=not arguments.no_show,
        )
    except (FileNotFoundError, KeyError, OSError, ValueError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
