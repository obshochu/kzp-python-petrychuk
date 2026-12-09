"""Інтерфейс командного рядка (CLI) для формування звіту метеостанції."""

import argparse
import sys
from pathlib import Path

from kzp_lab06.analysis import make_summary
from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_records
from kzp_lab06.reporting import format_report, write_report


def _print_data_error(error: DataError) -> None:
    try:
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    print(f"Помилка даних: {error}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    """Обробляє аргументи CLI, читає CSV, аналізує та записує звіт."""
    parser = argparse.ArgumentParser(description="Звіт метеостанції за CSV-файлом")
    parser.add_argument("input_csv", type=Path, help="Шлях до вхідного CSV")
    parser.add_argument("output_report", type=Path, help="Шлях до вихідного звіту")
    parser.add_argument(
        "--threshold",
        type=float,
        default=10.0,
        help="Поріг швидкості вітру в м/с (типово 10.0)",
    )
    args = parser.parse_args(argv)

    try:
        records = load_records(args.input_csv)
        summary = make_summary(records, wind_threshold=args.threshold)
        write_report(args.output_report, format_report(summary))
    except DataError as error:
        _print_data_error(error)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
