"""Завантаження та валідація метеоспостережень із CSV."""

import csv
import math
from pathlib import Path

from kzp_lab06.errors import DataError

REQUIRED_FIELDS = {"date", "temperature", "humidity", "pressure", "wind"}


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


def load_records(path: Path) -> list[dict[str, object]]:
    """Читає CSV-файл метеостанції, перетворює поля та перевіряє обмеження."""
    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            if reader.fieldnames is None or set(reader.fieldnames) != REQUIRED_FIELDS:
                raise DataError("Некоректний заголовок CSV")

            records: list[dict[str, object]] = []
            for row_number, row in enumerate(reader, start=2):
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

                if not (-100.0 <= temperature <= 70.0):
                    raise DataError(f"Рядок {row_number}: temperature має бути в межах [-100; 70]")
                if not (0.0 <= humidity <= 100.0):
                    raise DataError(f"Рядок {row_number}: humidity має бути в межах [0; 100]")
                if pressure <= 0.0:
                    raise DataError(f"Рядок {row_number}: pressure має бути додатним")
                if wind < 0.0:
                    raise DataError(f"Рядок {row_number}: wind не може бути від'ємним")

                records.append(
                    {
                        "date": date_value,
                        "month": date_value[:7],
                        "temperature": temperature,
                        "humidity": humidity,
                        "pressure": pressure,
                        "wind": wind,
                    }
                )
            return records
    except OSError as error:
        raise DataError(f"Не вдалося прочитати файл: {path}") from error
