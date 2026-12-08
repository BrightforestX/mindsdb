#!/usr/bin/env python3
"""
Manual smoke script to check MCP-related imports. Not part of the pytest suite.
"""
import glob
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    print("Checking for MCP implementation...")
    sys.path.insert(0, str(REPO_ROOT))

    mcp_files = glob.glob(str(REPO_ROOT / "mindsdb/api/mcp/*.py"))
    print(f"MCP directory files: {mcp_files}")

    os.environ.pop("MINDSDB_CONFIG_PATH", None)
    from mindsdb.utilities.config import Config

    Config()
    print("Config loaded successfully")

    apis = os.getenv("MINDSDB_APIS", "http,mysql")
    print(f"APIs to start: {apis}")

    try:
        from mindsdb.api import mcp

        print("MCP module imported successfully")
        print(f"MCP module contents: {dir(mcp)}")
    except ImportError as exc:
        print(f"MCP module import failed: {exc}")

    try:
        from mindsdb.interfaces.skills.skill_tool import SkillToolController

        print("SkillToolController imported successfully")
        SkillToolController()
        print("SkillToolController instantiated")
    except Exception as exc:
        print(f"SkillToolController import/init failed: {exc}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())