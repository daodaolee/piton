---
name: piton-zh
description: >-
  Guides AI-assisted software delivery with piton (L0-L3): evaluates existing
  projects' objectives and requirement reasonableness before coding (F22),
  refines new ideas into PRDs (F17-F20), installs curated piton/ templates,
  enforces risk-based tiering and confirmation gates, runs clean-context
  independent reviews, and validates records with bundled scripts.
  Use when the user asks to apply piton, evaluate an existing project or
  requirements before implementation, initialize piton/, or run a task through
  L0-L3 SOP gates（评估已有项目需求、用 piton / 岩钉 / SOP 跑需求/新功能/新项目、接入 piton）.
license: MIT
compatibility: Requires Python 3 (standard library only) and git.
metadata:
  author: daodaolee
  version: "0.3.0"
---

# piton-zh

本 Skill 打包自 `piton`（岩钉，L0–L3），自带规则参考、四档模板与纯标准库校验脚本。不复述宪法与流程全文，按当前阶段只读对应参考文件。

## 1. 入口三向分流（先判起点，不跳过对齐）

开始任何任务前，先读 [宪法](references/constitution/constitution.md)（仅约 116 行），再按项目起点选择唯一入口：

1. **已有项目首次接手 / 评估** → 先读 [flow/discovery.md](references/flow/discovery.md) 的 **F22、F19、F17**：
   - 只读查看用户可见界面与核心路径，盘点真实进度（不先挑代码风格或提重构）；
   - 与负责人对齐 **Objective**（为什么要做、给谁用、发布形态、当前阶段可观察成功标准）；
   - 对照 Objective 评审现有需求合理性（指出空壳功能、用户冲突、闭环断裂、未验证生死假设）；
   - 汇总到一屏 F19 总览并附明确推荐项请负责人拍板；**目标与需求未对齐前不动业务代码**。
2. **新想法从零开始** → 读 [flow/discovery.md](references/flow/discovery.md) 的 **F17–F20**，依次完成经验识别、PRD、项目总览、选型核对与新项目三处确认（[flow/lifecycle.md](references/flow/lifecycle.md) F8）。
3. **已接入项目日常任务** → 先读目标项目根目录 `AGENTS.md` 与 `piton/status.md`，再按 [flow/tiers.md](references/flow/tiers.md)（F1–F2）风险定档。

## 2. 执行清单（可复制到任务跟踪）

```text
SOP Progress:
- [ ] Step 1: 完成入口分流（已有项目先 F22 对齐目标；新想法 F17-F19；日常 F1-F2 定档）
- [ ] Step 2: 动代码前确认版本基线（C8）与打包排除配置，按需安装 piton/
- [ ] Step 3: 过关口确认（新功能 F7 停一次；新项目 F8 停三次；F12/F13 留人工答复）
- [ ] Step 4: 改前复现/测试（C4）→ 按复用阶梯做最小范围实现（C1/C6/C7，修 Bug 先查调用方）→ 运行验证命令
- [ ] Step 5: 新功能/新项目派独立干净上下文只读评审（F15/F16，查关联调用方、按假设负载以具体反例定级）并复核阻塞项
- [ ] Step 6: 运行 scripts/check_*.py 全部通过（EXIT 0）并确认无 __pycache__
```

## 3. 安装与项目接入（使用本 Skill 自带脚本）

动业务代码前先确认两点：① 项目已有 `git` 基线或备份（C8）；② 若项目会将根目录打进发布包（如微信小程序），先按官方文档配置排除 `piton/`、`AGENTS.md`、`tests/`（如 `project.config.json` 的 `packOptions.ignore`）。

在本 Skill 目录执行自带安装器（幂等，自动跳过已有文件）：

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B scripts/install.py --lang zh <项目目录>
# 选型定案后按需补装命中能力条目（默认 none，不拷贝无关技术栈）：
python3 -B scripts/install.py --lang zh --profiles react,nodejs <项目目录>
# 尚未选型需离线全量查阅时：
python3 -B scripts/install.py --lang zh --profiles all <项目目录>
# 套件升级后安全同步只读规则与模板（绝不覆盖 status.md 及本地已改文件）：
python3 -B scripts/install.py --lang zh --upgrade <项目目录>
```

安装完成后，将 `<项目目录>/piton/templates/AGENTS.md` 复制到项目根目录；若项目已有根目录 `AGENTS.md`，将指引合并进去并保留原内容。

## 4. 验证反馈闭环（修改记录后必跑）

每次关口变更或交付前，执行对应校验脚本并循环修复直至退出码为 `0`：

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B scripts/check_small_change.py <项目目录>
python3 -B scripts/check_feature_records.py <项目目录>
python3 -B scripts/check_hotfix_records.py <项目目录>
python3 -B scripts/check_discovery_records.py <项目目录>
# 核对选型（F20）或新增对象决策（C1）时追加：
#   --selection <决策相对路径> --decision <对象名> <决策相对路径>
```

1. 校验失败时，按报错逐项修正记录或补齐缺失证据（不为过检放水或编造输出）。
2. 重新运行上述命令，确认全部通过且项目内无 `__pycache__` / `.pyc` 残留。

## 5. 按需参考（一层深度渐进披露）

- **核心规则**：[宪法（L0）](references/constitution/constitution.md)、[想法与存量接手（F17–F22）](references/flow/discovery.md)、[定档与风险（F1–F3）](references/flow/tiers.md)、[四档流程（F4–F8）](references/flow/lifecycle.md)、[留痕（F9–F11）](references/flow/record.md)、[关口与评审（F12–F16）](references/flow/gates.md)
- **技术选型能力索引**：[能力条目索引](references/profiles/README.md)（按 C5 选型时须核对官方原文）
- **记录格式防坑与独立评审清单**：[记录与评审速查](references/record-checklist.md)（含实现前复用阶梯、关联调用方与具体反例评审清单及 18 页范式直链）

## 6. 示例

- **示例 A（评估已有项目）**：用户说「用 piton 评估 `./my-app`」→ 只读页面与核心路径，按 F22 汇报当前进度与需求合理性问题，提出 3 个对齐 Objective 的聚焦问题并附推荐项，获确认后再谈接入 `piton/` 与实现。
- **示例 B（新功能交付）**：用户确认 `specification.md` v1 与 `scenarios.md` v1 后 → 记入人工答复 → 写改前失败测试 → 最小改动实现并跑通测试 → 锁定特性分支提交 SHA 派独立干净上下文评审（遵循宿主或用户指定的评审模型，排除草案与自评）→ 修复阻塞项并复核通过 → 跑通 `scripts/check_feature_records.py` 与 `scripts/check_discovery_records.py` 收尾。
