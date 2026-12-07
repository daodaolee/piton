# harness-sop-kit

这套规则帮一个人借助 AI 把想法整理成需求，再开发和交付。没有产品或开发经验也能用，AI 会调整问法，项目决定始终由你做出。

> **状态：v0.x 预发布。** L1 流程 v0.2 和 L2 范式 v0.2 已通过仓库校验并获批，其中 F17 到 F21 和 L2 尚未由真实 AI 试跑。落地层已完成小改动档的 E0、E1，尚未在真实项目试跑。详见[项目状态](#项目状态)。

## 它能帮你做什么

| 阶段 | 你做什么 | AI 做什么 | 你得到什么 |
|---|---|---|---|
| 想法 | 说你想做什么 | 按你的产品和开发经验提问 | 按你的经验调整的问法，判断可随时更正 |
| 沉淀需求 | 回答几个聚焦的问题 | 整理成需求文档：问题与证据、使用者、排除项、成功标准、带编号的需求和验收场景 | 一份你确认过、可交给 AI 或别人开发的需求文档 |
| 查看进展 | 核对目标和待决定项 | 更新「我要什么、我缺什么、怎么办」及缺口的补法和代价 | 一屏项目总览 |
| 选技术 | 说出你会什么 | 按首版体量、维护成本和你的技能选型，并对照「不做或用现有」 | 一份你看得懂、自己维护得了的选型记录 |
| 开发 | 确认关键决定，可授权自主推进 | 按小目标分段实现并验证，遇到不可逆操作或范围变化时停下问你 | 验证命令和关键输出 |
| 交付 | 确认交付 | 新功能和新项目由另一个不参与实现的 AI 独立评审，问题逐项处置 | 一份有证据的交付说明 |
| 出事故 | 明确是否紧急，必要时确认处置范围 | 紧急修复先告知，恢复后立即报告并追补证据 | 事故记录 |

## 一个完整的例子：尾款提醒

小林是独立摄影师，没写过代码。她的烦恼是客户常拖尾款，每次都要手动催。她的想法只有一句：「我想让到期没付尾款的客户自动收到提醒。」

| 阶段 | 发生了什么 | 看哪一页 |
|---|---|---|
| 想法 | 小林想自动催尾款，AI 用日常语言逐项询问 | [用户经验判断](paradigms/user-experience-profile.md) |
| 需求 | 近三个月结清的 6 单里有 4 单尾款逾期超过 7 天，小林选定到期前一天发邮件提醒 | [产品需求文档](paradigms/product-requirements.md) |
| 首版评审 | 首版只生成提醒文本，评审发现邮箱栏只有空格时未跳过，修正后复核 | [评审结论与问题处置](paradigms/review-outcome-and-disposition.md) |
| 事故 | 小林手动重跑脚本，三位客户收到两封相同提醒，随后暂停发送并补查日志 | [恢复报告与事故跟踪](paradigms/recovery-report-and-incident-tracking.md) |
| 二期 | 增加分期尾款提醒，小林中途提出给自己也发一份，新增范围需确认 | [规格增量](paradigms/specification-increment.md) |

各范式页共用[尾款提醒的事实表和时间线](demo/balance-reminder.md)。

## 设计思路：道、法、术、器

| 层 | 用途 | 文件 |
|---|---|---|
| L0 宪法（道） | 适用于需求和开发的约定，由人修订 | [`constitution/constitution.md`](constitution/constitution.md) |
| L1 流程（法） | 规定各档的步骤、确认和收尾 | [`flow/`](flow/) 5 个文件，F1 到 F21 |
| L2 范式（术） | 给出各环节的记录写法和示例 | [`paradigms/`](paradigms/) 18 页 |
| L3 落地（器） | 项目所用的模板、检查脚本和技术栈配置 | — |

AI 按风险定档并写一句理由。新项目的档位由你确认。

| 档位 | 适用 | 你在哪里介入 |
|---|---|---|
| 小改动 | 局部、可独立验证、没碰风险类别 | 不打断，事后审计 |
| 紧急修复 | 线上已有故障，且你明确说紧急 | 修之前告知，修完立即报告 |
| 新功能 | 需要扩展系统能力或影响超出局部 | 实现前停一次，确认规格和验收场景 |
| 新项目 | 新建独立产品或系统 | 停三次：档位、意图与边界、关键技术决策 |

规则里的检查标记：`[脚本]` 由工具检查，`[评审]` 由未参与实现的 AI 在新上下文检查，`[人]` 由你核对。检查手段不存在时，记「该检查缺席」。

## 怎么用

目前可手动放进项目。

1. 把 `constitution/constitution.md`、`flow/` 下的 5 个 `.md` 文件和 `paradigms/` 下的 18 页复制到你的项目，例如 `harness/`。**不要复制任何 `maintenance/` 目录**，文件里指向它的链接和页尾的「场景 N」复制后都无处可查，可以忽略。
2. 在你项目的 AI 入口文件里写：先读宪法，再按下面「给 AI」一节的阶段表选读。
3. 记录建议放 `harness/status.md`（总览）和 `harness/tasks/<编号>.md`（任务记录），编号为纯数字。范式页里的 `<记录位置>` 只是示例占位，写自己的记录时换成这些相对路径。

## 给 AI：读什么，不读什么

先读宪法，再按当前阶段选读。范式页先看「必填栏目」和「最小示例」。只读当前阶段的材料，跳过 `maintenance/` 和 `decisions.md`。

| 阶段 | 读 |
|---|---|
| 用户只有想法，开始沟通 | `flow/discovery.md`；`paradigms/` 下的 `user-experience-profile`、`product-requirements`、`project-overview` |
| 定档与确认 | `flow/tiers.md`、`flow/gates.md`；`tier-rationale-and-reassessment`、`confirmation-request-and-response`；新项目加 `project-intent-and-boundaries`，新功能加 `specification-increment`、`behavior-scenarios` |
| 选型 | `flow/discovery.md` 的 F20；新项目再加 `flow/lifecycle.md` 的 F8 和 `confirmation-request-and-response`；`decision-record`；`profiles/README.md` 索引里命中的条目 |
| 实现 | `flow/lifecycle.md` 里本档的规则、`flow/discovery.md` 的 F21；`small-loop-contract`、`task-record`、`status-overview`、`behavior-scenarios` |
| 验证、评审、交付 | `flow/record.md`、`flow/gates.md`；`verification-and-delivery`、`review-request`、`review-outcome-and-disposition` |
| 紧急修复与事故 | `flow/lifecycle.md` 的紧急修复部分；`recovery-report-and-incident-tracking`、`confirmation-request-and-response` |

只在这些情况加读：必须违反某条 MUST 读 `exception-register`；要标上游编号或查孤儿项读 `identifiers-and-traceability`。

## 仓库结构

```
constitution/
  constitution.md          L0 正文
  maintenance/             生成脚本、场景库、写作标准、变更记录
flow/
  tiers.md  lifecycle.md  record.md  gates.md  discovery.md   L1 正文
  maintenance/             校验脚本、场景库、规则追溯表
paradigms/
  *.md（18 页）            L2 正文
  maintenance/             校验脚本、场景库、页清单、写作标准
demo/
  balance-reminder.md      贯穿示例的事实表和时间线
locales/
  zh.json                  L3 脚本读取的栏目名、状态取值和检查标记
templates/
  small-change/            小改动档的任务记录、总览、例外登记模板
profiles/
  README.md                13 项能力条目的索引（运行环境、数据存储、界面、产品里的 AI）
  *.md                     能力条目
  maintenance/             条目格式校验脚本和测试
tooling/
  check_small_change.py    小改动档检查脚本（F1、F4、F9、F10、F11、M5 到期报警）
  test_check_small_change.py  批量样例测试
decisions.md               各层共用的决策日志（维护者用）
```

每条规则和每页范式至少有 3 个出错场景支撑，见各层的 `maintenance/scenarios.md`。

## 项目状态

| 层 | 状态 | 验证 |
|---|---|---|
| L0 | v0.5.1，已提交 | 130 个场景支撑 |
| L1 | v0.2（F1 到 F21），已提交 | 99 个场景；校验脚本通过；F1 到 F16 做过 7 次最小试跑（仅小改动和新功能两档），F17 到 F21 尚未试跑 |
| L2 | v0.2（18 页），已提交 | 83 个场景；校验脚本通过；尚未被真实 AI 使用过 |
| L3 | E0、E1 完成（仅小改动档）；E3 写了 13 项能力条目 | 样例测试通过；条目格式校验通过；条目经独立评审（逐页对照官方来源）并按意见修订；尚未在真实项目试跑（E2） |

已知局限

- 紧急修复（F5、F6）和新项目（F8）两档尚未试跑。
- L1 里大量 `[脚本]` 检查需要 L3 的检查脚本才能执行，目前缺席。
- 24 小时的事故追补期限、风险信号路径、档位判据松紧都是暂定值。
- L1 待处理的问题见 `decisions.md`，包括同一任务同时处于「待补」和「待确认」时的记录写法。

## 在项目里检查小改动

把 `templates/small-change/` 的模板复制到项目的 `harness/`：总览为 `harness/status.md`，每个任务一份 `harness/tasks/<编号>.md`。然后运行 `python3 tooling/check_small_change.py <项目目录>`。栏目名读套件自带的 `locales/zh.json`；项目里放 `harness/locales/zh.json` 可覆盖，缺的键用套件自带的值补上。

## 校验

校验只用 Python 标准库，在仓库根目录运行。

```
python3 -B flow/maintenance/check.py
python3 -B paradigms/maintenance/check.py
python3 -B tooling/test_check_small_change.py
python3 -B profiles/maintenance/check.py
python3 -B profiles/maintenance/test_check.py
```

L2 的脚本会多输出一条「缺席」提示（宪法 M5 没有标检查标记，无法对照），属预期；M5 的到期报警由 tooling/check_small_change.py 实现。脚本检查结构、编号、链接、篇幅和场景，独立评审另行进行。`constitution/maintenance/build.py` 会重写 `constitution.md`，只有人修订宪法时才运行。

## 参与修改

- 改规则或范式前，先在对应层的 `maintenance/scenarios.md` 写场景，再改正文。
- 宪法不接受 AI 自行修改；发现问题请提议，由人决定。
- 每次修订在 [`decisions.md`](decisions.md) 追加一行，写明推翻了哪一条，不改旧行。
- 改完先运行上面的校验脚本。

## 许可证

本仓库采用 [MIT 许可证](LICENSE)。
