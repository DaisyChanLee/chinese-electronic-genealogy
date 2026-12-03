# -*- coding: utf-8 -*-
"""检查 family.json 的结构和指称是否闭合。不含任何家族数据。"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def check(data: dict) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(data, dict):
        return ["根节点必须是对象"], []
    meta = data.get("meta")
    people = data.get("people")
    if not isinstance(meta, dict):
        errors.append("缺少 meta 对象")
        meta = {}
    if not isinstance(people, list) or not people:
        errors.append("people 必须是非空数组")
        return errors, warnings

    ids: list[str] = []
    by_id: dict[str, dict] = {}
    for i, person in enumerate(people):
        if not isinstance(person, dict):
            errors.append(f"people[{i}] 不是对象")
            continue
        pid = person.get("id")
        if not isinstance(pid, str) or not pid.strip():
            errors.append(f"people[{i}] 缺少 id")
            continue
        if pid in by_id:
            errors.append(f"重复 id：{pid}")
        by_id[pid] = person
        ids.append(pid)
        if not str(person.get("name") or "").strip():
            errors.append(f"{pid} 缺少 name")
        if person.get("gender") not in ("男", "女"):
            errors.append(f"{pid} 的 gender 必须是「男」或「女」")
        gen = person.get("generation")
        if not isinstance(gen, int) or isinstance(gen, bool) or gen < 1:
            errors.append(f"{pid} 的 generation 必须是大于等于 1 的整数")
        if "deceased" in person and not isinstance(person.get("deceased"), bool):
            errors.append(f"{pid} 的 deceased 必须是布尔值")
        for key in ("spouse_ids", "children_ids", "divorced_spouse_ids", "photos"):
            value = person.get(key)
            if value is not None and not isinstance(value, list):
                errors.append(f"{pid} 的 {key} 必须是数组")

    id_set = set(by_id)
    for pid, person in by_id.items():
        for key in ("father_id", "mother_id"):
            value = person.get(key)
            if value and value not in id_set:
                errors.append(f"{pid} 的 {key} 指向不存在的 {value}")
        for key in ("spouse_ids", "children_ids", "divorced_spouse_ids"):
            for value in person.get(key) or []:
                if value not in id_set:
                    errors.append(f"{pid} 的 {key} 含有不存在的 {value}")
                if value == pid:
                    errors.append(f"{pid} 的 {key} 指向了自己")
        for sid in person.get("spouse_ids") or []:
            other = by_id.get(sid)
            if other and pid not in (other.get("spouse_ids") or []):
                errors.append(f"配偶未互指：{pid} 与 {sid}")
        gen = person.get("generation")
        for cid in person.get("children_ids") or []:
            child = by_id.get(cid)
            if not child:
                continue
            parents = {child.get("father_id"), child.get("mother_id")}
            if pid not in parents:
                warnings.append(f"{pid} 的 children_ids 含 {cid}，但对方父母栏未回指")
            if isinstance(gen, int) and isinstance(child.get("generation"), int):
                if child["generation"] != gen + 1 and child.get("role") != "spouse":
                    warnings.append(
                        f"{cid} 的世代是 {child['generation']}，其父或母 {pid} 是第 {gen} 世"
                    )

    root = meta.get("root_id")
    if root and root not in id_set:
        errors.append(f"meta.root_id 不存在：{root}")
    return errors, warnings


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("用法：python scripts/validate_family.py <family.json>")
        return 2
    path = Path(argv[1])
    if not path.is_file():
        print(f"找不到文件：{path}")
        return 2
    errors, warnings = check(load(path))
    for item in warnings:
        print(f"警告：{item}")
    if errors:
        for item in errors:
            print(f"错误：{item}")
        return 1
    print(f"通过：{path}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(sys.argv))
