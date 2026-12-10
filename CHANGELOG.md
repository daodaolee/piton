# Changelog

本文件面向对外发布与使用方，记录可观察的能力变化、升级说明与版本节点；内部骨架决策见 [decisions.md](decisions.md)。

## [Unreleased]

### Fixed
- 安装器与 Skill 导出器跳过 macOS Finder 生成的 `.DS_Store` 文件。

### Changed
- GitHub 仓库首页改用英文 README，完整中文说明迁至 `README.zh-CN.md`。

## [0.2.0] - 2026-12-10

### Changed
- 项目、标准 Agent Skill 与业务项目工作目录统一正式定名为 **`piton`**（岩钉），替代原有 `harness-sop-kit` / `harness-sop` / `harness/`，彻底消除与市面上 agent harness 概念的歧义；新增手绘风格品牌 Logo（`docs/assets/piton-logo.png`）。

### Added
- 仓库内新增由 `tooling/export_skill.py` 同步的 `skills/piton/` 标准发布目录（纳入 `maintenance/verify.py` 字节级零漂移校验），支持 `npx skills add` 等 Skill 市场一条命令直装。
- `tooling/install.py` 支持 `--upgrade`（及 `--force-upgrade`）与 `piton/.piton-manifest.json` 清单：可安全升级只读规则与模板，绝不覆盖 `status.md`、`tasks/` 及用户手工修改过的只读文件。
- `templates/skill/zh/record-checklist.md` 与 `templates/zh/AGENTS.md` 补强「实现前复用与最小变更阶梯」及「F15/F16 关联调用方与具体反例评审清单」。
- `tooling/export_skill.py` 支持 `--check` 只读防漂移校验；`tooling/test_export_skill.py` 新增派生入口不变量哨兵测试，防双产线摘要漂移。
- `maintenance/verify.py`（一键全量自检、Skill 发布目录零漂移与 `.pyc` / 版本一致性 / 能力条目复核超期提醒）、`maintenance/release.py`（只读构建 Skill 发布包与校验和）、`maintenance/field-notes.md`（实战使用与判定回溯台账）及 `.github/workflows/ci.yml`。

## [0.1.0] - 2026-12-09

### Added
- 四层中文规则基线（L0 宪法 v0.6.0、L1 流程 F1–F22、L2 范式 18 页、L3 14 项能力条目与四档模板）。
- `tooling/install.py`（支持 `--profiles` 按需安装）与 4 套纯标准库记录校验脚本。
- `tooling/export_skill.py` 标准 `agentskills.io` 自包含 Skill 导出能力。
