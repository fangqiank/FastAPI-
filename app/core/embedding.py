"""Embedding 工具 -- 生成 mock 向量，后续替换为真实 Embedding 模型"""

import random


def generate_mock_embedding(text: str, dim: int = 128) -> list[float]:
    """基于文本哈希的确定性 mock 向量"""
    rng = random.Random(hash(text))
    return [rng.uniform(-1, 1) for _ in range(dim)]
