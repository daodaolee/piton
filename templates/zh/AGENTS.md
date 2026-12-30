# 项目协作入口

先读[宪法](piton/constitution/constitution.md)。本文只放路由与速查，规则正文以 `piton/` 下文件为准。

## 项目信息

- 项目名称：<填写项目名>
- 技术栈：<填写语言、框架与核心依赖；若会将根目录打入发布包如微信小程序，须在打包配置中排除 `piton/`，如 `packOptions.ignore`>
- 本地验证：<填写项目单测、构建、门禁命令>

## 四档速查

AI 按风险定档并写一句理由；命中风险类别不得停留在小改动。

| 档位 | 适用 | 人工介入 |
|---|---|---|
| 小改动 | 局部、可独立验证、未命中风险类别 | 不打断，事后审计 |
| 紧急修复 | 线上已有故障且用户明确说紧急 | 修前告知，恢复后立即报告并追补记录 |
| 新功能 | 扩展系统能力或影响超出局部 | 实现前停一次，确认规格增量与行为场景；交付前独立评审 |
| 新项目 | 新建独立产品或系统 | 停三次（档位、意图与边界、关键技术决策）；交付前独立评审 |

## 按阶段阅读

按当前阶段只读对应流程和范式的「必填栏目」与「最小示例」，不整目录通读。

| 阶段 | 读 |
|---|---|
| 已有项目首次接入/评估 | `piton/flow/discovery.md`（F22、F19、F17）；`piton/paradigms/` 下 `project-overview.md`、`user-experience-profile.md`（先对齐目标、审需求合理性与进度，未对齐前不先谈实现） |
| 新想法与需求沉淀 | `piton/flow/discovery.md`（F17–F19）；`piton/paradigms/` 下 `user-experience-profile.md`、`product-requirements.md`、`project-overview.md` |
| 定档与确认 | `piton/flow/tiers.md`、`piton/flow/gates.md`；`tier-rationale-and-reassessment.md`、`confirmation-request-and-response.md`；新项目加 `project-intent-and-boundaries.md`，新功能加 `specification-increment.md`、`behavior-scenarios.md` |
| 技术选型 | `piton/flow/discovery.md`（F20）；新项目加 `piton/flow/lifecycle.md`（F8）；`decision-record.md`；`piton/profiles/` 已装条目（未安装时先查已装 Skill 的 `references/zh/profiles/README.md`，定案后可按需 `--profiles` 补装） |
| 实现 | `piton/flow/lifecycle.md` 本档规则、`piton/flow/discovery.md`（F21）；`small-loop-contract.md`、`task-record.md`、`status-overview.md`、`behavior-scenarios.md` |
| 验证、评审、交付 | `piton/flow/record.md`、`piton/flow/gates.md`；`verification-and-delivery.md`、`review-request.md`、`review-outcome-and-disposition.md` |
| 紧急修复与事故 | `piton/flow/lifecycle.md` 紧急修复部分；`recovery-report-and-incident-tracking.md`、`confirmation-request-and-response.md` |

仅在需要时加读：违反 MUST 读 `piton/paradigms/exception-register.md`；标上游编号或查孤儿项读 `piton/paradigms/identifiers-and-traceability.md`。

## 轻量模式（四杠杆快车道）

日常新功能与重构优先执行四个高信噪比保护点（详见 `piton/README.md`）：(1) 行为/权限/发布前一行人工确认（事后补审用 `已事后豁免`，绝不倒填）；(2) 红绿反例测试 + 真实运行/浏览器实证；(3) 独立上下文/跨模型对抗评审；(4) CI/合并前跑 `--base` 变更门禁防静默跳过。已有 `openspec/` 权威规格时，在 `specification.md` 用 `权威规格` 薄指针直链，零双录。

## 实现与评审铁律（C1 / C6 / C7 / F15）

- **复用优先阶梯**：关口通过后编码，按「能否不加 → 复用项目已有 → 标准库/原生能力 → 已装依赖 → 最小清晰实现」选路，不为几行代码引新依赖或建单用包装层；信任边界校验、防丢数据错误处理、安全与用户要求不得削减。
- **修 Bug 查调用方并清理旧错误样板**：动手前全仓搜查调用方与测试，在共享根因处修净；修完 Bug 或替换旧架构/写法后，核查仓内是否仍残留会被后续 Agent 照抄的旧错误样板或废弃示例，若有则一并清理或明确标注保留例外。
- **复发转硬规则（M1）**：同一类问题出现第 2 次及以上时，评估落成静态规则、Lint、单测或校验脚本，避免仅在 `AGENTS.md` 或文档里叠加口头提醒。
- **独立评审查关联与反例**：F15/F16 评审不止看 diff，须核查签名/返回值变更波及的调用方、残留旧错误样板及复发问题是否应转硬规则，按项目假设负载排查（Bug → 安全/数据完整 → 并发扩展 → 缺测试 → 性能 → 冗余）；无具体触发反例不提问题，每条写清位置、问题、最小修法与不修后果，并列明未检查范围。

## 记录位置

- 任务总览：[piton/status.md](piton/status.md)
- 任务记录：`piton/tasks/<纯数字编号>.md`（模板见 `piton/templates/`）
- 新功能材料：`piton/tasks/<编号>/specification.md`、`scenarios.md`、`confirmations/`
- 新项目材料：`piton/project.md`、`piton/overview.md`、`piton/traceability.md`，三处确认存 `piton/tasks/<编号>/confirmations/` 下的 `tier.md`、`intent.md`、`tech.md`

## 常用检查命令

将 `PITON_SCRIPTS` 设为本机 `piton` 仓库的 `tooling/` 或已安装 Skill 的 `scripts/`。优先使用统一入口 `piton.py`（`new-task` / `review-bundle` / `check`），也可按需单跑四支检查脚本：

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B "$PITON_SCRIPTS/piton.py" check . --base main
python3 -B "$PITON_SCRIPTS/check_small_change.py" .
python3 -B "$PITON_SCRIPTS/check_feature_records.py" .
python3 -B "$PITON_SCRIPTS/check_hotfix_records.py" .
python3 -B "$PITON_SCRIPTS/check_discovery_records.py" .
```
