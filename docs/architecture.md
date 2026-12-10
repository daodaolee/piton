# 架构与双产线说明

本文说明 `piton`（岩钉）如何以**单一源码源**同时承载「自身维护系统」与「两条对外交付产线」。

## 1. 四层内容架构（L0–L3）

- **L0 宪法（`zh/constitution/`）**：跨技术栈的不变原则（M1–M6、C1–C13），仅由人修订，正文由 `maintenance/constitution/build.py` 生成。
- **L1 流程（`zh/flow/`）**：定档（F1–F3）、四档执行（F4–F8）、留痕（F9–F11）、关口与独立评审（F12–F16）、想法沉淀与存量项目接手（F17–F22）。
- **L2 范式（`zh/paradigms/`）**：18 页记录写法与最小示例，共用 `zh/demo/balance-reminder.md` 的「尾款提醒」事实表。
- **L3 落地（`templates/`、`locales/`、`tooling/`、`zh/profiles/`）**：模板、语言配置、安装/导出/记录检查脚本及 14 项通用能力条目。

## 2. 自我维护 vs 对外交付边界

| 维度 | 留在主仓（不对外安装） | 业务项目安装包（`tooling/install.py`） | 标准 Agent Skill 包（`tooling/export_skill.py`） |
|---|---|---|---|
| **目标对象** | 套件维护者与贡献者 | 单个业务代码仓库的 `<项目>/piton/` | 任意支持 `agentskills.io` 规范的 AI Agent 宿主（仓库内同步于 `skills/piton/`） |
| **包含内容** | `maintenance/`（317 条场景、生成器与 4 套校验）、`decisions.md`、`zh/demo/`、`docs/`、`tooling/fixtures/`、`tooling/test_*.py`、`tooling/coverage.md` | 核心 45 文件（L0/L1/L2 + 四档模板 + `status.md` + `locales/zh.json`），能力条目通过 `--profiles` 按需补装 | 完整自包含目录：`SKILL.md`、`scripts/`（安装与检查脚本）、`references/`（L0/L1/L2/能力条目/防坑速查）、`assets/`（模板与 locale） |
| **路径耦合** | 仓库内相对路径 | 项目内 `piton/...` 相对路径 | 零绝对路径，脚本自动识别 `assets/` 与 `references/` 同级布局 |

## 3. 脚本双布局兼容机制

`tooling/install.py` 与 `tooling/record_io.py` 不复制两份代码，而是按运行时所在目录自动切换资源根路径：

- **主仓运行**：读取 `locales/`、`templates/<lang>/`、`<lang>/`；
- **Skill 包内运行**：当 `scripts/` 同级存在 `assets/` 与 `references/` 时，自动切换为 `assets/locales/`、`assets/templates/<lang>/`、`references/`。

因此导出的 Agent Skill 目录可以脱离本仓库独立复制到任意机器或提交发布，所有安装与校验脚本均零依赖运行。
