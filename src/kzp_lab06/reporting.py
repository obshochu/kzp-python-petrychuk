"""Deterministic UTF-8 report formatter and writer."""

from pathlib import Path


def format_report(summary: dict[str, object]) -> str:
    """Formats analysis summary into deterministic Ukrainian text report."""
    min_temp = summary["min_temperature"]
    max_temp = summary["max_temperature"]
    no_data = "немає даних"
    deg_c = "°C"
    min_str = f"{min_temp:.2f} {deg_c}" if isinstance(min_temp, float) else no_data
    max_str = f"{max_temp:.2f} {deg_c}" if isinstance(max_temp, float) else no_data

    months = list(summary["months"])
    months_str = ", ".join(months) if months else "немає"

    lines = [
        f"Усього записів: {summary['total_count']}",
        f"Записів із вітром > {summary['wind_threshold']:.1f} м/с: {summary['selected_count']}",
        f"Унікальні місяці: {months_str}",
        f"Мінімальна температура: {min_str}",
        f"Максимальна температура: {max_str}",
        "Середня температура за місяцями:",
    ]

    monthly: dict[str, float] = dict(summary["monthly_avg_temperature"])
    if monthly:
        for month, avg_temp in sorted(monthly.items()):
            lines.append(f"  {month}: {avg_temp:.2f} {deg_c}")
    else:
        lines.append(f"  {no_data}")

    return "\n".join(lines) + "\n"


def write_report(path: Path, text: str) -> None:
    """Creates parent directories and writes UTF-8 report file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as target:
        target.write(text)
