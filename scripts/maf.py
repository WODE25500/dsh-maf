#!/usr/bin/env python3
"""dsh-maf engine — wraps the Microsoft Agent Framework (MAF) Python SDK.

Actions:
  status          show installed MAF package versions
  validate        check a declarative agent/workflow YAML parses
  run-agent       run a declarative agent from YAML with a prompt
  run-workflow    run a declarative workflow sample directory (python main.py)
  scaffold        write a minimal declarative agent YAML to a path

Requires: pip install agent-framework agent-framework-declarative python-dotenv
"""
import argparse
import asyncio
import importlib.metadata
import os
import subprocess
import sys
from pathlib import Path


def cmd_status() -> int:
    print("MAF packages:")
    for pkg in ("agent-framework", "agent-framework-declarative"):
        try:
            v = importlib.metadata.version(pkg)
            print(f"  {pkg}: {v}")
        except importlib.metadata.PackageNotFoundError:
            print(f"  {pkg}: NOT INSTALLED (pip install {pkg})")
    return 0


def cmd_validate(yaml_path: str) -> int:
    p = Path(yaml_path)
    if not p.exists():
        print(f"error: {yaml_path} does not exist", file=sys.stderr)
        return 2
    try:
        from agent_framework.declarative import AgentFactory, DeclarativeLoaderError
    except ImportError as e:
        print(f"error: missing dependency — {e}", file=sys.stderr)
        print("  pip install agent-framework agent-framework-declarative", file=sys.stderr)
        return 2
    try:
        factory = AgentFactory(safe_mode=False)
        factory.create_agent_from_yaml_path(p)
        print(f"OK: {yaml_path} parsed as a declarative agent")
        return 0
    except DeclarativeLoaderError as e:
        print(f"validation failed: {e}", file=sys.stderr)
        return 1
    except Exception as e:  # noqa: BLE001
        print(f"validation error: {e}", file=sys.stderr)
        return 1


async def run_agent_async(yaml_path: str, prompt: str) -> int:
    try:
        from agent_framework.declarative import AgentFactory
    except ImportError as e:
        print(f"error: missing dependency — {e}", file=sys.stderr)
        return 2
    p = Path(yaml_path)
    if not p.exists():
        print(f"error: {yaml_path} does not exist", file=sys.stderr)
        return 2
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass  # optional
    try:
        agent = AgentFactory(safe_mode=False).create_agent_from_yaml_path(p)
        response = await agent.run(prompt)
        try:
            print("Agent response:", response.value)
        except Exception:  # noqa: BLE001
            print("Agent response:", response.text)
        return 0
    except Exception as e:  # noqa: BLE001
        print(f"agent run failed: {e}", file=sys.stderr)
        return 1


def cmd_run_agent(yaml_path: str, prompt: str) -> int:
    return asyncio.run(run_agent_async(yaml_path, prompt))


def cmd_run_workflow(workdir: str, main_script: str) -> int:
    d = Path(workdir)
    if not d.exists():
        print(f"error: {workdir} does not exist", file=sys.stderr)
        return 2
    script = d / (main_script or "main.py")
    if not script.exists():
        print(f"error: {script} does not exist", file=sys.stderr)
        print("  declarative workflow samples need a main.py that loads and runs the YAML", file=sys.stderr)
        return 2
    env = dict(os.environ)
    env["PYTHONPATH"] = str(d) + os.pathsep + env.get("PYTHONPATH", "")
    return subprocess.call([sys.executable, str(script)], cwd=str(d), env=env)


def cmd_scaffold(out_path: str, kind: str) -> int:
    p = Path(out_path)
    if p.exists():
        print(f"error: {out_path} already exists", file=sys.stderr)
        return 2
    if kind == "workflow":
        yaml = """name: my-workflow
description: A simple workflow example

actions:
  - kind: SetValue
    path: turn.greeting
    value: Hello, World!

  - kind: SendActivity
    activity:
      text: =turn.greeting
"""
    else:
        yaml = """kind: Prompt
name: Assistant
description: Helpful assistant
instructions: You are a helpful assistant.

model:
    id: =Env.OPENAI_CHAT_MODEL_ID
    provider: OpenAI
    apiType: Chat
"""
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(yaml, encoding="utf-8")
    print(f"wrote {out_path}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="action", required=True)

    sub.add_parser("status")

    p = sub.add_parser("validate")
    p.add_argument("yaml_path")

    p = sub.add_parser("run-agent")
    p.add_argument("yaml_path")
    p.add_argument("prompt")

    p = sub.add_parser("run-workflow")
    p.add_argument("workdir")
    p.add_argument("--main", default="main.py", help="script to run (default main.py)")

    p = sub.add_parser("scaffold")
    p.add_argument("out_path")
    p.add_argument("--kind", choices=["agent", "workflow"], default="agent")

    args = ap.parse_args()
    if args.action == "status":
        return cmd_status()
    if args.action == "validate":
        return cmd_validate(args.yaml_path)
    if args.action == "run-agent":
        return cmd_run_agent(args.yaml_path, args.prompt)
    if args.action == "run-workflow":
        return cmd_run_workflow(args.workdir, args.main)
    if args.action == "scaffold":
        return cmd_scaffold(args.out_path, args.kind)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
