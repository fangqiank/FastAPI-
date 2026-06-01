"""向量存储 -- InMemory 实现（演示用），后续可替换为 Milvus/Qdrant/pgvector"""

import math
import uuid
from typing import Any

from app.core.config import settings


class VectorSearchResult:
    def __init__(self, document_id: uuid.UUID, text: str, score: float):
        self.document_id = document_id
        self.text = text
        self.score = score


class InMemoryVectorStore:
    def __init__(self) -> None:
        self._entries: list[tuple[uuid.UUID, str, list[float]]] = []

    async def store(self, document_id: uuid.UUID, text: str, embedding: list[float]) -> None:
        self._entries.append((document_id, text, embedding))

    async def search(self, query_embedding: list[float], top_k: int = 5) -> list[VectorSearchResult]:
        if not self._entries:
            # 没有数据时返回模拟结果
            return [
                VectorSearchResult(
                    document_id=uuid.uuid4(),
                    text="这是模拟的检索结果。请上传真实文档以获得实际检索能力。",
                    score=0.85,
                )
            ]

        results = []
        for doc_id, text, embedding in self._entries:
            score = self._cosine_similarity(query_embedding, embedding)
            results.append(VectorSearchResult(document_id=doc_id, text=text, score=score))

        results.sort(key=lambda r: r.score, reverse=True)
        return results[:top_k]

    async def is_healthy(self) -> bool:
        return True

    @staticmethod
    def _cosine_similarity(a: list[float], b: list[float]) -> float:
        if len(a) != len(b) or not a:
            return 0.0
        dot = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(x * x for x in b))
        return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0
