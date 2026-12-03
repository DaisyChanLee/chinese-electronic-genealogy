# -*- coding: utf-8 -*-
"""从项目里的 data/family.json 生成文字谱，并写出离线浏览数据。

人物全部来自调用时指定的项目，脚本内不写死任何人。
不要把本脚本的输出放进技能目录。
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path


def project_root(argv: list[str]) -> Path:
    if "--root" in argv:
        return Path(argv[argv.index("--root") + 1]).resolve()
    here = Path(__file__).resolve()
    if here.parent.name == "tools":
        return here.parents[1]
    return Path.cwd()


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def by_id(people: list[dict]) -> dict[str, dict]:
    return {person["id"]: person for person in people}


def safe_part(text: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\s]+', "", text or "")
    return (cleaned or "家谱")[:40]


def date_line(lunar: str, solar: str) -> str:
    lunar = (lunar or "").strip()
    solar = (solar or "").strip()
    if lunar and solar:
        return f"阴历{lunar}（阳历{solar}）"
    if lunar:
        return f"阴历{lunar}"
    if solar:
        return f"阳历{solar}"
    return "不可考"


def name_mark(person: dict) -> str:
    text = person.get("name") or "失考"
    if person.get("deceased"):
        text += "†"
    if person.get("divorced"):
        text += "*"
    return text


def validate_refs(people: list[dict]) -> None:
    ids = {person["id"] for person in people}
    if len(ids) != len(people):
        raise SystemExit("存在重复 id")
    for person in people:
        pid = person["id"]
        for key in ("father_id", "mother_id"):
            value = person.get(key)
            if value and value not in ids:
                raise SystemExit(f"未知 {key}: {value} <- {pid}")
        for key in ("spouse_ids", "children_ids"):
            for value in person.get(key) or []:
                if value not in ids:
                    raise SystemExit(f"未知 {key}: {value} <- {pid}")


def render_person(person: dict, index: dict) -> list[str]:
    lines = [f"### {name_mark(person)}", ""]
    lines.append(f"- **世代：** 第{person.get('generation', '？')}世  ")
    if person.get("gender"):
        lines.append(f"- **性别：** {person['gender']}  ")
    if person.get("branch"):
        lines.append(f"- **房支：** {person['branch']}  ")
    if person.get("order_label"):
        lines.append(f"- **排行：** {person['order_label']}  ")
    if person.get("birth_lunar") or person.get("birth_solar") or person.get("deceased"):
        lines.append(
            f"- **生辰：** {date_line(person.get('birth_lunar', ''), person.get('birth_solar', ''))}  "
        )
    if person.get("deceased"):
        lines.append(
            f"- **卒年：** {date_line(person.get('death_lunar', ''), person.get('death_solar', ''))}  "
        )
        life = person.get("lifespan_xu")
        lines.append(f"- **享年：** 虚岁{life}岁  " if life else "- **享年：** 不可考  ")
    for label, key in (
        ("出生地", "birthplace"),
        ("现居", "residence"),
        ("迁徙", "migration"),
        ("葬地", "burial"),
    ):
        if person.get(key):
            lines.append(f"- **{label}：** {person[key]}  ")
    spouses = [index[i] for i in person.get("spouse_ids") or [] if i in index]
    if spouses and person.get("role") != "spouse":
        bits = []
        divorced_ids = set(person.get("divorced_spouse_ids") or [])
        for spouse in spouses:
            label = spouse.get("name") or ""
            if spouse.get("deceased"):
                label += "（已故）"
            if spouse.get("divorced") or spouse.get("id") in divorced_ids:
                label += "（已离）"
            bits.append(label)
        lines.append(f"- **配偶：** {'、'.join(bits)}  ")
    elif person.get("marital") in ("未婚", "无配偶"):
        lines.append(f"- **婚姻：** {person['marital']}  ")
    elif person.get("marital"):
        lines.append(f"- **配偶：** {person['marital']}  ")
    kids = [index[i] for i in person.get("children_ids") or [] if i in index]
    kids = [kid for kid in kids if kid.get("role") != "spouse"]
    kids.sort(key=lambda kid: (kid.get("birth_order") or 99, kid.get("name") or ""))
    if kids and person.get("role") != "spouse":
        parts = [f"{kid.get('order_label') or ''}{kid.get('name') or ''}" for kid in kids]
        lines.append(f"- **子女：** {'、'.join(parts)}  ")
    elif person.get("marital") in ("未婚", "无配偶"):
        lines.append("- **子女：** 无  ")
    if person.get("remark"):
        lines.append(f"- **备注：** {person['remark']}  ")
    lines.append("")
    return lines


def render_tree(index: dict, root_id: str) -> list[str]:
    lines = ["```text"]
    seen: set[str] = set()

    def walk(pid: str, depth: int) -> None:
        person = index.get(pid)
        if not person or person.get("role") == "spouse":
            return
        if pid in seen:
            lines.append("  " * depth + name_mark(person) + "（已见）")
            return
        seen.add(pid)
        spouses = [index[i] for i in person.get("spouse_ids") or [] if i in index]
        suffix = ""
        if spouses:
            suffix = " ＝ " + "、".join(name_mark(item) for item in spouses)
        lines.append("  " * depth + f"第{person.get('generation', '？')}世 {name_mark(person)}{suffix}")
        kids = [index[i] for i in person.get("children_ids") or [] if i in index]
        kids = [kid for kid in kids if kid.get("role") != "spouse"]
        kids.sort(key=lambda kid: (kid.get("birth_order") or 99, kid.get("name") or ""))
        for kid in kids:
            walk(kid["id"], depth + 1)

    if root_id and root_id in index:
        walk(root_id, 0)
    else:
        roots = [
            person
            for person in index.values()
            if person.get("role") != "spouse" and not person.get("father_id") and not person.get("mother_id")
        ]
        roots.sort(key=lambda person: (person.get("generation") or 99, person.get("name") or ""))
        for person in roots:
            walk(person["id"], 0)
    lines += ["```", ""]
    return lines


def build_md(data: dict) -> str:
    meta = data.get("meta") or {}
    people = data.get("people") or []
    index = by_id(people)
    surname = meta.get("surname") or "某"
    title = meta.get("title") or f"{surname}氏家谱"
    root_id = meta.get("root_id") or ""
    root_name = (index.get(root_id) or {}).get("name") or "第一世"
    lines = [
        f"# {title}",
        "",
        "> 本文件由 data/family.json 生成。请改数据源后重新运行构建脚本。",
        "",
        "## 谱头",
        "",
        "| 项目 | 内容 |",
        "| --- | --- |",
        f"| 谱名 | {title} |",
        f"| 姓氏 | {surname} |",
        f"| 支系 | {meta.get('branch_name') or ''} |",
        f"| 收录范围 | {meta.get('scope') or ''} |",
        f"| 编修 | {meta.get('compile_year') or ''} |",
        f"| 祖籍 | {meta.get('ancestral_home') or ''} |",
        f"| 迁徙要略 | {meta.get('migration') or ''} |",
        f"| 后人现居 | {meta.get('residences_summary') or ''} |",
        f"| 堂号／郡望 | {meta.get('hall_name') or '（待补）'} |",
        f"| 字辈 | {meta.get('generation_poem') or '（待补）'} |",
        f"| 图表符号 | {meta.get('symbol_legend') or '＝夫妻；*已离；†已故'} |",
        "",
        "### 修谱缘起",
        "",
        meta.get("preface") or "（待补）",
        "",
        f"### {surname}氏{meta.get('motto_title') or '家训'}",
        "",
        meta.get("family_motto") or "（待补）",
        "",
        "### 祖籍与迁徙 · 考证札记",
        "",
        meta.get("migration_note") or "没有依据的地方写待考，不要补写想象中的祖籍。",
        "",
        "## 凡例",
        "",
        f"一、世次以{root_name}为起算，向下顺延。  ",
        "二、配偶写入 spouse_ids，双方都要写对方。  ",
        "三、同一父母下按出生先后排列。排行男女分序：长子、次子与长女、次女不混成一个序号。独生写「独生」。  ",
        "四、出嫁女、女婿及外姓所出子女从实入谱，不改姓。  ",
        "五、不详写「失考」。没有依据不臆补。  ",
        "六、享年按虚岁：卒年减生年再加一。只在生卒年份都知道时计算。  ",
        "七、阴历日期不加「日」，阳历日期以「日」结尾。  ",
        "八、图表符号：＝ 夫妻；* 已离；† 已故。  ",
        "",
        "## 世系",
        "",
    ]
    lines += render_tree(index, root_id)
    blood = [person for person in people if person.get("role") != "spouse"]
    blood.sort(key=lambda person: (person.get("generation") or 99, person.get("birth_order") or 99, person.get("name") or ""))
    current = None
    for person in blood:
        generation = person.get("generation")
        if generation != current:
            current = generation
            lines += [f"## 第{generation}世", ""]
        lines += render_person(person, index)
    deceased = [person for person in people if person.get("deceased")]
    deceased.sort(key=lambda person: (person.get("generation") or 99, person.get("name") or ""))
    lines += [
        "## 已故名录",
        "",
        "| 姓名 | 世次 | 卒年 | 享年（虚岁） | 葬地 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for person in deceased:
        lines.append(
            "| {name} | {gen} | {death} | {life} | {burial} |".format(
                name=person.get("name") or "",
                gen=person.get("generation") or "",
                death=date_line(person.get("death_lunar", ""), person.get("death_solar", "")),
                life=person.get("lifespan_xu") or "不可考",
                burial=person.get("burial") or "",
            )
        )
    pending = meta.get("pending") or []
    if pending:
        lines += ["", "## 待补", ""]
        for index_no, item in enumerate(pending, 1):
            lines.append(f"{index_no}. {item}  ")
    lines += ["", "*浏览数据见 viewer/family-data.js。正式数据源是 data/family.json。*", ""]
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    root = project_root(argv)
    if "chinese-electronic-genealogy" in root.parts:
        raise SystemExit("拒绝把族谱写进技能目录。请把 --root 指到单独的私有项目。")
    source = root / "data" / "family.json"
    if not source.is_file():
        raise SystemExit(f"找不到 {source}")
    data = load(source)
    people = data.get("people") or []
    validate_refs(people)
    meta = data.get("meta") or {}
    out_name = f"{safe_part(meta.get('surname') or '某')}氏家谱-{safe_part(meta.get('branch_name') or '支系')}-完整版.md"
    markdown = build_md(data)
    (root / out_name).write_text(markdown, encoding="utf-8")
    viewer = root / "viewer"
    viewer.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, viewer / "family.json")
    payload = json.dumps(data, ensure_ascii=False, indent=2)
    (viewer / "family-data.js").write_text(
        "/* 由构建脚本生成，请勿手改 */\n" + f"window.FAMILY_DATA = {payload};\n",
        encoding="utf-8",
    )
    kinship = root / "data" / "kinship.json"
    if kinship.is_file():
        table = json.loads(kinship.read_text(encoding="utf-8-sig"))
        (viewer / "kinship-data.js").write_text(
            "/* 由构建脚本生成，请勿手改 */\n"
            + f"window.KINSHIP_REGION = {json.dumps(table, ensure_ascii=False, indent=2)};\n",
            encoding="utf-8",
        )
    print(f"已生成：{root / out_name}")
    print(f"已同步：{viewer / 'family-data.js'}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(sys.argv))
