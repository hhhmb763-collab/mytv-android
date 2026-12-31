#!/usr/bin/env python3
"""提取 CHANGELOG.md 中指定版本小节，输出到 stdout。

用法: extract_changelog.py <version>   # 如 0.0.1 或 v0.0.1
找不到时输出通用说明并以非零码退出由调用方决定是否容忍。
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("用法: extract_changelog.py <version>")
    version = sys.argv[1].strip().lstrip("vV")
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    pattern = re.compile(
        rf"^## v{re.escape(version)}\b.*?(?=^## v|\Z)", re.MULTILINE | re.DOTALL
    )
    match = pattern.search(text)
    if not match:
        print(f"适配版 v{version} 发布。")
        raise SystemExit(1)
    print(match.group(0).strip())


if __name__ == "__main__":
    main()
