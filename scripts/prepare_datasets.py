"""Подготовка данных: AG News -> data/raw/datasets.json.

Берём сбалансированную подвыборку новостей по 4 категориям,
склеиваем заголовок и описание в текст, сохраняем в JSON
в формате, совместимом с pipeline (id, name, text).
"""

import json
from pathlib import Path

from datasets import load_dataset

# Пути относительно корня проекта (scripts/ -> на уровень выше)
ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = ROOT / "data" / "raw" / "datasets.json"

# AG News: метки 0..3 -> человекочитаемые названия категорий
LABEL_NAMES = {
    0: "World",
    1: "Sports",
    2: "Business",
    3: "Sci/Tech",
}

PER_CLASS = 300   # сколько новостей берём из каждой категории
SEED = 42         # фиксируем для воспроизводимости выборки


def build_datasets() -> list[dict]:
    """Скачать AG News и собрать сбалансированную подвыборку."""
    # Скачиваем обучающую часть (120k новостей)
    ds = load_dataset("fancyzhx/ag_news", split="train")

    # Перемешиваем, чтобы не брать всегда одни и те же первые строки
    ds = ds.shuffle(seed=SEED)

    # Счётчик, сколько уже взяли из каждого класса
    taken = {label: 0 for label in LABEL_NAMES}
    records: list[dict] = []

    for row in ds:
        label = row["label"]
        if taken[label] >= PER_CLASS:
            continue  # из этого класса уже набрали достаточно

        text = row["text"].strip()
        category = LABEL_NAMES[label]

        # name = категория + начало текста (для удобного отображения источника)
        short = text[:60].replace("\n", " ")
        name = f"[{category}] {short}..."

        records.append({"name": name, "text": text})
        taken[label] += 1

        # Если все классы заполнены — выходим
        if all(taken[l] >= PER_CLASS for l in LABEL_NAMES):
            break

    return records


def main() -> None:
    records = build_datasets()

    # Проставляем сквозные id (0..n)
    for i, item in enumerate(records):
        item["id"] = i

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(
        json.dumps({"datasets": records}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Записано {len(records)} записей -> {OUT_JSON}")


if __name__ == "__main__":
    main()