# RAG Tutorial — учебный RAG на новостях AG News

Учебный Retrieval-Augmented Generation на текстах новостей: TF-IDF + demo-ответ с источниками.
Pipeline: данные → чанки → индекс → поиск → ответ со ссылками на источники.

**Данные:** [AG News](https://huggingface.co/datasets/fancyzhx/ag_news) — новости по 4 категориям (World, Sports, Business, Sci/Tech).

## Требования

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) — менеджер окружения

## Быстрый старт

```bash
# 1. Установить зависимости
uv sync

# 2. Подготовить данные (скачивает AG News -> data/raw/datasets.json)
uv run python scripts/prepare_datasets.py

# 3. Собрать индекс (ingest + chunk + TF-IDF)
uv run python scripts/build_index.py

# 4. Запустить приложение
uv run streamlit run main.py
```

Откройте в браузере: http://localhost:8501

## Demo-вопросы

В боковой панели приложения или в поле ввода:

| Вопрос | Ожидание |
|--------|----------|
| **mortgage rates** | ответ, Business, score > 0.5 |
| **football championship** | ответ, Sports |
| **stock market** | ответ, Business |
| **recipe pancakes kitchen** | отказ (нет таких данных) |

## Проверка из консоли

```bash
# Тесты (11 штук: chunking + retrieval)
uv run pytest tests/ -v
```

## Как это работает

1. **Данные** (`scripts/prepare_datasets.py`) — берём сбалансированную подвыборку 1200 новостей AG News по 4 категориям, сохраняем в `data/raw/datasets.json`.
2. **Ingestion** (`scripts/ingest.py`) — чистим текст, добавляем метаданные → `documents.jsonl`.
3. **Chunking** (`app/chunker.py`) — нарезаем на чанки (max 400 символов, overlap 50) → `chunks.jsonl` (1226 чанков).
4. **Index** (`scripts/build_index.py`) — TF-IDF превращает чанки в векторы → `vectorizer.pkl` + `matrix.npz`.
5. **Retrieval** (`app/retriever.py`) — cosine similarity находит top-k похожих чанков по запросу.
6. **Demo-ответ** (`app/generator.py`) — собирает ответ только из найденных чанков; если score ниже порога — честный отказ.
7. **UI** (`main.py`) — Streamlit: вопрос → фрагменты → ответ → источники.

## Структура проекта
rag-homework/
├── app/
│   ├── config.py       # пути, top_k, размер чанка
│   ├── chunker.py      # нарезка текста
│   ├── retriever.py    # TF-IDF + cosine top-k
│   ├── generator.py    # demo-ответ
│   └── prompts.py      # правила и отказы
├── scripts/
│   ├── prepare_datasets.py
│   ├── ingest.py
│   └── build_index.py
├── data/
│   ├── raw/            # datasets.json
│   ├── processed/      # documents.jsonl, chunks.jsonl (генерируются)
│   └── index/          # vectorizer.pkl, matrix.npz (генерируются)
├── tests/              # test_chunking.py, test_retrieval.py
├── main.py             # Streamlit UI
└── pyproject.toml
## Ограничения MVP

- Поиск по **словам** (TF-IDF), не по смыслу — синонимы и перефразировки могут не находиться.
- Demo-режим: ответ собирается из найденных чанков, без внешней LLM.
- Индексируется только текст новостей.