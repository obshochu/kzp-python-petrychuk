"""Форматування та безпечний запис текстового звіту метеостанції."""

from pathlib import Path
from types import TracebackType
from typing import TextIO

from kzp_lab07.models import WeatherSummary


class ReportWriter:
    """Контекстний менеджер для безпечного запису звіту у файл UTF-8."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self._file: TextIO | None = None
        self.closed = False

    def __enter__(self) -> TextIO:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._file = self.path.open("w", encoding="utf-8", newline="\n")
        self.closed = False
        return self._file

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if self._file is not None:
            self._file.close()
            self.closed = True


def format_report(summary: WeatherSummary) -> str:
    """Формує детермінований текстовий звіт, сумісний із ЛР № 6."""
    no_data = "немає даних"
    deg_c = "°C"
    min_str = (
        f"{summary.min_temperature:.2f} {deg_c}" if summary.min_temperature is not None else no_data
    )
    max_str = (
        f"{summary.max_temperature:.2f} {deg_c}" if summary.max_temperature is not None else no_data
    )

    months_str = ", ".join(summary.months) if summary.months else "немає"

    lines = [
        f"Усього записів: {summary.total_count}",
        f"Записів із вітром > {summary.wind_threshold:.1f} м/с: {summary.dangerous_count}",
        f"Унікальні місяці: {months_str}",
        f"Мінімальна температура: {min_str}",
        f"Максимальна температура: {max_str}",
        "Середня температура за місяцями:",
    ]

    if summary.monthly_avg_temperature:
        for month, avg_temp in summary.monthly_avg_temperature:
            lines.append(f"  {month}: {avg_temp:.2f} {deg_c}")
    else:
        lines.append(f"  {no_data}")

    return "\n".join(lines) + "\n"


def write_report(path: Path, text: str) -> None:
    """Записує текст звіту у файл через власний контекстний менеджер ReportWriter."""
    with ReportWriter(path) as target:
        target.write(text)
