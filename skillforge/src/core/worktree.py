"""worktree.py - Git-First隔离

Git Worktree作为Agent隔离边界 - 利用已有基础设施而非自建。
每个Agent有独立working tree, 编辑不冲突。
"""
from __future__ import annotations
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class WorktreeInfo:
    """Worktree信息"""
    path: str
    branch: str
    base_ref: str           # "fresh" or "head"


class WorktreeManager:
    """Git Worktree隔离管理器"""

    WORKTREE_DIR = ".skillforge/worktrees"

    def __init__(self, repo_root: str):
        self.repo_root = Path(repo_root)
        self.current_worktree: Optional[WorktreeInfo] = None

    def create(self, name: str, base_ref: str = "fresh") -> WorktreeInfo:
        """创建隔离worktree

        base_ref:
            "fresh" - 从origin/<default>创建(默认)
            "head"  - 从当前HEAD创建(保留未推送提交)
        """
        worktree_path = self.repo_root / self.WORKTREE_DIR / name
        branch_name = f"af-{name}"

        if base_ref == "fresh":
            base = self._get_remote_default_branch()
        else:
            base = "HEAD"

        # git worktree add <path> -b <branch> <base>
        worktree_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            subprocess.run(
                ["git", "worktree", "add", str(worktree_path),
                 "-b", branch_name, base],
                cwd=self.repo_root, check=True, capture_output=True,
            )
        except subprocess.CalledProcessError as e:
            # 如果已存在, 尝试删除重建
            if "already exists" in (e.stderr or "").decode("utf-8", errors="ignore"):
                pass
            else:
                raise

        info = WorktreeInfo(path=str(worktree_path), branch=branch_name, base_ref=base_ref)
        return info

    def enter(self, path_or_info) -> None:
        """进入worktree - 切换工作目录"""
        path = path_or_info.path if isinstance(path_or_info, WorktreeInfo) else path_or_info
        if not Path(path).exists():
            raise FileNotFoundError(f"Worktree not found: {path}")
        os.chdir(path)
        self.current_worktree = WorktreeInfo(path=path, branch="", base_ref="head")

    def exit(self, action: str = "keep", discard: bool = False) -> None:
        """退出worktree

        action:
            "keep"   - 保留worktree(稍后继续工作)
            "remove" - 删除worktree
        """
        if not self.current_worktree:
            return

        wt_path = Path(self.current_worktree.path)

        if action == "remove":
            if not discard and self._has_uncommitted_changes(wt_path):
                raise RuntimeError(
                    "Worktree has uncommitted changes. Set discard=True to force remove."
                )
            # 不fallback到rm -rf, 用git worktree remove
            try:
                subprocess.run(
                    ["git", "worktree", "remove", "--force", str(wt_path)],
                    cwd=self.repo_root, check=True, capture_output=True,
                )
            except subprocess.CalledProcessError:
                pass  # 删除失败不报错(可能已被删除)

        # 回到repo root
        os.chdir(self.repo_root)
        self.current_worktree = None

    def list_worktrees(self) -> list[str]:
        """列出所有worktree"""
        try:
            result = subprocess.run(
                ["git", "worktree", "list"],
                cwd=self.repo_root, check=True, capture_output=True, text=True,
            )
            return [line.split()[0] for line in result.stdout.strip().split("\n") if line]
        except subprocess.CalledProcessError:
            return []

    def _get_remote_default_branch(self) -> str:
        """获取远程默认分支"""
        try:
            result = subprocess.run(
                ["git", "symbolic-ref", "refs/remotes/origin/HEAD"],
                cwd=self.repo_root, check=True, capture_output=True, text=True,
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError:
            return "origin/main"

    def _has_uncommitted_changes(self, path: Path) -> bool:
        """检查worktree是否有未提交更改"""
        try:
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=path, check=True, capture_output=True, text=True,
            )
            return bool(result.stdout.strip())
        except subprocess.CalledProcessError:
            return False
