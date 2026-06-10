"""Сборка TF-IDF индекса: ingest + chunk + fit + сохранение на диск."""

import pickle
import shutil
import sys
from pathlib import Path

import scipy.sparse
from sklearn.feature_extraction.text import TfidfVectorizer

# Чтобы работали импорты app.* и ingest при запуске скрипта
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from app.chunker import load_documents, run as chunk_run
from app.config import (
    CHUNKS_JSONL,
    DATA_INDEX,
    INDEX_CHUNKS_JSONL,
    MATRIX_NPZ,
    VECTORIZER_PKL,
)
from ingest import run as ingest_run


def build_tfidf(texts: list[str]):
    """Обучить TF-IDF на текстах чанков -> модель + матрица чисел."""
    vectorizer = TfidfVectorizer()
    matrix = vectorizer.fit_transform(texts)
    return vectorizer, matrix


def save_index(vectorizer, matrix, chunks_path: Path = CHUNKS_JSONL) -> int:
    """Сохранить три артефакта индекса в data/index/."""
    DATA_INDEX.mkdir(parents=True, exist_ok=True)

    # 1) Словарь TF-IDF
    with VECTORIZER_PKL.open("wb") as f:
        pickle.dump(vectorizer, f)

    # 2) Матрица чисел
    scipy.sparse.save_npz(MATRIX_NPZ, matrix)

    # 3) Копия чанков рядом с индексом
    shutil.copy2(chunks_path, INDEX_CHUNKS_JSONL)
    return matrix.shape[0]


def run() -> int:
    # Полный offline-pipeline: сырые данные -> документы -> чанки -> индекс
    doc_count = ingest_run()
    chunk_count = chunk_run()

    chunks = load_documents(CHUNKS_JSONL)
    texts = [c["text"] for c in chunks]

    if not texts:
        raise ValueError("Нет чанков для индексации")

    vectorizer, matrix = build_tfidf(texts)
    save_index(vectorizer, matrix)
    print(f"Документов: {doc_count}, чанков: {chunk_count}, матрица: {matrix.shape}")
    return chunk_count


def main() -> None:
    run()
    print(f"Индекс сохранён -> {DATA_INDEX}")


if __name__ == "__main__":
    main()