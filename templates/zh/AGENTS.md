# 项目协作入口

先读[宪法](harness/constitution/constitution.md)。本文只放路由与速查，规则正文以 `harness/` 下文件为准。

## 项目信息

- 项目名称：<填写项目名>
- 技术栈：<填写语言、框架与核心依赖；若会将根目录打入发布包如微信小程序，须在打包配置中排除 `harness/`，如 `packOptions.ignore`>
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
| 已有项目首次接入/评估 | `harness/flow/discovery.md`（F22、F19、F17）；`harness/paradigms/` 下 `project-overview.md`、`user-experience-profile.md`（先对齐目标、审需求合理性与进度，未对齐前不先谈实现） |
| 新想法与需求沉淀 | `harness/flow/discovery.md`（F17–F19）；`harness/paradigms/` 下 `user-experience-profile.md`、`product-requirements.md`、`project-overview.md` |
| 定档与确认 | `harness/flow/tiers.md`、`harness/flow/gates.md`；`tier-rationale-and-reassessment.md`、`confirmation-request-and-response.md`；新项目加 `project-intent-and-boundaries.md`，新功能加 `specification-increment.md`、`behavior-scenarios.md` |
| 技术选型 | `harness/flow/discovery.md`（F20）；新项目加 `harness/flow/lifecycle.md`（F8）；`decision-record.md`；`harness/profiles/` 已装条目（未安装时先查套件仓 `zh/profiles/README.md`，定案后可按需 `--profiles` 补装） |
| 实现 | `harness/flow/lifecycle.md` 本档规则、`harness/flow/discovery.md`（F21）；`small-loop-contract.md`、`task-record.md`、`status-overview.md`、`behavior-scenarios.md` |
| 验证、评审、交付 | `harness/flow/record.md`、`harness/flow/gates.md`；`verification-and-delivery.md`、`review-request.md`、`review-outcome-and-disposition.md` |
| 紧急修复与事故 | `harness/flow/lifecycle.md` 紧急修复部分；`recovery-report-and-incident-tracking.md`、`confirmation-request-and-response.md` |

仅在需要时加读：违反 MUST 读 `harness/paradigms/exception-register.md`；标上游编号或查孤儿项读 `harness/paradigms/identifiers-and-traceability.md`。

## 记录位置

- 任务总览：[harness/status.md](harness/status.md)
- 任务记录：`harness/tasks/<纯数字编号>.md`（模板见 `harness/templates/`）
- 新功能材料：`harness/tasks/<编号>/specification.md`、`scenarios.md`、`confirmations/`
- 新项目材料：`harness/project.md`、`harness/overview.md`、`harness/traceability.md`，三处确认存 `harness/tasks/<编号>/confirmations/` 下的 `tier.md`、`intent.md`、`tech.md`

## 常用检查命令

在项目根目录运行（将 `KIT` 设为本机 `harness-sop-kit` 路径）：

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B "$KIT/tooling/check_small_change.py" .
python3 -B "$KIT/tooling/check_feature_records.py" .
python3 -B "$KIT/tooling/check_hotfix_records.py" .
python3 -B "$KIT/tooling/check_discovery_records.py" .
```
