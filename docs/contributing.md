# 维护与交付规范

本文规定如何修订 `harness-sop-kit` 各层内容、验证改动以及导出对外交付的 Agent Skill 产物。

## 1. 修订原则与顺序

1. **L0 宪法**：AI 不得自行修改宪法规则或场景。发现问题先向负责人提议，获批后再改 `maintenance/constitution/` 源文件并运行 `python3 -B maintenance/constitution/build.py` 重新生成 `zh/constitution/constitution.md`。
2. **L1 流程 / L2 范式**：先在 `maintenance/flow/scenarios.md` 或 `maintenance/paradigms/scenarios.md` 补充支撑场景并更新追溯/页清单，再修改 `zh/flow/` 或 `zh/paradigms/` 正文。
3. **L3 能力条目（`zh/profiles/`）**：正文不写版本号；事实须先查官方原文（C5），更新「最后核对」日期并保持单文件不超过 30 行。
4. **L3 脚本与模板**：保持纯 Python 标准库零外部依赖；不放水任何校验规则或测试夹具；改动 `tooling/install.py` 或 `tooling/record_io.py` 时须确保主仓与 Skill 导出包双布局均通过测试。
5. **决策日志（`decisions.md`）**：骨架或重要约定变更时，仅在表尾追加新行（`D<n>`）并写明理由与推翻关系，绝不修改旧行。

## 2. 本地校验清单（合入前必跑）

在仓库根目录执行（全程禁止写入 `.pyc`）：

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B maintenance/constitution/build.py --check
python3 -B maintenance/flow/check.py
python3 -B maintenance/paradigms/check.py
python3 -B maintenance/profiles/check.py
python3 -B maintenance/profiles/test_check.py
python3 -B -m unittest discover -s tooling -p 'test_*.py'
find . -name '__pycache__' -o -name '*.pyc'
```

全部命令退出码为 `0` 且最后一条输出为空，才可提交与合并。

## 3. 导出与更新标准 Agent Skill

本仓与对外 Skill 共享同一源码源，改动规则、模板或脚本后，用导出脚本刷新目标 Skill 目录：

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B tooling/export_skill.py --lang zh ~/.agents/skills/harness-sop --force
```

导出产物符合 `agentskills.io/specification`（含 `SKILL.md`、`scripts/`、`references/`、`assets/`），并由 `tooling/test_export_skill.py` 自动校验元数据、相对链接完整性、零硬编码绝对路径以及脱离主仓后的独立安装与检查能力。

## 4. 多语言扩展约定（预留）

中文（`zh/`）为唯一源语言。`maintenance/` 仅校验中文源，`decisions.md` 保持根目录单份中文不翻，未来启动 `en/` 时通过 `templates/en/`、`locales/en.json`、`zh/` 平行目录与独立防漂移校验器扩展。
