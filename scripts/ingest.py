"""Ingestion: data/raw/datasets.json -> data/processed/documents.jsonl.

Очищаем текст и добавляем метаданные (doc_id, name, source_file).
Каждый документ — отдельная строка JSON (формат jsonl).
"""

import json
import re
from pathlib import Path

# Пути относительно корня проекта
ROOT = Path(__file__).resolve().parent.parent
RAW_DATASETS = ROOT / "data" / "raw" / "datasets.json"
DOCUMENTS_JSONL = ROOT / "data" / "processed" / "documents.jsonl"


def clean_text(text: str) -> str:
    """Нормализация пробелов и переносов строк."""
    # Приводим все переносы строк к одному виду
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # Убираем лишние пробелы/табы внутри каждой строки
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    text = "\n".join(lines)
    # Схлопываем 3+ переносов подряд в двойной перенос (граница абзаца)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def load_datasets(path: Path) -> list[dict]:
    """Прочитать сырой datasets.json и вернуть список записей."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["datasets"]


def ingest_item(item: dict, source_file: str) -> dict:
    """Одна сырая запись -> чистый документ с метаданными."""
    return {
        "doc_id": str(item["id"]),
        "name": item["name"].strip(),
        "text": clean_text(item["text"]),
        "source_file": source_file,
    }


def write_documents(documents: list[dict], path: Path) -> None:
    """Записать документы в jsonl (по одному JSON на строку)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for doc in documents:
            f.write(json.dumps(doc, ensure_ascii=False) + "\n")


def run(input_path: Path = RAW_DATASETS, output_path: Path = DOCUMENTS_JSONL) -> int:
    if not input_path.exists():
        raise FileNotFoundError(f"Не найден файл: {input_path}")

    source_file = str(input_path.relative_to(ROOT))
    datasets = load_datasets(input_path)
    documents = [ingest_item(item, source_file) for item in datasets]
    write_documents(documents, output_path)
    return len(documents)


def main() -> None:
    count = run()
    print(f"Записано {count} документов -> {DOCUMENTS_JSONL}")


if __name__ == "__main__":
    main()