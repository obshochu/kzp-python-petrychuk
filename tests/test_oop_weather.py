"""Тести об'єктної моделі, протоколу, CLI та сумісності для ЛР № 7 (Варіант 18)."""

import dataclasses
from pathlib import Path

import pytest

from kzp_lab06.analysis import make_summary as legacy_make_summary
from kzp_lab06.loader import load_records as legacy_load_records
from kzp_lab06.reporting import format_report as legacy_format_report
from kzp_lab07.analysis import analyze_readings, filter_dangerous_days, most_dangerous_reading
from kzp_lab07.cli import main
from kzp_lab07.errors import DataError
from kzp_lab07.loader import load_readings
from kzp_lab07.models import (
    DailyReading,
    StormReading,
    WeatherReading,
    WeatherSummary,
)
from kzp_lab07.reporting import ReportWriter, format_report


def test_property_validation_and_boundaries() -> None:
    reading = DailyReading("2026-09-01", 0.0, 0.0, 1013.0, 0.0)
    assert reading.temperature == 0.0
    assert reading.humidity == 0.0
    assert reading.wind == 0.0

    reading.temperature = -100.0
    reading.humidity = 100.0
    reading.pressure = 0.1
    reading.wind = 10.0
    assert reading.temperature == -100.0
    assert reading.humidity == 100.0

    with pytest.raises(ValueError, match="temperature"):
        reading.temperature = 70.1
    with pytest.raises(ValueError, match="humidity"):
        reading.humidity = -0.1
    with pytest.raises(ValueError, match="pressure"):
        reading.pressure = 0.0
    with pytest.raises(ValueError, match="wind"):
        reading.wind = -1.0


def test_special_methods_equality_and_sorting() -> None:
    d1 = DailyReading("2026-09-01", 18.5, 64.0, 1015.2, 4.2)
    d2 = DailyReading("2026-09-01", 18.5, 64.0, 1015.2, 4.2)
    s1 = StormReading("2026-09-01", 18.5, 64.0, 1015.2, 4.2)

    assert d1 == d2
    assert d1 != s1
    assert (d1 == "2026-09-01") is False
    assert "2026-09-01" in str(d1)
    assert "DailyReading(" in repr(d1)

    later = DailyReading("2026-10-01", 10.0, 70.0, 1010.0, 3.0)
    assert sorted([later, d1]) == [d1, later]


def test_subtypes_and_duck_typed_protocol() -> None:
    daily = DailyReading("2026-09-01", 18.0, 60.0, 1008.0, 8.0)
    storm = StormReading("2026-09-02", 18.0, 60.0, 1008.0, 14.0)

    assert isinstance(daily, WeatherReading)
    assert isinstance(storm, WeatherReading)
    assert daily.danger_index() != storm.danger_index()

    best = most_dangerous_reading([daily, storm])
    assert best == storm
    assert filter_dangerous_days([daily, storm], wind_threshold=10.0) == [storm]


def test_frozen_summary_dataclass() -> None:
    summary = WeatherSummary(
        total_count=1,
        dangerous_count=0,
        wind_threshold=10.0,
        months=("2026-09",),
        monthly_avg_temperature=(("2026-09", 18.5),),
        min_temperature=18.5,
        max_temperature=18.5,
        max_danger_index=6.3,
    )
    with pytest.raises(dataclasses.FrozenInstanceError):
        summary.total_count = 5  # type: ignore[misc]


def test_report_equivalence_with_lab06(tmp_path: Path) -> None:
    csv_file = tmp_path / "weather.csv"
    csv_file.write_text(
        "date,temperature,humidity,pressure,wind\n"
        "2026-09-01,18.5,64.0,1015.2,4.2\n"
        "2026-09-02,-2.4,81.0,1008.6,11.8\n"
        "2026-09-03,24.0,53.0,1019.0,3.1\n"
        '"2026-09-05, Львів",19.0,100.0,1016.0,14.5\n'
        "2026-10-12,11.2,72.5,1012.4,10.0\n"
        "2026-10-18,6.8,88.0,1005.0,0.0\n"
        "2026-11-04,-5.1,0.0,1021.3,16.2\n",
        encoding="utf-8",
    )

    old_report = legacy_format_report(legacy_make_summary(legacy_load_records(csv_file)))
    readings = load_readings(csv_file)
    new_report = format_report(analyze_readings(readings))

    assert any(isinstance(r, DailyReading) for r in readings)
    assert any(isinstance(r, StormReading) for r in readings)
    assert new_report == old_report


def test_empty_input_and_invalid_csv(tmp_path: Path) -> None:
    empty_csv = tmp_path / "empty.csv"
    empty_csv.write_text("date,temperature,humidity,pressure,wind\n", encoding="utf-8")

    readings = load_readings(empty_csv)
    assert readings == []
    assert most_dangerous_reading(readings) is None
    summary = analyze_readings(readings)
    assert summary.total_count == 0
    assert summary.min_temperature is None

    broken_csv = tmp_path / "broken.csv"
    broken_csv.write_text(
        "date,temperature,humidity,pressure,wind\n2026-09-01,250.0,60.0,1015.0,5.0\n",
        encoding="utf-8",
    )
    with pytest.raises(DataError, match="Рядок 2: temperature"):
        load_readings(broken_csv)


def test_cli_and_context_manager_cleanup(tmp_path: Path) -> None:
    csv_file = tmp_path / "in.csv"
    out_file = tmp_path / "out" / "summary.txt"
    csv_file.write_text(
        "date,temperature,humidity,pressure,wind\n2026-09-01,18.5,64.0,1015.2,12.0\n",
        encoding="utf-8",
    )

    assert main([str(csv_file), str(out_file)]) == 0
    assert "Усього записів: 1" in out_file.read_text(encoding="utf-8")

    bad_file = tmp_path / "bad.csv"
    bad_file.write_text("bad,header\n", encoding="utf-8")
    assert main([str(bad_file), str(out_file)]) == 2

    writer = ReportWriter(tmp_path / "ctx.txt")
    with pytest.raises(RuntimeError), writer as handle:
        handle.write("partial")
        raise RuntimeError("boom")
    assert writer.closed is True
