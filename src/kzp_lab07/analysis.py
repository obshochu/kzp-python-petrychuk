"""Об'єктно-орієнтований аналіз метеоспостережень через спільний протокол."""

from collections.abc import Sequence

from kzp_lab07.models import DangerAssessable, WeatherSummary


def filter_dangerous_days(
    readings: Sequence[DangerAssessable],
    wind_threshold: float = 10.0,
) -> list[DangerAssessable]:
    """Відбирає небезпечні дні за порогом швидкості вітру без перевірки типу класу."""
    return [reading for reading in readings if reading.wind > wind_threshold]


def most_dangerous_reading(
    readings: Sequence[DangerAssessable],
) -> DangerAssessable | None:
    """Повертає спостереження з найбільшим danger_index() через качину типізацію."""
    return max(readings, key=lambda item: item.danger_index(), default=None)


def monthly_avg_temperature(readings: Sequence[DangerAssessable]) -> dict[str, float]:
    """Обчислює середню температуру за кожним місяцем у детермінованому порядку."""
    months = {reading.month for reading in readings}
    averages: dict[str, float] = {}
    for month in sorted(months):
        temps = [reading.temperature for reading in readings if reading.month == month]
        averages[month] = round(sum(temps) / len(temps), 2)
    return averages


def analyze_readings(
    readings: Sequence[DangerAssessable],
    wind_threshold: float = 10.0,
) -> WeatherSummary:
    """Формує незмінний підсумок WeatherSummary за списком метеоспостережень."""
    dangerous = filter_dangerous_days(readings, wind_threshold=wind_threshold)
    months = tuple(sorted({reading.month for reading in readings}))
    avg_by_month = tuple(monthly_avg_temperature(readings).items())

    if readings:
        all_temps = [reading.temperature for reading in readings]
        min_temp: float | None = min(all_temps)
        max_temp: float | None = max(all_temps)
        max_danger: float | None = max(item.danger_index() for item in readings)
    else:
        min_temp = None
        max_temp = None
        max_danger = None

    return WeatherSummary(
        total_count=len(readings),
        dangerous_count=len(dangerous),
        wind_threshold=wind_threshold,
        months=months,
        monthly_avg_temperature=avg_by_month,
        min_temperature=min_temp,
        max_temperature=max_temp,
        max_danger_index=max_danger,
    )
