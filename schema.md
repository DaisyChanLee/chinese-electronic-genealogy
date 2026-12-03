# 族谱 JSON

正式数据源是私有项目里的 `data/family.json`。空白起点用 [templates/family.template.json](templates/family.template.json)。人物用 `id` 互指，不要靠姓名连线。

## meta

| 字段 | 要求 |
| --- | --- |
| `title` | 谱名，阅谱器封面和页眉读这里 |
| `surname` | 姓，一个或几个字 |
| `branch_name` | 支系名 |
| `volume_name` | `宗谱` 或 `家谱` |
| `compile_year` | 编修年份 |
| `compile_ganzhi` | 封面用的干支农历，不含私密事件 |
| `compile_solar` | 封面用的公历 |
| `scope` | 从第几世记到第几世 |
| `compiler` | 修谱人 |
| `requested_by` | 倡修或嘱托 |
| `ancestral_home` | 祖籍。没有谱据、碑刻或文书就写待考 |
| `migration` | 迁徙要略，可空 |
| `migration_note` | 考证札记。写明依据，不把推测写成定论 |
| `residences_summary` | 后人现居的概括，可空 |
| `hall_name` | 堂号或郡望，可空 |
| `generation_poem` | 字辈，可空 |
| `motto_title` | `家训` 或 `祖训` |
| `family_motto` | 家训正文 |
| `preface` | 修谱缘起 |
| `symbol_legend` | 默认「＝夫妻；*已离；†已故」 |
| `root_id` | 世系图起点，必须是某个 `people.id` |
| `notes` | 给修谱人的说明 |
| `pending` | 待补条目，字符串数组 |
| `privacy_notes` | 哪些内容不能外发 |
| `feedback` | 谱问没答上的问题，只留在本机 |

## people

必填：

| 字段 | 要求 |
| --- | --- |
| `id` | 全谱唯一。用 `p-` 加字母数字，不要用姓名拼音当公开链接 |
| `name` | 谱名 |
| `generation` | 整数，第一世为 `1`。子女通常是父母世代加一 |
| `gender` | `男` 或 `女` |
| `father_id` | 没有则 `null` |
| `mother_id` | 没有则 `null` |
| `spouse_ids` | 数组。双方都写入对方 |
| `children_ids` | 数组。父母两边都可以挂同一子女 |

常用可选：

| 字段 | 要求 |
| --- | --- |
| `role` | 配偶写 `spouse`。本支子女省略 |
| `deceased` | 仅已故为 `true` |
| `divorced` | 已离婚为 `true` |
| `divorced_spouse_ids` | 已解除的配偶 id |
| `birth_lunar` / `death_lunar` | 阴历，不加「日」，如「三月十九」 |
| `birth_solar` / `death_solar` | 阳历，以「日」结尾，如「五月八日」 |
| `lifespan_xu` | 虚岁字符串。只在生卒年份都清楚时填写：卒年减生年再加一 |
| `birthplace` / `burial` / `residence` / `migration` | 可空。不详写空字符串，不编地址 |
| `branch` | 房支。从数据里收集，不要在程序里写死房名 |
| `order_label` | 如「长子」「次女」「独生子」「配」 |
| `birth_order` | 同一父母下的出生序号，从 1 起 |
| `marital` | 如「未婚」「无配偶」 |
| `remark` | 短注 |
| `bio` | 小传。阅读页不展示，只在修谱时编辑 |
| `photos` | 图片数据数组。阅读页不展示 |
| `photo_default` | 默认照片的同一段数据，可空 |
| `privacy_share` | 固定 `none`，表示不进入外发文本 |

排行规则：同一父母之下，儿子单独数长子、次子，女儿单独数长女、次女，不把男女混成一个序号。独生子女写「独生」。

## 关系怎么写才不断代

1. 子女的 `father_id`、`mother_id` 指向父母。
2. 父母的 `children_ids` 都包含该子女。
3. 配偶两边的 `spouse_ids` 互相包含。
4. 导入只检查有没有 `people` 时，断链不会自动修好。写入后必须跑 `scripts/validate_family.py`。

## 称谓表

[templates/kinship.north.json](templates/kinship.north.json) 的结构：

```json
{
  "id": "north",
  "name": "北方通用",
  "note": "给修谱人看的说明",
  "terms": { "父之兄": "伯伯" }
}
```

`terms` 的键是关系路径，不是人名。用户自己的地方叫法放在私有项目的 `data/kinship.json`，不要抄进技能。

## 可选的问句改写配置

[templates/llm-config.example.json](templates/llm-config.example.json) 复制为私有项目里的配置后再填写。`enabled` 默认 `false`，`apiKey` 保持空字符串。不要把填过密钥的文件提交或打进技能包。

## GEDCOM 对照

用户拿出 GEDCOM 时，只映射这些记录：

| GEDCOM | family.json |
| --- | --- |
| `INDI` | 一条 person，新生成 `id` |
| `NAME` | `name` |
| `SEX` M/F | `男` / `女` |
| `BIRT` / `DEAT` | 能分清阴阳历再写入对应字段，否则放进 `remark` 并列入 `pending` |
| `FAM` 的 `HUSB` 与 `WIFE` | 双方 `spouse_ids` |
| `FAM` 的 `CHIL` | 父母的 `children_ids`，子女的 `father_id` / `mother_id` |
| `DEAT` 存在 | `deceased: true` |

不导入通讯录式的电话、电子邮箱和居住门牌。导入后照样跑校验。
