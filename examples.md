# 示例

例子里的人只使用空白模板的三个占位名。用户自己的族人只写进他们的私有项目。

## 新建一本家谱

用户：帮我做一本可以离线打开的电子家谱。

1. 新建目录，不要放在本技能文件夹里。
2. 复制 `templates/family.template.json` 为该目录的 `data/family.json`。
3. 复制 `scripts/build.py`、`scripts/validate_family.py` 到该项目，或构建时用 `--root` 指向它。
4. 用用户当场给出的资料改 `meta` 和 `people`。没给的字段留空。
5. 运行 `python scripts/validate_family.py <项目>/data/family.json`。
6. 运行 `python scripts/build.py --root <项目>`。
7. 按 [product.md](product.md) 做阅谱器；已有阅谱器就接上 `window.FAMILY_DATA`。
8. 打开 `viewer/index.html`，看世系是否从「始祖名」连到「二世名」，配偶是否互指。

## 在世系上加一个人

用户：给二世名加一个女儿，谱名用「示例女」，第三世。

改动限于这份数据：

- 新人物 `id` 为 `p-` 加时间戳，`generation` 为 3，`gender` 为 `女`，`order_label` 为「独生女」，`birth_order` 为 1。
- `father_id` 指向 `p-gen2`。母亲不明则 `mother_id` 为 `null`。
- `p-gen2` 的 `children_ids` 加入新 id。
- 生卒、住址用户没说就留空。
- 校验通过后再构建。

## 谱问

用户选「我是谁」为二世名，问：我该怎么称呼始祖名？

回答分成两行：

1. 关系路径：父（若数据如此）。
2. 北方通用：爸爸。

用户问一个谱里没有的人：回答不知道，并把原句记入本机反馈。不补一个虚构人物。

## 分享给家人

用户：做成一个文件，方便手机打开。

按 [product.md](product.md) 打单文件包。提醒用户：这个文件含有全部族人，只私下传送；保存是下载新文件再替换旧文件。不要把该文件复制回技能目录。

## 准备公开发布技能

1. 确认打包范围只有 `chinese-electronic-genealogy` 这一个目录。
2. 运行 `python scripts/privacy_scan.py`。
3. 只有输出「通过」才可以放到开源平台。
4. 私人项目里的 `family.json`、`family-data.js`、文字谱和单文件包不在发布范围内。
