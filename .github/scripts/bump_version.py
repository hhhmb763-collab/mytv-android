#!/usr/bin/env python3
"""上游同步成功后递增适配版版本：patch+1、version_code+1，更新 upstream.json 与 CHANGELOG。

用法: bump_version.py <upstream_commit_sha>
输出: 新版本号（stdout 最后一行），供 workflow 读取。
"""
import json
import pathlib
import sys
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parents[2]
META = ROOT / ".github" / "upstream.json"
CHANGELOG = ROOT / "CHANGELOG.md"


def bump(version: str) -> str:
    parts = version.strip().lstrip("vV").split(".")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        raise SystemExit(f"无法解析版本号: {version!r}")
    major, minor, patch = (int(p) for p in parts)
    return f"{major}.{minor}.{patch + 1}"


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("用法: bump_version.py <upstream_commit_sha>")
    upstream_commit = sys.argv[1].strip()
    meta = json.loads(META.read_text(encoding="utf-8"))
    new_version = bump(meta["adapt_version"])
    meta["adapt_version"] = new_version
    meta["version_code"] = int(meta["version_code"]) + 1
    meta["upstream_commit"] = upstream_commit
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    today = date.today().isoformat()
    section = (
        f"## v{new_version} - {today}\n\n"
        f"- 同步上游 `stable` 分支新提交 `{upstream_commit[:12]}`，自动合并适配并云端构建发布。\n"
        f"- 适配版改动（新包名、启动时自动进入全部频道开关、检测更新指向本仓库）保持不变。\n\n"
    )
    text = CHANGELOG.read_text(encoding="utf-8") if CHANGELOG.exists() else "# 更新日志\n\n"
    marker = "# 更新日志\n"
    if text.startswith(marker):
        text = marker + "\n" + section + text[len(marker):].lstrip("\n")
    else:
        text = section + text
    CHANGELOG.write_text(text, encoding="utf-8")
    print(new_version)


if __name__ == "__main__":
    main()
