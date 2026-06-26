"""main.py - CLI入口

使用方式:
    skillforge run --model sonnet --permission auto
    skillforge run -p "修复登录bug" --plugin bug-fix
    skillforge status
    skillforge plugin list
    skillforge workflow test-gen --target src/payment/
"""
from __future__ import annotations
import sys
import argparse
from pathlib import Path

# 确保src在路径中
sys.path.insert(0, str(Path(__file__).parent.parent))


def main():
    parser = argparse.ArgumentParser(
        prog="skillforge",
        description="SkillForge - 企业通用化AI编程能力框架",
    )
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # run命令
    run_parser = subparsers.add_parser("run", help="运行Agent会话")
    run_parser.add_argument("-p", "--prompt", help="单次prompt")
    run_parser.add_argument("--model", default="sonnet")
    run_parser.add_argument("--provider", default="anthropic")
    run_parser.add_argument("--permission", default="default")
    run_parser.add_argument("--settings", help="settings.json路径")
    run_parser.add_argument("--cwd", default=".", help="工作目录")
    run_parser.add_argument("--context-window", type=int, default=200000)

    # status命令
    subparsers.add_parser("status", help="查看当前状态")

    # plugin命令
    plugin_parser = subparsers.add_parser("plugin", help="插件管理")
    plugin_parser.add_argument("action", choices=["list"], help="list: 列出插件")

    # workflow命令
    wf_parser = subparsers.add_parser("workflow", help="运行workflow")
    wf_parser.add_argument("name", help="workflow名称")
    wf_parser.add_argument("--target", help="目标文件/目录")

    # reload命令
    subparsers.add_parser("reload", help="热重载技能")

    args = parser.parse_args()

    if args.command == "run":
        cmd_run(args)
    elif args.command == "status":
        cmd_status(args)
    elif args.command == "plugin":
        cmd_plugin(args)
    elif args.command == "workflow":
        cmd_workflow(args)
    elif args.command == "reload":
        cmd_reload(args)
    else:
        parser.print_help()


def cmd_run(args):
    """运行Agent会话"""
    from skillforge import SkillForge
    forge = SkillForge.create(
        working_directory=args.cwd,
        settings_path=args.settings,
        model=args.model,
        provider=args.provider,
        context_window=args.context_window,
    )
    if args.prompt:
        result = forge.run(args.prompt)
        print(result["output"])
    else:
        # 交互式REPL
        print("SkillForge Interactive Mode (type 'exit' to quit)")
        print("=" * 50)
        while True:
            try:
                prompt = input("\n> ").strip()
                if prompt.lower() in ("exit", "quit", "q"):
                    break
                if not prompt:
                    continue
                result = forge.run(prompt)
                print(result["output"])
            except (KeyboardInterrupt, EOFError):
                print("\nBye!")
                break


def cmd_status(args):
    """查看状态"""
    from skillforge import SkillForge
    forge = SkillForge.create()
    status = forge.status()
    print("SkillForge Status")
    print("=" * 50)
    print(f"Plugins:    {', '.join(status['plugins']) or 'none'}")
    print(f"Agents:     {', '.join(status['agents']) or 'none'}")
    print(f"Skills:     {', '.join(status['skills']) or 'none'}")
    print(f"Tools:      {', '.join(status['tools'])}")
    print(f"Permission: {status['permission_mode']}")
    print(f"Model:      {status['model']}")


def cmd_plugin(args):
    """插件管理"""
    from skillforge import SkillForge
    forge = SkillForge.create()
    if args.action == "list":
        print("Installed Plugins:")
        print("=" * 50)
        for name, plugin in forge.plugin_system.plugins.items():
            print(f"  {name} v{plugin.manifest.version}")
            if plugin.manifest.description:
                print(f"    {plugin.manifest.description}")
            print(f"    agents: {len(plugin.agents)}, skills: {len(plugin.skills)}")


def cmd_workflow(args):
    """运行workflow"""
    from skillforge import SkillForge
    forge = SkillForge.create()
    target = args.target or "."
    # 根据workflow名称路由到对应插件命令
    cmd_file = forge.plugin_system.find_command(f"{args.name}")
    if cmd_file:
        result = forge.run(f"/{args.name} {target}")
        print(result["output"])
    else:
        print(f"Workflow '{args.name}' not found")


def cmd_reload(args):
    """热重载技能"""
    from skillforge import SkillForge
    forge = SkillForge.create()
    delta = forge.reload_skills()
    print("Skill Reload")
    print("=" * 50)
    if delta["added"]:
        print(f"Added: {', '.join(delta['added'])}")
    if delta["modified"]:
        print(f"Modified: {', '.join(delta['modified'])}")
    if delta["removed"]:
        print(f"Removed: {', '.join(delta['removed'])}")
    if not any(delta.values()):
        print("No changes detected")


if __name__ == "__main__":
    main()
