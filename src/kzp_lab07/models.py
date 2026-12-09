"""Об'єктна модель метеоспостережень (Варіант 18)."""

from dataclasses import dataclass
from typing import Protocol


class DangerAssessable(Protocol):
    """Протокол об'єктів метеоспостережень, що мають індекс небезпеки."""

    @property
    def date(self) -> str:
        """Повертає дату спостереження."""

    @property
    def month(self) -> str:
        """Повертає місяць спостереження у форматі YYYY-MM."""

    @property
    def temperature(self) -> float:
        """Повертає температуру повітря."""

    @property
    def wind(self) -> float:
        """Повертає швидкість вітру."""

    def danger_index(self) -> float:
        """Обчислює числовий індекс небезпеки погодних умов."""


class WeatherReading:
    """Базове метеоспостереження з інкапсульованим станом та валідацією."""

    def __init__(
        self,
        date: str,
        temperature: float,
        humidity: float,
        pressure: float,
        wind: float,
    ) -> None:
        """Ініціалізує запис метеостанції та перевіряє інваріанти полів."""
        cleaned_date = date.strip()
        if len(cleaned_date) < 7 or cleaned_date[4] != "-":
            raise ValueError("Дата має починатися з формату YYYY-MM")
        self._date = cleaned_date
        self.temperature = temperature
        self.humidity = humidity
        self.pressure = pressure
        self.wind = wind

    @property
    def date(self) -> str:
        """Повертає рядок дати спостереження."""
        return self._date

    @property
    def month(self) -> str:
        """Повертає місяць у форматі YYYY-MM."""
        return self._date[:7]

    @property
    def temperature(self) -> float:
        """Повертає температуру повітря у °C."""
        return self._temperature

    @temperature.setter
    def temperature(self, value: float) -> None:
        """Встановлює температуру в межах [-100.0; 70.0] °C."""
        if not (-100.0 <= value <= 70.0):
            raise ValueError("temperature має бути в межах [-100; 70]")
        self._temperature = float(value)

    @property
    def humidity(self) -> float:
        """Повертає відносну вологість у %."""
        return self._humidity

    @humidity.setter
    def humidity(self, value: float) -> None:
        """Встановлює вологість у межах [0.0; 100.0] %."""
        if not (0.0 <= value <= 100.0):
            raise ValueError("humidity має бути в межах [0; 100]")
        self._humidity = float(value)

    @property
    def pressure(self) -> float:
        """Повертає атмосферний тиск у гПа."""
        return self._pressure

    @pressure.setter
    def pressure(self, value: float) -> None:
        """Встановлює додатний атмосферний тиск."""
        if value <= 0.0:
            raise ValueError("pressure має бути додатним")
        self._pressure = float(value)

    @property
    def wind(self) -> float:
        """Повертає швидкість вітру в м/с."""
        return self._wind

    @wind.setter
    def wind(self, value: float) -> None:
        """Встановлює невід'ємну швидкість вітру."""
        if value < 0.0:
            raise ValueError("wind не може бути від'ємним")
        self._wind = float(value)

    def danger_index(self) -> float:
        """Оголошує поліморфний розрахунок індексу небезпеки для підтипів."""
        raise NotImplementedError

    def __str__(self) -> str:
        """Повертає стисле людиночитане подання спостереження."""
        return (
            f"{self.date}: {self.temperature:.1f} °C, "
            f"вітер {self.wind:.1f} м/с, тиск {self.pressure:.1f} гПа"
        )

    def __repr__(self) -> str:
        """Повертає діагностичне подання екземпляра."""
        return (
            f"{type(self).__name__}(date={self.date!r}, temperature={self.temperature!r}, "
            f"humidity={self.humidity!r}, pressure={self.pressure!r}, wind={self.wind!r})"
        )

    def __eq__(self, other: object) -> bool:
        """Порівнює спостереження одного конкретного підтипу за повним станом."""
        if not isinstance(other, WeatherReading):
            return NotImplemented
        return type(self) is type(other) and (
            self.date,
            self.temperature,
            self.humidity,
            self.pressure,
            self.wind,
        ) == (
            other.date,
            other.temperature,
            other.humidity,
            other.pressure,
            other.wind,
        )

    def __lt__(self, other: object) -> bool:
        """Впорядковує спостереження за датою та швидкістю вітру."""
        if not isinstance(other, WeatherReading):
            return NotImplemented
        return (self.date, self.wind) < (other.date, other.wind)


class DailyReading(WeatherReading):
    """Звичайне денне метеоспостереження (помірний вітер)."""

    def danger_index(self) -> float:
        """Обчислює базовий індекс небезпеки за вітром і відхиленням тиску від 1013 гПа."""
        pressure_delta = max(0.0, 1013.0 - self.pressure)
        return round(self.wind * 1.5 + pressure_delta * 0.2, 2)


class StormReading(WeatherReading):
    """Штормове метеоспостереження з посиленим коефіцієнтом вітру та тиску."""

    def __init__(
        self,
        date: str,
        temperature: float,
        humidity: float,
        pressure: float,
        wind: float,
        gust_factor: float = 1.35,
    ) -> None:
        """Створює штормовий запис із коефіцієнтом поривів вітру."""
        super().__init__(date, temperature, humidity, pressure, wind)
        if gust_factor < 1.0:
            raise ValueError("gust_factor має бути не меншим за 1.0")
        self._gust_factor = float(gust_factor)

    @property
    def gust_factor(self) -> float:
        """Повертає коефіцієнт поривів штормового вітру."""
        return self._gust_factor

    def danger_index(self) -> float:
        """Обчислює підвищений індекс штормової небезпеки."""
        pressure_drop = max(0.0, 1015.0 - self.pressure)
        return round(self.wind * 2.5 * self.gust_factor + pressure_drop * 0.5, 2)


@dataclass(frozen=True)
class WeatherSummary:
    """Незмінний підсумок аналізу метеорологічних спостережень."""

    total_count: int
    dangerous_count: int
    wind_threshold: float
    months: tuple[str, ...]
    monthly_avg_temperature: tuple[tuple[str, float], ...]
    min_temperature: float | None
    max_temperature: float | None
    max_danger_index: float | None
