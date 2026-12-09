# Кросплатформні засоби програмування — Python-блок (Варіант 18: Метеостанція)

Модульний Python-застосунок для завантаження, валідації, аналізу та формування детермінованого текстового звіту метеорологічних спостережень із CSV-файлів у кодуванні `UTF-8`.

## Структура проєкту

- `src/kzp_lab06/errors.py` — власний клас помилок `DataError(ValueError)`.
- `src/kzp_lab06/loader.py` — читання CSV через `csv.DictReader` (`encoding="utf-8"`, `newline=""`), перетворення типів і перевірка обмежень із номером рядка.
- `src/kzp_lab06/analysis.py` — відбір записів за вітром (`filter_strong_wind`), множина унікальних місяців, словник середніх температур (`monthly_avg_temperature`) та підсумок `make_summary` з типовим параметром, `*args` і `**kwargs`.
- `src/kzp_lab06/reporting.py` — детерміноване форматування звіту (`format_report`) та запис у файл через `with` і `Path.open` (`write_report`).
- `src/kzp_lab06/cli.py` — інтерфейс командного рядка (`kzp-lab06`) з кодом завершення `0` при успіху та `2` при помилці даних.
- `tests/test_weather_report.py` — модульні й інтеграційні тести `pytest`.

## Встановлення та запуск

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev]"
.venv\Scripts\python.exe -m pytest
.venv\Scripts\ruff.exe check
.venv\Scripts\ruff.exe format --check
.venv\Scripts\python.exe -m build
.venv\Scripts\python.exe -m kzp_lab06.cli data\weather.csv reports\summary.txt