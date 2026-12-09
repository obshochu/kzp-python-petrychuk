"""Аналіз метеорологічних спостережень (Варіант 18)."""

from collections.abc import Iterable


def filter_strong_wind(
    records: Iterable[dict[str, object]],
    threshold: float = 10.0,
) -> list[dict[str, object]]:
    """Відбирає записи, у яких швидкість вітру перевищує заданий поріг."""
    return [record for record in records if float(record["wind"]) > threshold]


def monthly_avg_temperature(records: list[dict[str, object]]) -> dict[str, float]:
    """Обчислює середню температуру за кожним місяцем у стабільному порядку."""
    months = {str(record["month"]) for record in records}
    averages: dict[str, float] = {}
    for month in sorted(months):
        temps = [
            float(record["temperature"]) for record in records if str(record["month"]) == month
        ]
        averages[month] = round(sum(temps) / len(temps), 2)
    return averages


def make_summary(
    records: list[dict[str, object]],
    *metrics: str,
    wind_threshold: float = 10.0,
    **labels: str,
) -> dict[str, object]:
    """Формує підсумок метеостанції з відбором за вітром і довільними метриками."""
    selected = filter_strong_wind(records, threshold=wind_threshold)
    months = sorted({str(record["month"]) for record in records})
    avg_by_month = monthly_avg_temperature(records)

    if records:
        all_temps = [float(record["temperature"]) for record in records]
        min_temp: float | None = min(all_temps)
        max_temp: float | None = max(all_temps)
    else:
        min_temp = None
        max_temp = None

    result: dict[str, object] = {
        "total_count": len(records),
        "selected_count": len(selected),
        "wind_threshold": wind_threshold,
        "months": months,
        "monthly_avg_temperature": avg_by_month,
        "min_temperature": min_temp,
        "max_temperature": max_temp,
    }

    for metric in metrics:
        if records and any(metric not in record for record in records):
            raise ValueError(f"Невідома метрика: {metric}")
        label = labels.get(metric, metric)
        result[label] = round(sum(float(record[metric]) for record in selected), 2)

    return result
