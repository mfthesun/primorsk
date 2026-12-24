# Приморск — сценарий комплексного развития и цифровая модель городской среды

Командный проект ИДУ ИТМО (программа «Цифровая урбанистика») по **Приморскому городскому поселению**
Выборгского района Ленинградской области.

Команда: Яковлев Денис, Ренгач Владислав, Комарова Арина, Непомнящая Мария, Яцуба Александра,
Саркисова Наталия, Цыганов Виктор.

**[Открыть цифровой мастер-план](https://mfthesun.github.io/primorsk/)** · [описание, показатели и выводы](docs/digital-master-plan.md) · [итоговая презентация](presentations/2026-12-24_final_defense.pdf) · [текст защиты](presentations/2026-12-24_defense_script.docx) · [пояснения к числам](presentations/2026-12-24_numbers_guide.docx)

**Презентация «Цифровой мастер-план» (защита 24.12.2026), Figma Slides:**
https://www.figma.com/slides/3XmKtFCc8CGiZZPxGQPks2 — 39 слайдов, включая команду и зоны ответственности. Краткий маршрут выступления на 7 минут — в заметках к первому слайду.

## Этапы

| Этап | Что | Статус | Документы |
|---|---|---|---|
| 1. Концепция (1-й семестр) | Комплексные исследования, SWOT, 3 сценария: реновация пешеходно-транспортной сети, кампус ИНТЦ «Приморская долина», марина и парусная школа | защищено | `docs/concept.md`, `presentations/2025_concept_primorsk.pdf` |
| 2. Цифровая модель (2-й семестр) | Слои территории, сервисы, кварталы, сценарий | защищено 14.05.2026 (85 баллов), замечания исправлены | `docs/digital-model.md`, `docs/review_comments.md`, `presentations/2026-05-14_digital_model_primorsk.pdf` |
| 3. Цифровой мастер-план (осень 2026, дисциплина «Анализ данных и моделирование в урбанистике») | BlocksNet / ObjectNat / Urbanomy: анализ, сценарии, ТЭП и обеспеченность «до / после», очерёдность, риски | материалы итоговой защиты 24.12 готовы | `docs/course-adim.md`, `docs/roadmap.md`, `docs/scenario.md`, [презентация в Figma](https://www.figma.com/slides/3XmKtFCc8CGiZZPxGQPks2) |

## Структура

```
presentations/        защищённые презентации (PDF)
docs/
  concept.md          выжимка концепции с цифрами
  digital-model.md    что было на защите 14.05, карты → слои
  scenario.md         слои сценария ↔ проекты концепции, расхождения
  course-adim.md      требования, KPI и график дисциплины АДиМ, инструменты курса
  roadmap.md          план цифрового мастер-плана
  requirements.md     требования курса к слоям
  review_comments.md  замечания преподавателя и статус
  data-sources.md     источники слоёв
data/
  raw/                слои в сданном виде (не редактировать); сценарные слои — scenario_design/
  processed/          итоговые GeoJSON, EPSG:4326: территория, services/, scenario/
scripts/
  setup.sh            окружения: .venv, .venv-blocksnet и .venv-objectnat (Python 3.12, uv)
  process.py          raw → processed (все исправления)
  validate.py         проверка на соответствие требованиям
  roadgraph.py        дорожный граф по roads.geojson (+ разрывы из OSM), формат BlocksNet/IduEdu
  scenario_design.py  трассировка транспортных слоёв сценария и причалов → data/raw/scenario_design
  scenarios.py        состав сценариев (today / s1 / s2) и очереди объектов
  analysis.py         BlocksNet: кварталы, доступность, обеспеченность, показатели территории по сценариям
  objectnat_analysis.py  ObjectNat: изохроны, обеспеченность по зданиям, шум, видимость
  urbanomy_analysis.py   Urbanomy: инвестиции и социально-экономический эффект
  climate.py          климатические метрики (ERA5): парусный сезон, лёд, ветер
  metrics.py          сводная таблица «сегодня / сценарий 1 / сценарий 2» → reports/metrics_scenarios.md
  maps.py             карты для презентации → reports/maps/
  maps_presentation.py  карты в стиле Figma-презентации (Inter/Dela Gothic One, врезки) → maps/
  webmap.py           интерактивный «Цифровой мастер-план» → reports/master_plan.html
reports/              отчёт валидации и журналы изменений
notebooks/            тетради Jupyter: обеспеченность, эффект шаттла, шум (data/results/)
AGENTS.md             инструкции для Kimi Code
```

## Быстрый старт

```bash
bash scripts/setup.sh                              # окружения .venv и .venv-blocksnet
.venv/bin/python scripts/process.py                # пересобрать data/processed из data/raw
.venv/bin/python scripts/validate.py               # проверить; код выхода 1 при ошибках
.venv-blocksnet/bin/python scripts/analysis.py     # BlocksNet по сценариям
.venv-objectnat/bin/python scripts/objectnat_analysis.py
.venv-urbanomy/bin/python scripts/urbanomy_analysis.py  # текущее локальное окружение Urbanomy
.venv-land/bin/python scripts/land_value.py         # нужен внешний файл модели CatBoost
.venv-objectnat/bin/python scripts/analytical_exports.py
.venv/bin/python scripts/climate.py && .venv/bin/python scripts/metrics.py
.venv/bin/python scripts/maps.py && .venv/bin/python scripts/webmap.py
uv pip install --python .venv/bin/python -r requirements-dev.txt
.venv/bin/python -m pytest -q tests               # локальный полный набор; нужна внешняя CatBoost
```

Базовые тесты без модели CatBoost и правила участия — в [CONTRIBUTING.md](CONTRIBUTING.md). Они также запускаются в GitHub Actions.

## Ключевые цифры

| Показатель | Значение |
|---|---|
| Население города / поселения | 6 271 / 13 593 (Росстат на 01.01.2025, презентации); в слое `boundary` — 13 659 (на 01.01.2024) |
| Здания | 9 156: жилых 2 832, сезонный фонд (дачи) 2 314 ≈ 5 800 чел. летом |
| Кварталы | 526 |
| Сервисы | 45 слоёв |
| Сценарий | 3 проектные территории, 25 зданий (30,4 тыс. м² по этажам), общежитие 75 чел., сервисы + транспортные слои и причалы |
| Обеспеченность «было» | школы 96 % с подвозом (58 % пешком); детсады — 261 место спроса вне 15 минут с подвозом, 470 мест при 681 по нормативу |
| Сценарии | `reports/metrics_scenarios.md` — показатели «сегодня / сценарий 1 / сценарий 2» |

## Данные

Слои основаны на OpenStreetMap (© участники OpenStreetMap, ODbL), материалах генерального плана и СТП
Ленинградской области, Реестре домов и Росстате — см. `docs/data-sources.md`.

## Лицензия

Код и оригинальные материалы проекта распространяются по [MIT](LICENSE). Данные OpenStreetMap используются по ODbL; внешние модели, библиотеки, изображения и иные источники сохраняют собственные лицензии и условия использования.

## Дополнение расчётов 04.11.2026

[Реестр 17 методов](docs/course-tools-audit.md), [паспорт и методика стоимости земли](docs/land-model.md), [журнал реализации](docs/implementation-ledger.md), [мероприятия и риски](docs/events-and-risks.md), [аннотационный отчёт](docs/annotation-report.md), [приёмочные проверки](reports/completion-verification.md).

```bash
bash scripts/setup_land.sh                         # отдельная .venv-land, pinned Urbanomy; прежние окружения сохраняются
.venv-land/bin/python scripts/land_value.py         # внешний CatBoost → стоимость today/s1/s2
.venv-land/bin/python scripts/district_optimization.py  # 4 площадки × 3 seeds × 64 особи × 100 поколений
.venv-objectnat/bin/python scripts/analytical_exports.py # coverage, графы, загрузка и связи
.venv-blocksnet/bin/python scripts/blocks_generation.py  # независимая нарезка, без замены канона
.venv/bin/python scripts/metrics.py
.venv/bin/python scripts/webmap.py                  # MapLibre, 2D/3D, исходный URL карты сохранён
```

Модель и учебный GeoJSON не включены в Git. Пути задаются переменными `PRIMORSK_LAND_MODEL` и `PRIMORSK_LAND_TRAIN` (см. паспорт). В текущем локальном окружении исторический инвестиционный расчёт запускается `.venv-urbanomy/bin/python scripts/urbanomy_analysis.py`; после штатного `setup.sh` он доступен и в `.venv-blocksnet`. Финансовые результаты на демо-бенчмарках не являются инвестиционным обоснованием.

Внешняя модель: `catboost_land_value_no_services.cbm`, `catboost==1.2.10`, SHA-256 `a39448f9521fc533f86594f541962d0780a35439b4bbd5a443f23dbb5ba530b0`. Проверочный GeoJSON: `blocks_agg_with_indicators.geojson`, 351 строка, SHA-256 `6b348106cd5c7d19e0fea09ee25b3a648491e4dcb4946dc0ca6340b774d9d5bb`. Это внешние учебные материалы пользователя, а не скачиваемый публичный ресурс; права на распространение не установлены. [Методика и паспорт модели](docs/land-model.md) содержат порядок запуска, признаки и ограничения.

Оптимизация исследовательская: все согласованные функции, вместимости и постоянные жители сохраняются. Невыполнимость ограничений — допустимый итог, а не повод изменить этажность в источнике. Канонические кварталы526 не заменены независимой нарезкой. GitHub Pages публикуется из `main`; локальные правки появляются на сайте после переноса изменений в эту ветку.
