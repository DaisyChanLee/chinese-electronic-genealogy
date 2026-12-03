# -*- coding: utf-8 -*-
"""发布前扫描技能目录。发现真实族谱痕迹时以状态码 1 退出。

本脚本不内置任何人名清单。它只允许模板里的三个占位姓名，
并拒绝证件号、电话、内嵌图片和非空的生卒住址字段。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ALLOWED_NAMES = {"始祖名", "始祖配偶", "二世名"}
SENSITIVE_KEYS = {
    "birth_lunar",
    "birth_solar",
    "death_lunar",
    "death_solar",
    "birthplace",
    "burial",
    "residence",
    "migration",
    "bio",
    "phone",
    "mobile",
    "email",
    "id_card",
}
PLACE_RE = re.compile(r"(省|自治区|特别行政区|市|县|旗|盟|村|镇|乡|街道|小区|号楼)")
PHONE_RE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
ID_RE = re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)")
FORBIDDEN_SUFFIXES = {
    ".jpg",
    ".jpeg",
    ".png",
    ".gif",
    ".webp",
    ".pdf",
    ".zip",
    ".ged",
    ".xls",
    ".xlsx",
    ".pyc",
}
FORBIDDEN_NAMES = {
    "family-data.js",
    "family.json",
    "kinship-shihe.json",
    "kinship-shihe-data.js",
}
MAX_BYTES = 200_000


def skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def fail(findings: list[str], message: str) -> None:
    findings.append(message)


def scan_strings(value, findings: list[str], where: str) -> None:
    if isinstance(value, str):
        if "data:image" in value or "base64," in value:
            fail(findings, f"{where} 含有内嵌图片")
        if PHONE_RE.search(value):
            fail(findings, f"{where} 含有电话号码")
        if ID_RE.search(value):
            fail(findings, f"{where} 含有身份证号样式的数字")
    elif isinstance(value, dict):
        for key, item in value.items():
            scan_strings(item, findings, f"{where}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            scan_strings(item, findings, f"{where}[{index}]")


def scan_json(path: Path, findings: list[str]) -> None:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        fail(findings, f"{path.name} 不是合法 JSON：{exc}")
        return
    scan_strings(data, findings, path.name)
    if isinstance(data, dict) and str(data.get("apiKey") or "").strip():
        fail(findings, f"{path.name} 写了 apiKey")
    people = data.get("people") if isinstance(data, dict) else None
    if people is None:
        return
    if not isinstance(people, list):
        fail(findings, f"{path.name} 的 people 不是数组")
        return
    if len(people) > 3:
        fail(findings, f"{path.name} 的人数超过空白模板")
    for person in people:
        if not isinstance(person, dict):
            fail(findings, f"{path.name} 含有无法识别的人物条目")
            continue
        name = str(person.get("name") or "")
        if name not in ALLOWED_NAMES:
            fail(findings, f"{path.name} 出现模板以外的姓名")
        for key in SENSITIVE_KEYS:
            if str(person.get(key) or "").strip():
                fail(findings, f"{path.name} 的占位人物写了 {key}")
        if person.get("photos"):
            fail(findings, f"{path.name} 含有照片")
        if str(person.get("photo_default") or "").strip():
            fail(findings, f"{path.name} 指定了默认照片")
    meta = data.get("meta") if isinstance(data.get("meta"), dict) else {}
    for key in ("ancestral_home", "migration", "migration_note", "residences_summary", "preface"):
        text = str(meta.get(key) or "")
        if PLACE_RE.search(text):
            fail(findings, f"{path.name} 的 meta.{key} 含有具体地名")


def scan(root: Path) -> list[str]:
    findings: list[str] = []
    if not root.is_dir():
        return [f"目录不存在：{root}"]
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        parts = path.relative_to(root).parts
        if any(part.startswith(".") for part in parts):
            continue
        rel = path.relative_to(root).as_posix()
        if "__pycache__" in parts:
            fail(findings, f"{rel} 是构建缓存，不能放进技能包")
            continue
        if path.stat().st_size > MAX_BYTES:
            fail(findings, f"{rel} 超过 {MAX_BYTES} 字节")
        if path.suffix.lower() in FORBIDDEN_SUFFIXES or path.name in FORBIDDEN_NAMES:
            fail(findings, f"{rel} 不属于可发布的技能文件")
        if path.suffix.lower() == ".json":
            scan_json(path, findings)
    return findings


def main(argv: list[str]) -> int:
    root = Path(argv[1]).resolve() if len(argv) > 1 else skill_root()
    findings = scan(root)
    if findings:
        print(f"不能发布：{root}")
        for item in findings:
            print(f"- {item}")
        return 1
    print(f"通过：{root}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(sys.argv))
