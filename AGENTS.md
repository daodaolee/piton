# harness-sop-kit 维护入口

本仓库是 `harness-sop-kit`（L0–L3）的**唯一源码源**：一方面承载自身的四层规则、场景库与校验维护体系，一方面对外输出业务项目安装包（`tooling/install.py`）与标准 Agent Skill 产物（`tooling/export_skill.py`）。

修改本仓库前先读[宪法](zh/constitution/constitution.md)（仅人可修订）与[架构说明](docs/architecture.md)、[维护指南](docs/contributing.md)。

## 目录职责速查

| 路径 | 职责 | 是否随对外产物分发 |
|---|---|---|
| `zh/` | L0 宪法、L1 流程（F1–F22）、L2 范式（18 页）、L3 能力条目（14 项）与示例事实表 | 除 `zh/demo/` 外均分发 |
| `templates/zh/` | 业务项目入口、状态总览与四档模板 | 是 |
| `templates/skill/zh/` | 标准 Agent Skill 模板（`SKILL.md`、`record-checklist.md`） | 仅随 `export_skill.py` 分发 |
| `locales/` | 栏目、状态枚举与检查标记的多语言配置 | 是 |
| `tooling/` | 安装器、Skill 导出器、记录检查脚本、覆盖表与测试夹具 | 仅运行脚本随 Skill 分发 |
| `maintenance/` | 四层源码、场景库、宪法生成器与自检脚本 | 否（仅主仓自维护） |
| `docs/`、`decisions.md` | 维护架构、贡献规范与演进决策日志（D1 起只追加不改旧） | 否（仅主仓自维护） |

## 维护红线

1. **不动宪法与旧决策**：不自行修改 L0 宪法规则或场景；不修改 `decisions.md` 已有行，新增决策先经负责人确认文字再顺延编号追加。
2. **不加第五层、不放水校验**：保持 L0–L3 四层架构；不为了过检削弱 `maintenance/` 或 `tooling/` 检查脚本与夹具。
3. **能力条目守 C5**：`zh/profiles/` 正文不写版本号，官方事实必须先核对官方文档原文再写。
4. **改规则先写场景**：修改 L1 流程或 L2 范式前，先在 `maintenance/` 对应层的 `scenarios.md` 补场景，再改正文与追溯表。
5. **仓库与字节码纪律**：有改动开新分支、显式路径 `git add`，不擅自 `git push`、`git reset --hard`、`git clean`；所有 Python 命令加 `export PYTHONDONTWRITEBYTECODE=1` 与 `python3 -B`，结束后确认无 `__pycache__` 或 `.pyc`。

## 必跑基线校验（纯 Python 标准库）

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B maintenance/constitution/build.py --check
python3 -B maintenance/flow/check.py
python3 -B maintenance/paradigms/check.py
python3 -B maintenance/profiles/check.py
python3 -B maintenance/profiles/test_check.py
python3 -B -m unittest discover -s tooling -p 'test_*.py'
```

## 导出标准 Agent Skill 产物

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B tooling/export_skill.py --lang zh <输出目录> [--force]
```
