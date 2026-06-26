"""skill_loader.py - 渐进式技能加载器

虚拟内存式设计: 元数据始终可见(低开销) → 核心按需加载 → 参考惰性读取。
"""
from __future__ import annotations
import re
from pathlib import Path
from typing import Optional

from ..models.skill_schema import (
    SkillMetadata, SkillBody, SkillDelta, SkillBudget,
)


class SkillLoader:
    """三级渐进式技能加载器"""

    def __init__(self, skill_dirs: list[Path], context_window: int = 200_000):
        self.skill_dirs = [Path(d) for d in skill_dirs]
        self.budget = SkillBudget(context_window=context_window)
        self._cache: dict[str, SkillMetadata] = {}
        self._last_scan: list[SkillMetadata] = []

    def load_metadata(self) -> list[SkillMetadata]:
        """Tier 1: 始终可见 (~100字/技能, 占2%上下文预算)"""
        skills = self._scan_all_skills()
        self._last_scan = skills
        # 截断到预算内
        kept, truncated = self.budget.truncate_listing(skills)
        if truncated > 0:
            # 生产环境应发出警告
            pass
        # 更新缓存
        self._cache = {s.name: s for s in kept}
        return kept

    def load_skill(self, name: str) -> Optional[SkillBody]:
        """Tier 2: 激活时加载 (<5k字)

        三种触发方式:
            user-slash: 用户输入 /skill-name
            claude-proactive: Claude自主判断相关
            nested-skill: 一个技能引用另一个
        """
        meta = self._cache.get(name)
        if not meta or not meta.path:
            return None

        skill_md_path = meta.path / "SKILL.md"
        if not skill_md_path.exists():
            return None

        frontmatter, body = self._parse_skill_md(skill_md_path)

        # 扫描引用/示例/脚本目录
        references = self._list_subdir(meta.path / "references")
        examples = self._list_subdir(meta.path / "examples")
        scripts = self._list_subdir(meta.path / "scripts")

        return SkillBody(
            frontmatter=frontmatter,
            body=body,
            references=references,
            examples=examples,
            scripts=scripts,
        )

    def load_reference(self, skill_name: str, ref_name: str) -> Optional[str]:
        """Tier 3: 按需加载引用文件"""
        meta = self._cache.get(skill_name)
        if not meta or not meta.path:
            return None
        ref_path = meta.path / "references" / ref_name
        if not ref_path.exists():
            return None
        return ref_path.read_text(encoding="utf-8")

    def execute_script(self, skill_name: str, script_name: str, *args) -> str:
        """执行技能脚本 - 源码不进上下文! 只获取输出

        这是渐进式加载的关键: 脚本可以执行而不消耗Token。
        """
        import subprocess
        meta = self._cache.get(skill_name)
        if not meta or not meta.path:
            return ""
        script_path = meta.path / "scripts" / script_name
        if not script_path.exists():
            return ""
        try:
            result = subprocess.run(
                ["bash", str(script_path), *args],
                capture_output=True, text=True, timeout=60,
            )
            return result.stdout
        except Exception as e:
            return f"Script error: {e}"

    def hot_reload(self) -> SkillDelta:
        """增量热重载 - 只通告变更delta

        避免全量重载浪费Token: 每次节省~600 tokens。
        """
        current = self._scan_all_skills()
        current_names = {s.name for s in current}
        last_names = {s.name for s in self._last_scan}
        last_map = {s.name: s for s in self._last_scan}
        current_map = {s.name: s for s in current}

        added = [s for s in current if s.name not in last_names]
        removed = [n for n in last_names if n not in current_names]
        modified = []
        for name in current_names & last_names:
            if self._signature(last_map[name]) != self._signature(current_map[name]):
                modified.append(current_map[name])

        self._last_scan = current
        self._cache = {s.name: s for s in current}
        return SkillDelta(added=added, modified=modified, removed=removed)

    def _scan_all_skills(self) -> list[SkillMetadata]:
        """扫描所有技能目录"""
        skills = []
        seen_names = set()
        for skill_dir in self.skill_dirs:
            if not skill_dir.exists():
                continue
            # 扫描每个子目录是否包含SKILL.md
            for entry in sorted(skill_dir.iterdir()):
                if not entry.is_dir():
                    continue
                skill_md = entry / "SKILL.md"
                if not skill_md.exists():
                    continue
                meta = self._parse_skill_metadata(skill_md)
                if meta.name in seen_names:
                    continue  # 邻近解析: 先扫描到的胜出
                seen_names.add(meta.name)
                skills.append(meta)
        return skills

    def _parse_skill_metadata(self, skill_md_path: Path) -> SkillMetadata:
        """解析SKILL.md的frontmatter"""
        frontmatter, _ = self._parse_skill_md(skill_md_path)
        name = frontmatter.get("name", skill_md_path.parent.name)
        desc = frontmatter.get("description", "")
        return SkillMetadata(
            name=name,
            description=desc,
            version=frontmatter.get("version", "0.1.0"),
            path=skill_md_path.parent,
            allowed_tools=self._parse_list(frontmatter.get("allowed-tools")),
            disallowed_tools=self._parse_list(frontmatter.get("disallowed-tools")),
            model=frontmatter.get("model"),
            context=frontmatter.get("context"),
        )

    def _parse_skill_md(self, path: Path) -> tuple[dict, str]:
        """解析YAML frontmatter + Markdown体"""
        content = path.read_text(encoding="utf-8")
        # 匹配 --- frontmatter ---
        match = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)", content, re.DOTALL)
        if not match:
            return {}, content
        yaml_text, body = match.groups()
        frontmatter = self._parse_simple_yaml(yaml_text)
        return frontmatter, body

    def _parse_simple_yaml(self, yaml_text: str) -> dict:
        """简单YAML解析 (避免pyyaml依赖)"""
        result = {}
        current_list_key = None
        for line in yaml_text.split("\n"):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if line.startswith("  - ") and current_list_key:
                result[current_list_key].append(stripped[2:].strip().strip('"'))
                continue
            if ":" in stripped:
                key, _, value = stripped.partition(":")
                key = key.strip()
                value = value.strip().strip('"')
                if not value:
                    result[key] = []
                    current_list_key = key
                else:
                    result[key] = value
                    current_list_key = None
        return result

    def _parse_list(self, value) -> list[str]:
        """解析列表字段"""
        if isinstance(value, list):
            return value
        if isinstance(value, str):
            return [s.strip() for s in value.split(",")]
        return []

    def _list_subdir(self, path: Path) -> list[str]:
        """列出子目录中的文件名"""
        if not path.exists():
            return []
        return [f.name for f in path.iterdir() if f.is_file()]

    def _signature(self, meta: SkillMetadata) -> str:
        """技能签名 - 用于热重载变更检测"""
        if not meta.path:
            return meta.name
        skill_md = meta.path / "SKILL.md"
        try:
            stat = skill_md.stat()
            return f"{meta.name}:{stat.st_mtime}:{stat.st_size}"
        except Exception:
            return meta.name
