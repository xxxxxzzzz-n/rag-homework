"""Retrieval: загрузка TF-IDF индекса и поиск top-k по cosine similarity."""

import pickle
from pathlib import Path

import scipy.sparse
from sklearn.metrics.pairwise import cosine_similarity

from app.chunker import load_documents
from app.config import INDEX_CHUNKS_JSONL, MATRIX_NPZ, TOP_K, VECTORIZER_PKL


class Retriever:
    """Загружает индекс один раз и ищет похожие чанки по запросу."""

    def __init__(
        self,
        vectorizer_path: Path = VECTORIZER_PKL,
        matrix_path: Path = MATRIX_NPZ,
        chunks_path: Path = INDEX_CHUNKS_JSONL,
    ) -> None:
        self.vectorizer = self._load_vectorizer(vectorizer_path)
        self.matrix = self._load_matrix(matrix_path)
        self.chunks = load_documents(chunks_path)

        # Защита: число строк матрицы должно совпадать с числом чанков
        if self.matrix.shape[0] != len(self.chunks):
            raise ValueError("Число строк матрицы не совпадает с числом чанков")

    @staticmethod
    def _load_vectorizer(path: Path):
        if not path.exists():
            raise FileNotFoundError(
                f"Индекс не найден: {path}. "
                f"Запустите: uv run python scripts/build_index.py"
            )
        with path.open("rb") as f:
            return pickle.load(f)

    @staticmethod
    def _load_matrix(path: Path) -> scipy.sparse.csr_matrix:
        if not path.exists():
            raise FileNotFoundError(
                f"Индекс не найден: {path}. "
                f"Запустите: uv run python scripts/build_index.py"
            )
        return scipy.sparse.load_npz(path)

    def search(self, query: str, k: int = TOP_K) -> list[dict]:
        """Вопрос -> список top-k чанков с score."""
        if not query.strip():
            return []

        k = min(k, len(self.chunks))

        # Превращаем запрос в вектор тем же словарём, что и чанки
        query_vec = self.vectorizer.transform([query.strip()])

        # Похожесть запроса на каждый чанк
        scores = cosine_similarity(query_vec, self.matrix).flatten()

        # Берём индексы k самых похожих чанков (по убыванию score)
        top_indices = scores.argsort()[::-1][:k]

        results = []
        for idx in top_indices:
            chunk = self.chunks[idx]
            results.append(
                {
                    "text": chunk["text"],
                    "doc_id": chunk["doc_id"],
                    "name": chunk["name"],
                    "score": float(scores[idx]),
                }
            )
        return results