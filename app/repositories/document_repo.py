"""文档仓库 -- InMemory 实现"""

import uuid
from typing import Optional

from app.models.entities import Document


class InMemoryDocumentRepository:
    def __init__(self) -> None:
        self._store: dict[uuid.UUID, Document] = {}

    async def get_by_id(self, doc_id: uuid.UUID) -> Optional[Document]:
        return self._store.get(doc_id)

    async def get_all(self) -> list[Document]:
        return list(self._store.values())

    async def add(self, document: Document) -> Document:
        self._store[document.id] = document
        return document

    async def update(self, document: Document) -> None:
        self._store[document.id] = document

    async def delete(self, doc_id: uuid.UUID) -> None:
        self._store.pop(doc_id, None)

    async def is_healthy(self) -> bool:
        return True
