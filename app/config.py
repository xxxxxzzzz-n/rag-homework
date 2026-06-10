"""Единое место для путей и параметров проекта."""

from pathlib import Path

# Корень проекта (app/ -> на уровень выше)
ROOT = Path(__file__).resolve().parent.parent

# --- Пути к данным ---
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
DATA_INDEX = ROOT / "data" / "index"

RAW_DATASETS = DATA_RAW / "datasets.json"
DOCUMENTS_JSONL = DATA_PROCESSED / "documents.jsonl"
CHUNKS_JSONL = DATA_PROCESSED / "chunks.jsonl"

# Файлы индекса
VECTORIZER_PKL = DATA_INDEX / "vectorizer.pkl"
MATRIX_NPZ = DATA_INDEX / "matrix.npz"
INDEX_CHUNKS_JSONL = DATA_INDEX / "chunks.jsonl"

# --- Параметры чанкинга ---
CHUNK_MAX_CHARS = 400   # максимальная длина одного чанка
CHUNK_OVERLAP = 50      # нахлёст между соседними чанками

# --- Параметры поиска ---
TOP_K = 3   # сколько фрагментов возвращать на запрос