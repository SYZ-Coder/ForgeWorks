"""test_integration.py - 集成测试

验证SkillForge端到端工作流程。
"""
import sys
import asyncio
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.skillforge import SkillForge
from src.core.workflow_dsl import WorkflowEngine


def test_skillforge_creation():
    """测试SkillForge创建"""
    forge = SkillForge.create(working_directory=".")
    status = forge.status()
    assert "tools" in status
    assert "permission_mode" in status
    print("✓ SkillForge creation works")


def test_workflow_pipeline():
    """测试Workflow pipeline"""
    async def test():
        engine = WorkflowEngine()

        async def stage1(item, original, idx):
            return item * 2

        async def stage2(item, original, idx):
            return item + 1

        items = [1, 2, 3]
        results = await engine.pipeline(items, stage1, stage2)
        # (1*2+1, 2*2+1, 3*2+1) = (3, 5, 7)
        assert results == [3, 5, 7], f"Expected [3,5,7], got {results}"
    asyncio.run(test())
    print("✓ Workflow pipeline works")


def test_workflow_parallel():
    """测试Workflow parallel"""
    async def test():
        engine = WorkflowEngine()

        async def thunk1():
            return "a"

        async def thunk2():
            return "b"

        results = await engine.parallel([thunk1, thunk2])
        assert "a" in results
        assert "b" in results
    asyncio.run(test())
    print("✓ Workflow parallel works")


def test_run_simple():
    """测试简单run"""
    forge = SkillForge.create()
    result = forge.run("test prompt")
    assert "output" in result
    print("✓ Simple run works")


if __name__ == "__main__":
    test_skillforge_creation()
    test_workflow_pipeline()
    test_workflow_parallel()
    test_run_simple()
    print("\n✅ All integration tests passed!")
