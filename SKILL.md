---
name: chinese-electronic-genealogy
description: >-
  搭建与维护离线中文电子家谱（宗谱阅谱器）：族谱 JSON、线装式阅谱、世系修谱、本地谱问与亲属称谓、文字谱和单文件分享。
  在用户提到家谱、族谱、宗谱、世系、修谱、谱问、GEDCOM、family.json 或电子阅谱时使用。
  只使用用户当场指定的资料和本技能里的空白模板；发布技能或示例时不得写入真实家族的人名、生卒、住址、照片或小传。
---

# 中文电子家谱

按本技能做一本离线电子宗谱：正式数据在私有项目的 `data/family.json`，阅谱器只读构建结果。规格见 [product.md](product.md)，字段见 [schema.md](schema.md)，空白数据见 [templates/family.template.json](templates/family.template.json)。

## 隐私

先分清两处目录。

| 目录 | 可以放什么 |
| --- | --- |
| 用户的私有项目 | 用户这次明确交给你的族谱 |
| 本技能目录 | 只有占位人物：始祖名、始祖配偶、二世名 |

规矩：

1. 不要搜索、打开或合并用户没有指定的 `family.json`、文字谱、采集表、照片、剪报。
2. 不要把私有项目里的人名、日期、住址、小传、照片写进技能、示例、说明或提交信息。
3. 不要把单文件阅谱包、`family-data.js` 或生成的 Markdown 复制回本技能目录。
4. 没有依据的祖籍、迁徙、生卒保持空白或写「待考」，不要编。
5. 用户要求把族谱公开上传时，停止打包数据，说明电子谱默认只留在本机或私人传送。
6. 发布本技能前运行 `python scripts/privacy_scan.py`。未通过就不打包。

## 新建或接着做

用户要新的一本谱时：

1. 在技能目录以外新建项目。
2. 复制 `templates/family.template.json` 为 `data/family.json`。
3. 只把用户这次给出的内容写入 `meta` 和 `people`。
4. `python scripts/validate_family.py <项目>/data/family.json`
5. `python scripts/build.py --root <项目>`
6. 项目里还没有阅谱器时，按 [product.md](product.md) 实现；已经有符合该规格的页面时，接上 `window.FAMILY_DATA`，不要另起一套结构。
7. 打开 `viewer/index.html`，核对根节点、配偶互指、子女回指和世代。

构建脚本若发现 `--root` 指向本技能目录，会直接退出。

## 修改现有的谱

1. 先校验，再改 id 关系。
2. 加子女：新 id 用 `p-` 加时间戳；写入父母 id；父母的 `children_ids` 回指；世代为父母加一；排行男女分序。
3. 加配偶：两边 `spouse_ids` 都写；配偶 `role` 为 `spouse`，不单独占一代。
4. 删除：从所有父母、配偶、子女栏去掉该 id。
5. 再校验、再构建。生成的 Markdown 不要手改。

浏览器里的修改只是草稿。定稿是导出覆盖 `data/family.json` 之后再构建。没有照片的旧草稿不能盖掉已有照片。

## 谱问与称谓

关系只从 id 图推导，称呼再查称谓表。默认表是 [templates/kinship.north.json](templates/kinship.north.json)。答不出就说不知道，并记本机反馈。大模型默认关闭，只允许把口语改写成标准问句，不负责回答事实。细节在 [product.md](product.md)。

## 分享

单文件 HTML 含有整谱，只交给用户私下传送。文件名从 `meta` 来，不写死家族名称。

## 发布这个技能

打包范围只有本目录。步骤和反例见 [examples.md](examples.md)。

```bash
python scripts/privacy_scan.py
```
