# Tasklist — итерационный план разработки

Опирается на: [vision.md](vision.md) · [conventions.md](conventions.md) · [00_project_idea.md](00_project_idea.md)

**Правило:** одна итерация = один проверяемый результат. Не переходить дальше, пока шаг не протестирован.

---

## Отчёт по прогрессу

| Итерация | Название | Статус | Проверка |
|:--------:|----------|:------:|----------|
| 0 | Каркас проекта | ✅ | `uv sync` без ошибок |
| 1 | Демо-данные (AG News) | ✅ | JSON читается, 1200 записей |
| 2 | Ingestion | ✅ | `documents.jsonl` создан |
| 3 | Chunking | ✅ | `chunks.jsonl`, тесты chunking |
| 4 | Индекс TF-IDF | ✅ | три файла в `data/index/` |
| 5 | Retrieval | ✅ | top-k + score |
| 6 | Demo-ответ | ✅ | ответ + источники, отказ без контекста |
| 7 | Streamlit UI | ✅ | вопрос → фрагменты → ответ в браузере |
| 8 | Тесты и README | ✅ | 11 тестов green, README воспроизводим |

**Готовность MVP:** 9 / 9

---

## Итерация 0 — Каркас проекта

- [x] `pyproject.toml` — зависимости: streamlit, scikit-learn, scipy, datasets, pytest
- [x] Папки: `app/`, `scripts/`, `data/raw/`, `data/processed/`, `data/index/`, `tests/`
- [x] `app/config.py` — пути, `top_k`, размер чанка

**Проверка:** `uv sync` && `uv run python -c "import sklearn, streamlit, scipy"`

---

## Итерация 1 — Демо-данные

- [x] `scripts/prepare_datasets.py` — подвыборка AG News по 4 категориям
- [x] `data/raw/datasets.json` — 1200 записей (`id`, `name`, `text`)

**Проверка:** JSON читается, 1200 записей.

---

## Итерация 2 — Ingestion

- [x] `scripts/ingest.py` — JSON → `documents.jsonl`, очистка + метаданные

**Проверка:** `uv run python scripts/ingest.py` → 1200 строк.

---

## Итерация 3 — Chunking

- [x] `app/chunker.py` — нарезка по абзацам, max 400, overlap 50
- [x] `tests/test_chunking.py` — 5 тестов

**Проверка:** `uv run pytest tests/test_chunking.py -v` → 5 passed. Чанков: 1226.

---

## Итерация 4 — Индекс TF-IDF

- [x] `scripts/build_index.py` — ingest + chunk + TF-IDF fit
- [x] Сохранение: `vectorizer.pkl`, `matrix.npz`, `chunks.jsonl`

**Проверка:** `uv run python scripts/build_index.py` → три файла в `data/index/`.

---

## Итерация 5 — Retrieval

- [x] `app/retriever.py` — загрузка индекса, cosine top-k
- [x] Возврат: `text`, `doc_id`, `name`, `score`

**Проверка:** запрос `mortgage rates` → score > 0.5, релевантный чанк.

---

## Итерация 6 — Demo-ответ

- [x] `app/prompts.py` — правила + отказы, порог `MIN_SCORE`
- [x] `app/generator.py` — ответ из top-k + источники

**Проверка:** релевантный вопрос → ответ; `recipe pancakes kitchen` → отказ.

---

## Итерация 7 — Streamlit UI

- [x] `main.py` — поле вопроса, top-k фрагменты, ответ, источники
- [x] Сообщение, если индекс не собран
- [x] 4 demo-вопроса в боковой панели (3 ответа + 1 отказ)

**Проверка:** `uv run streamlit run main.py`.

---

## Итерация 8 — Тесты и README

- [x] `tests/test_chunking.py` (5) + `tests/test_retrieval.py` (6) = 11 тестов
- [x] `README.md` — uv, prepare, build_index, streamlit, demo-вопросы

**Проверка:** `uv run pytest tests/ -v` → 11 passed.

---

## Критерий «MVP готов»

- [x] Все итерации ✅
- [x] 3 demo-вопроса с ответом + 1 negative с отказом
- [x] Путь `data/raw/` → index → Streamlit работает
- [x] 1200 записей / 1226 чанков (планка «отлично»)
- [x] 11 тестов green