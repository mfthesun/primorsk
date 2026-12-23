# Участие в проекте

Работаем на русском языке. Изменения вносятся через отдельную ветку и Pull Request.

## Настройка и проверки

```bash
bash scripts/setup.sh
uv pip install --python .venv/bin/python -r requirements-dev.txt
.venv/bin/python -m pytest -q tests
.venv/bin/python scripts/process.py
.venv/bin/python scripts/validate.py
```

Полный набор тестов использует локальные файлы модели CatBoost, которые не входят в Git. Пути к ним задаются через `PRIMORSK_LAND_MODEL` и `PRIMORSK_LAND_TRAIN`. Без этих файлов базовые проверки запускаются так:

```bash
.venv/bin/python -m pytest -q \
  tests/test_analytical_exports.py tests/test_metrics_land.py \
  tests/test_master_plan_metrics.py tests/test_scenario_tep.py tests/test_visualization_data.py
```

CI выполняет эти базовые тесты и `validate.py`. Полный локальный набор перед защитой запускается в `.venv-land`.

## Данные и отчеты

- `data/raw/` не редактируется. Преобразования выполняются через `scripts/process.py`.
- Новые источники регистрируются в `docs/data-sources.md`.
- После изменения данных обновляются зависимые результаты в `reports/` и `data/processed/`.
- Пространственные данные хранятся в EPSG:4326, метрические расчеты выполняются в EPSG:32635.
- Числа в документах и презентациях сверяются с `reports/metrics_scenarios.md`.
- Не добавлять модели, кэши, секреты и файлы крупнее 10 МБ без отдельного согласования.

Подробные правила и состав окружений находятся в `AGENTS.md` и `README.md`.
