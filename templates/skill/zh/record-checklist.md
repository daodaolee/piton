# 记录格式防坑与独立评审速查

本参考文件归集 L2 范式直链、记录脚本高频格式注意点与 F15/F16 独立评审清单，按需查阅。

## 1. 记录脚本格式防坑

- **HTML 锚点须独立成行**：在 `prd.md`、`confirmations/*.md`、`traceability.md` 中，`<a id="S1"></a>` 必须单独占一行写在 `- S1 ...` 上方，勿行内混写为 `- <a id="S1"></a>S1`。
- **表格型行为场景的追溯定位**：`scenarios.md` 使用 Markdown 表格时，在 `piton/traceability.md` 增设 `## 行为场景索引`（使用独立锚点行 + `- S1 ... [行为场景](tasks/<n>/scenarios.md)`），矩阵表内链接指向 `[S1](#S1)`。
- **无待决定项时的写法**：`overview.md` 和任务记录无待确认项时纯写 `待决定项 = 无`，不要在括号内附已确认链接，避免被解析为未决关口。
- **小改动交付收尾**：标为 `已交付` 时须填写 `完成标准`、`交付说明` 及 `已验证` 里的 `命令` 与 `输出`；`已知问题` 每条须带 `处理状态`（`仍有影响` / `已撤回` / `待处理`）。
- **无未决项的已验证栏**：处于 `待确认` 尚未运行验证时，`已验证` 写 `- 无`。

## 2. 实现前复用与最小变更阶梯（关口通过后编码阶段）

关口确认后进入代码实现时，按 C1/C6/C7 先排查已有上下文并停在第一级能完整解决问题的方案：

1. **能否不加**：删掉未要求的功能、配置项、包装层与「以后可能用」的扩展点。
2. **复用项目已有**：优先复用代码库已有的 helper、组件、服务与目录约定。
3. **标准库或原生能力**：项目无既有组件时，用语言标准库或平台原生能力（已有项目组件优先于原生控件）。
4. **已装依赖**：复用已有依赖；不为几行代码新增依赖（C1）。
5. **最小清晰实现**：写出最小可维护改动，并对非平凡逻辑（分支、解析、金额、权限、安全、新脚本）补最小可运行测试（C4）。

- **修 Bug 先查调用方**：改动前全仓搜索目标函数的所有调用方、测试与配置，优先在共享根因处一次修净，不只在单一调用点打补丁。
- **不可削减底线**：任何精简都不得削减信任边界校验、防丢数据的错误处理、安全控制、可访问性及用户明确要求（M2/C11）。

## 3. 独立评审操作清单（F15 / F16）

新功能与新项目交付前必须执行独立评审：

1. **锁定版本**：在特性分支提交代码改动，取得明确提交 SHA 作为 `改动版本标识`。
2. **纯净输入**：仅向独立评审员提供任务目标、已确认的 `specification.md` / `prd.md`、`scenarios.md`、改动 SHA、预期负载与可重跑验证命令；**排除已推翻草案与实现者自评**。
3. **干净上下文与查错方法**：在新会话/独立子 agent 中只读执行评审（不修改业务代码，遵循宿主或用户指定的评审模型）：
   - **不止看 diff**：凡改动函数签名、返回值、数据结构或状态流，须全仓搜查所有调用方、测试与配置，确认未伤及 diff 外代码。
   - **按假设负载评审**：先确认项目预期负载（单人工具 vs 多用户并发），据此按优先级排查：逻辑 Bug 与边界（空/零/末项/时区/精度）→ 安全与数据完整（注入、信任边界校验、吞异常、写序/事务）→ 并发与扩展（竞态、N+1、无界增长、共享状态）→ 关键逻辑缺失败复现测试 → 明显性能瓶颈 → 冗余与过早抽象（死代码、重复 helper、本可用已有/标准库替代的封装）。
   - **无具体反例不提问题**：每条问题必须给出可触发的输入或场景，不提个人风格偏好或泛泛担忧；按全局 `P1/P2...` 编号写清四要素（位置与作用 / 具体问题 / 最小修法 / 不修后果），末尾标明「未检查范围」。
4. **逐项处置与复核**：将阻塞问题按 `P1/P2...` 存档（保留原复现），逐项修复并补回归测试、提交新 SHA，送回独立评审复核通过后，再将任务与评审结论标为 `已交付`。

## 4. L2 范式页直链（按阶段选读）

- 想法与目标：[用户经验判断](paradigms/user-experience-profile.md)、[产品需求文档](paradigms/product-requirements.md)、[项目总览](paradigms/project-overview.md)、[项目意图与边界](paradigms/project-intent-and-boundaries.md)
- 定档与确认：[档位理由与重判](paradigms/tier-rationale-and-reassessment.md)、[确认请求与答复](paradigms/confirmation-request-and-response.md)、[规格增量](paradigms/specification-increment.md)、[行为场景](paradigms/behavior-scenarios.md)
- 选型与实现：[决策记录](paradigms/decision-record.md)、[小闭环与主线契约](paradigms/small-loop-contract.md)、[任务记录](paradigms/task-record.md)、[状态总览](paradigms/status-overview.md)
- 评审与交付：[验证记录与交付说明](paradigms/verification-and-delivery.md)、[送审请求](paradigms/review-request.md)、[评审结论与问题处置](paradigms/review-outcome-and-disposition.md)
- 事故与特殊：[恢复报告与事故跟踪](paradigms/recovery-report-and-incident-tracking.md)、[例外登记](paradigms/exception-register.md)、[编号与追溯](paradigms/identifiers-and-traceability.md)
