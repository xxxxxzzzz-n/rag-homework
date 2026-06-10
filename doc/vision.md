# Vision — техническое видение проекта

> Отправная точка для разработки. Идея продукта: [00_project_idea.md](00_project_idea.md)

**Учебный RAG** на новостях AG News: локально, просто, с ответом и источниками.

---

## 1. Технологии

Минимальный стек — только то, без чего MVP не работает.

| Слой | Выбор | Комментарий |
|------|-------|-------------|
| Язык | **Python 3.10+** | — |
| Окружение | **uv** + `.venv` | менеджер окружения, локально, не коммитим |
| UI | **Streamlit** | один entry point, видны фрагменты, scores и источники |
| Поиск | **TF-IDF + cosine similarity** (`scikit-learn`) | без тяжёлых моделей; ищет по совпадению слов |
| Индекс | **Локальные файлы** (`data/index/`) | `vectorizer.pkl` + `matrix.npz` + `chunks.jsonl` — без векторной БД и сервера |
| LLM | **Только demo-режим** | ответ собирается из найденных чанков; внешний API не используем |
| Данные | **AG News** → `data/raw/datasets.json` | подвыборка новостей; в RAG идёт текст заголовок+описание |
| Тесты | **pytest** | chunking + retrieval |
| Зависимости | **`pyproject.toml`** + uv | `uv sync` |

---

## 2. Как строится индекс (offline)

Отдельный скрипт `scripts/build_index.py` выполняет весь offline-pipeline один раз:
datasets.json → ingest → documents.jsonl → chunk → chunks.jsonl → TF-IDF fit → vectorizer.pkl + matrix.npz

Приложение **не строит индекс** — только загружает готовый.

---

## 3. Как работает поиск (online)

1. Пользователь вводит вопрос в Streamlit.
2. `Retriever` загружает индекс и превращает вопрос в TF-IDF-вектор.
3. Считает cosine similarity вопроса со всеми чанками.
4. Возвращает top-k фрагментов с doc_id и score.
5. `generator` собирает ответ из фрагментов выше порога score; иначе — отказ.

---

## 4. Ограничение TF-IDF (осознанно)

Поиск по ключевым словам: синонимы и перефразировки могут не находиться. Для учебного MVP это приемлемо — pipeline точно такой же, как с embeddings, и его легко заменить (см. IMPROVEMENTS.md).

---

## 5. Что НЕ используем в MVP

Векторные БД (ChromaDB, Qdrant, FAISS), sentence-transformers, torch, LangChain / LlamaIndex, внешние LLM (OpenAI и т.п.), reranking, hybrid search, Docker. Намеренно держим стек минимальным.

---

## 6. Как запускать

```bash
uv sync                                      # зависимости
uv run python scripts/prepare_datasets.py    # данные
uv run python scripts/build_index.py         # индекс
uv run streamlit run main.py                 # приложение
```

---

## 7. Границы MVP

- 1000+ записей в `datasets.json` (у нас 1200), 1226 чанков после нарезки.
- 3 demo-вопроса с ответом + 1 negative с отказом.
- 11 тестов (chunking + retrieval).
- Ответ всегда содержит источники (doc_id, score, текст).