# 中文电子家谱

离线中文电子宗谱技能：数据格式、阅谱器规格、空白模板和通用脚本。

本仓库**不含**真实家族的人名、生卒、住址、照片或小传。示例人物只有「始祖名」「始祖配偶」「二世名」。

## 安装到 Cursor

```powershell
git clone https://github.com/DaisyChanLee/chinese-electronic-genealogy.git "$env:USERPROFILE\.cursor\skills\chinese-electronic-genealogy"
```

或复制本仓库到项目里的 `.cursor/skills/chinese-electronic-genealogy/`。

智能体说明见 [SKILL.md](SKILL.md)。

## 内容

| 文件 | 作用 |
| --- | --- |
| `SKILL.md` | 技能入口 |
| `product.md` | 阅谱器规格 |
| `schema.md` | `family.json` 字段 |
| `templates/` | 空白谱、北方通用称谓、可选 LLM 配置样例 |
| `scripts/validate_family.py` | 校验关系 |
| `scripts/build.py` | 生成文字谱与离线浏览数据 |
| `scripts/privacy_scan.py` | 开源前隐私扫描 |

## 使用

1. 在本仓库以外新建私有项目。
2. 复制 `templates/family.template.json` 为该项目的 `data/family.json`。
3. 只写入你自己的族谱资料。
4. 运行：

```bash
python scripts/validate_family.py <项目>/data/family.json
python scripts/build.py --root <项目>
```

## 开源前自检

```bash
python scripts/privacy_scan.py
```

不要把私人的 `family.json`、照片、文字谱或单文件阅谱包放进本仓库。

## 许可

MIT。见 [LICENSE](LICENSE)。
