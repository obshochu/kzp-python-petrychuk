"""Модульні та інтеграційні тести для ЛР № 6 (Варіант 18)."""

from pathlib import Path

import pytest

from kzp_lab06.analysis import filter_strong_wind, make_summary, monthly_avg_temperature
from kzp_lab06.cli import main
from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_records
from kzp_lab06.reporting import format_report, write_report


def test_load_and_analyze_valid_csv_with_duplicates_and_comma(tmp_path: Path) -> None:
    csv_file = tmp_path / "weather.csv"
    csv_file.write_text(
        "date,temperature,humidity,pressure,wind\n"
        "2026-09-01,18.0,64.0,1015.0,4.0\n"
        '"2026-09-05, Львів",20.0,100.0,1016.0,14.5\n'
        "2026-10-18,6.0,0.0,1005.0,0.0\n",
        encoding="utf-8",
    )

    records = load_records(csv_file)
    assert len(records) == 3
    assert records[1]["date"] == "2026-09-05, Львів"

    summary = make_summary(records, "wind", wind_threshold=10.0, wind="Сумарний вітер")
    assert summary["total_count"] == 3
    assert summary["selected_count"] == 1
    assert summary["months"] == ["2026-09", "2026-10"]
    assert summary["monthly_avg_temperature"] == {"2026-09": 19.0, "2026-10": 6.0}
    assert summary["min_temperature"] == 6.0
    assert summary["max_temperature"] == 20.0
    assert summary["Сумарний вітер"] == 14.5


def test_empty_csv_returns_empty_summary(tmp_path: Path) -> None:
    csv_file = tmp_path / "empty.csv"
    csv_file.write_text("date,temperature,humidity,pressure,wind\n", encoding="utf-8")

    records = load_records(csv_file)
    assert records == []
    assert monthly_avg_temperature(records) == {}

    summary = make_summary(records)
    assert summary["total_count"] == 0
    assert summary["selected_count"] == 0
    assert summary["months"] == []
    assert summary["min_temperature"] is None
    assert summary["max_temperature"] is None


def test_filter_empty_selection_when_threshold_high() -> None:
    records = [
        {"date": "2026-09-01", "month": "2026-09", "temperature": 18.5, "wind": 4.2},
    ]
    assert filter_strong_wind(records, threshold=25.0) == []


def test_unknown_metric_raises_value_error() -> None:
    records = [
        {"date": "2026-09-01", "month": "2026-09", "temperature": 18.5, "wind": 12.0},
    ]
    with pytest.raises(ValueError, match="Невідома метрика"):
        make_summary(records, "unknown_field")


@pytest.mark.parametrize(
    ("csv_body", "expected_msg"),
    [
        (
            "date,temperature,humidity,pressure\n2026-09-01,18.0,60.0,1015.0\n",
            "Некоректний заголовок",
        ),
        (
            "date,temperature,humidity,pressure,wind\n2026-09-01,abc,60.0,1015.0,5.0\n",
            "Рядок 2: поле temperature",
        ),
        (
            "date,temperature,humidity,pressure,wind\n2026-09-01,18.0,,1015.0,5.0\n",
            "Рядок 2: відсутнє значення",
        ),
        (
            "date,temperature,humidity,pressure,wind\n2026-09-01,18.0,120.0,1015.0,5.0\n",
            "Рядок 2: humidity",
        ),
        (
            "date,temperature,humidity,pressure,wind\n2026-09-01,18.0,60.0,1015.0,-1.0\n",
            "Рядок 2: wind",
        ),
    ],
)
def test_invalid_csv_raises_data_error(tmp_path: Path, csv_body: str, expected_msg: str) -> None:
    csv_file = tmp_path / "broken.csv"
    csv_file.write_text(csv_body, encoding="utf-8")

    with pytest.raises(DataError, match=expected_msg):
        load_records(csv_file)


def test_write_report_and_cli(tmp_path: Path) -> None:
    csv_file = tmp_path / "input.csv"
    report_file = tmp_path / "out" / "summary.txt"
    csv_file.write_text(
        "date,temperature,humidity,pressure,wind\n2026-09-01,18.5,64.0,1015.2,12.0\n",
        encoding="utf-8",
    )

    exit_code = main([str(csv_file), str(report_file)])
    assert exit_code == 0
    content = report_file.read_text(encoding="utf-8")
    assert "Усього записів: 1" in content
    assert "2026-09: 18.50 °C" in content

    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text("bad,header\n1,2\n", encoding="utf-8")
    assert main([str(bad_csv), str(report_file)]) == 2

    direct_out = tmp_path / "direct.txt"
    write_report(direct_out, format_report(make_summary([])))
    assert "Усього записів: 0" in direct_out.read_text(encoding="utf-8")
