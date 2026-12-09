# 记录格式防坑与独立评审速查

本参考文件归集 L2 范式直链、记录脚本高频格式注意点与 F15/F16 独立评审清单，按需查阅。

## 1. 记录脚本格式防坑

- **HTML 锚点须独立成行**：在 `prd.md`、`confirmations/*.md`、`traceability.md` 中，`<a id="S1"></a>` 必须单独占一行写在 `- S1 ...` 上方，勿行内混写为 `- <a id="S1"></a>S1`。
- **表格型行为场景的追溯定位**：`scenarios.md` 使用 Markdown 表格时，在 `harness/traceability.md` 增设 `## 行为场景索引`（使用独立锚点行 + `- S1 ... [行为场景](tasks/<n>/scenarios.md)`），矩阵表内链接指向 `[S1](#S1)`。
- **无待决定项时的写法**：`overview.md` 和任务记录无待确认项时纯写 `待决定项 = 无`，不要在括号内附已确认链接，避免被解析为未决关口。
- **小改动交付收尾**：标为 `已交付` 时须填写 `完成标准`、`交付说明` 及 `已验证` 里的 `命令` 与 `输出`；`已知问题` 每条须带 `处理状态`（`仍有影响` / `已撤回` / `待处理`）。
- **无未决项的已验证栏**：处于 `待确认` 尚未运行验证时，`已验证` 写 `- 无`。

## 2. 独立评审操作清单（F15 / F16）

新功能与新项目交付前必须执行独立评审：

1. **锁定版本**：在特性分支提交代码改动，取得明确提交 SHA 作为 `改动版本标识`。
2. **纯净输入**：仅向独立评审员提供任务目标、已确认的 `specification.md` / `prd.md`、`scenarios.md`、改动 SHA 与可重跑验证命令；**排除已推翻草案与实现者自评**。
3. **干净上下文与模型选择**：在新会话/独立子 agent 中只读执行评审（不修改业务代码），遵循宿主或用户指定的评审模型。
4. **逐项处置与复核**：将阻塞问题按 `P1/P2...` 存档（保留原复现），逐项修复并补回归测试、提交新 SHA，送回独立评审复核通过后，再将任务与评审结论标为 `已交付`。

## 3. L2 范式页直链（按阶段选读）

- 想法与目标：[用户经验判断](paradigms/user-experience-profile.md)、[产品需求文档](paradigms/product-requirements.md)、[项目总览](paradigms/project-overview.md)、[项目意图与边界](paradigms/project-intent-and-boundaries.md)
- 定档与确认：[档位理由与重判](paradigms/tier-rationale-and-reassessment.md)、[确认请求与答复](paradigms/confirmation-request-and-response.md)、[规格增量](paradigms/specification-increment.md)、[行为场景](paradigms/behavior-scenarios.md)
- 选型与实现：[决策记录](paradigms/decision-record.md)、[小闭环与主线契约](paradigms/small-loop-contract.md)、[任务记录](paradigms/task-record.md)、[状态总览](paradigms/status-overview.md)
- 评审与交付：[验证记录与交付说明](paradigms/verification-and-delivery.md)、[送审请求](paradigms/review-request.md)、[评审结论与问题处置](paradigms/review-outcome-and-disposition.md)
- 事故与特殊：[恢复报告与事故跟踪](paradigms/recovery-report-and-incident-tracking.md)、[例外登记](paradigms/exception-register.md)、[编号与追溯](paradigms/identifiers-and-traceability.md)
