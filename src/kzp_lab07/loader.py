"""Завантаження CSV-даних метеостанції та перетворення рядків на об'єкти."""

import csv
import math
from pathlib import Path

from kzp_lab07.errors import DataError
from kzp_lab07.models import DailyReading, StormReading, WeatherReading

REQUIRED_FIELDS = {"date", "temperature", "humidity", "pressure", "wind"}
STORM_WIND_THRESHOLD = 10.0


def _parse_float(raw: str | None, field: str, row_number: int) -> float:
    if raw is None or not raw.strip():
        raise DataError(f"Рядок {row_number}: відсутнє значення поля {field}")
    try:
        value = float(raw.strip())
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле {field} має бути числом") from error
    if not math.isfinite(value):
        raise DataError(f"Рядок {row_number}: поле {field} має бути скінченним числом")
    return value


def build_reading(row: dict[str, str | None], row_number: int) -> WeatherReading:
    """Фабрична функція створення DailyReading або StormReading із CSV-рядка."""
    if None in row:
        raise DataError(f"Рядок {row_number}: зайві значення у рядку CSV")

    raw_date = row.get("date")
    if raw_date is None or not raw_date.strip():
        raise DataError(f"Рядок {row_number}: поле date не може бути порожнім")
    date_value = raw_date.strip()
    if len(date_value) < 7 or date_value[4] != "-":
        raise DataError(f"Рядок {row_number}: поле date має починатися з YYYY-MM")

    temperature = _parse_float(row.get("temperature"), "temperature", row_number)
    humidity = _parse_float(row.get("humidity"), "humidity", row_number)
    pressure = _parse_float(row.get("pressure"), "pressure", row_number)
    wind = _parse_float(row.get("wind"), "wind", row_number)

    try:
        if wind > STORM_WIND_THRESHOLD:
            return StormReading(
                date=date_value,
                temperature=temperature,
                humidity=humidity,
                pressure=pressure,
                wind=wind,
            )
        return DailyReading(
            date=date_value,
            temperature=temperature,
            humidity=humidity,
            pressure=pressure,
            wind=wind,
        )
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: {error}") from error


def load_readings(path: Path) -> list[WeatherReading]:
    """Читає CSV-файл метеостанції та повертає список об'єктів WeatherReading."""
    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            if reader.fieldnames is None or set(reader.fieldnames) != REQUIRED_FIELDS:
                raise DataError("Некоректний заголовок CSV")

            return [
                build_reading(row, row_number) for row_number, row in enumerate(reader, start=2)
            ]
    except OSError as error:
        raise DataError(f"Не вдалося прочитати файл: {path}") from error
