"""test_skill_loader.py - 技能加载器测试"""
import sys
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.models.skill_schema import SkillBudget, SkillMetadata


class TestSkillLoader:
    def test_budget_char_calculation(self):
        budget = SkillBudget(context_window=200_000, budget_pct=0.02)
        assert budget.char_budget == 4000

    def test_budget_truncate(self):
        budget = SkillBudget(context_window=100, budget_pct=0.02)  # 2字符预算
        skills = [
            SkillMetadata(name=f"skill-{i}", description="desc") for i in range(5)
        ]
        kept, truncated = budget.truncate_listing(skills)
        # 每个listing约20字符, 2字符预算只能保留0个
        assert len(kept) < 5

    def test_metadata_to_listing(self):
        meta = SkillMetadata(name="my-skill", description="Does X when Y")
        listing = meta.to_listing()
        assert "my-skill" in listing
        assert "Does X when Y" in listing


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
