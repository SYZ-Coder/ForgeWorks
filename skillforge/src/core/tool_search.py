"""tool_search.py - ToolSearch动态发现

MCP工具描述超10%上下文预算时自动延迟加载, 按需搜索发现。
"""
from __future__ import annotations
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    pass

from ..models.tool_schema import ToolSchema


class ToolSearch:
    """动态工具发现 - 超预算延迟加载"""

    def __init__(self, threshold_pct: float = 0.10):
        self.threshold_pct = threshold_pct    # 默认10%上下文预算
        self.deferred_tools: dict[str, ToolSchema] = {}  # 延迟的工具
        self.always_load: set[str] = set()    # alwaysLoad=True跳过延迟

    def register_tool(self, schema: ToolSchema, always_load: bool = False):
        """注册工具 - 根据预算决定是否延迟"""
        if always_load or schema.name in self.always_load:
            self.always_load.add(schema.name)
        else:
            # 默认延迟, 等待should_defer评估
            self.deferred_tools[schema.name] = schema

    def should_defer(self, tool_descriptions: dict[str, str],
                     context_window: int) -> bool:
        """判断是否需要延迟加载

        阈值: MCP工具描述超过10%上下文窗口。
        百分比比固定值更好: 小上下文不被淹没, 大上下文能加载更多。
        """
        total_tokens = self._estimate_tokens(tool_descriptions)
        return total_tokens > context_window * self.threshold_pct

    def search(self, query: str, top_k: int = 5) -> list[ToolSchema]:
        """搜索延迟工具 - 模型调用此方法发现看不到的工具

        模型遇到需要但看不到的工具时, 调用ToolSearch发现。
        """
        if not self.deferred_tools:
            return []
        scored = []
        query_lower = query.lower()
        for name, schema in self.deferred_tools.items():
            score = self._similarity_score(query_lower, schema)
            scored.append((score, schema))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [s for _, s in scored[:top_k]]

    def load_tool(self, tool_name: str) -> Optional[ToolSchema]:
        """加载具体工具

        Schema在压缩后也持久保留 - 已加载工具的Schema必须保留,
        否则压缩后类型验证会失败。
        """
        schema = self.deferred_tools.pop(tool_name, None)
        return schema

    def _estimate_tokens(self, text_dict: dict[str, str]) -> int:
        """估算Token数 (粗略: 4字符≈1token)"""
        total_chars = sum(len(v) for v in text_dict.values())
        return total_chars // 4

    def _similarity_score(self, query: str, schema: ToolSchema) -> float:
        """简单相似度评分 - 基于关键词重叠

        生产环境应用向量嵌入做语义搜索。
        """
        desc_words = set(schema.description.lower().split())
        query_words = set(query.split())

        # 描述重叠
        desc_overlap = len(desc_words & query_words)
        # 名称精确匹配加权
        name_exact = 1.0 if any(w in schema.name.lower() for w in query_words) else 0.0

        score = (desc_overlap / max(len(query_words), 1)) * 0.6 + name_exact * 0.4
        return score
