# L0 与 L1 脚本检查覆盖表

每个 `[脚本]` 标记占一行。部分实现的备注注明已核对的范围和仍缺席的检查。

| 规则 | 检查内容 | 状态 | 实现位置 | 备注 |
| --- | --- | --- | --- | --- |
| M5 | 有效例外超期报警、延期缺项拦截 | 已实现 | `tooling/check_small_change.py` | 小改动入口也核对其他档位登记的例外。 |
| C1 | 新增依赖与公共抽象有决策记录 | 项目门禁提供 | 项目门禁；`tooling/check_discovery_records.py` 查记录 | 记录侧可查的部分为已登记新增对象的决策链接和决定栏。 |
| C2 | 追溯矩阵与孤儿项 | 项目门禁提供 | 项目门禁；`tooling/check_discovery_records.py` 查记录 | 记录侧可查的部分为追溯矩阵两端的编号和链接，以及无法定位的上游。已知缺席见下。 |
| C3 | 每项需求有验收场景 | 部分实现（余项缺口） | `tooling/check_discovery_records.py` | 核对已登记的需求及其验收场景；无独立需求记录的小改动仍报缺席。 |
| C4 | 交付说明有命令和输出 | 部分实现（余项缺口） | `tooling/check_discovery_records.py` | 复用 F11 判据核对本次交付说明中的命令和关键输出；有多份说明时的证据归属，以及外置验证未被说明引用时，仍报缺席。 |
| C6 | 长度、嵌套、重复 | 项目门禁提供 | 项目门禁 | 记录侧可查的部分为例外登记的规则和影响范围。 |
| C7 | 实际改动文件与声明范围 | 项目门禁提供 | 项目门禁 | 记录侧可查的部分为任务或送审记录中的范围声明。 |
| C8 | 操作前有无备份 | 项目门禁提供 | 项目门禁 | 记录侧可查的部分为备份证据链接；实际备份由项目门禁核对。 |
| C9（更新） | 每次交付时状态文件已更新 | 项目门禁提供 | 项目门禁；`piton.py` / `check_feature_records.py` / `check_small_change.py` 可选 `--base` 变更门禁 | 传入 `--base <git-ref>` 时，若实质代码路径改动而 `piton/status.md` 无任务更新即显式失败。 |
| C9（待办） | 临时代码的待办编号有效 | 项目门禁提供 | 项目门禁 | 记录侧可查的部分为给定待办编号能否唯一定位。 |
| C10 | 吞异常、跳过测试、关闭校验 | 项目门禁提供 | 项目门禁 | 记录侧可查的部分为验证结果中的失败、跳过或缺席说明。 |
| C11 | 密钥、依赖漏洞、超时与上限 | 项目门禁提供 | 项目门禁 | 记录侧无可查栏目；扫描和生效配置由项目门禁核对。 |
| C12（契约） | 契约与实现一致 | 项目门禁提供 | 项目门禁 | 记录侧可查的部分为契约链接及锁定版本。 |
| C12（标注） | 规格变更带标注 | 已实现 | `tooling/check_feature_records.py` | 随规格材料核对「增量」或「方向变更」标注。 |
| C13 | 已标重要的决策具备四项 | 已实现 | `tooling/check_discovery_records.py` | 已标重要的决策须填四项。 |
| F1 | 档位、理由、新项目档位确认 | 已实现 | `tooling/check_small_change.py`、`tooling/check_feature_records.py` | 小改动入口核对档位及理由；新功能入口核对初判或重判为新项目的档位确认链接。 |
| F2 | 已配置风险信号拦小改动，检查登记字段 | 项目门禁提供 | 项目门禁；`tooling/check_small_change.py` 拦截已登记风险类别 | `check_small_change.py` 拦截「类别」栏登记了 F2 风险的小改动；代码路径与信号扫描由项目门禁提供。 |
| F3 | 重判和当前档位一致 | 已实现 | `tooling/check_feature_records.py` |  |
| F4 | 小改动记录及最小复现改前改后 | 已实现 | `tooling/check_small_change.py` | 现仅小改动档。 |
| F5 | 故障、紧急要求、事前告知、回滚依据、恢复报告 | 已实现 | `tooling/check_hotfix_records.py` |  |
| F6 | 缺项及恢复、截止时间，到期提醒 | 部分实现（余项缺口） | `tooling/check_hotfix_records.py` | 核对缺项、恢复时间和截止时间，按已登记截止时间提醒；并存状态和期限调整口径仍报缺席。 |
| F7 | 同一确认记录引用规格和场景，版本一致 | 部分实现（余项缺口） | `tooling/check_feature_records.py` | 支持 `权威规格` / `验收场景` 薄指针直链非空外部规范（如 `openspec/changes/*/spec.md`）；以 PRD 提供验收场景时仍核对 PRD 版本并记独立行为场景缺席。 |
| F8 | 三类确认点材料和答复；功能引用项目确认和验证 | 部分实现（余项缺口） | `tooling/check_feature_records.py` | 核对新项目三类关口及已登记的功能任务引用；有新项目任务但功能任务未登记项目确认时，归属仍报缺席。 |
| F9 | 唯一索引、任务链接、六项必填 | 已实现 | `tooling/check_small_change.py`、`tooling/check_feature_records.py`、`tooling/check_hotfix_records.py` | 新功能与紧急修复入口也核对索引和必填栏。 |
| F10 | 当前档位及状态一致，补记可查 | 已实现 | `tooling/check_small_change.py`、`tooling/check_feature_records.py`、`tooling/check_hotfix_records.py` | 新功能与紧急修复入口也核对状态和补记。 |
| F11 | 验证命令、输出、长日志入口、失败处置 | 已实现 | `tooling/check_small_change.py`、`tooling/check_feature_records.py`、`tooling/check_hotfix_records.py` | 小改动由小改动入口核对；同时对浏览器/WebGL/截图声称误贴静态/隐私命令给出低误报一致性提示。 |
| F12 | 等待项和状态一致，已确认有人工答复入口 | 已实现 | `tooling/check_feature_records.py`、`tooling/check_hotfix_records.py` | `check_hotfix_records.py` 仅核对紧急修复档 F12 避免跨档重复报错；支持「已事后豁免」显式记录负责人事后豁免（绝不倒填），未豁免缺失仍拦截。 |
| F14 | 原确认、变更、适用答复的版本对应 | 部分实现（余项缺口） | `tooling/check_feature_records.py` | 核对原确认与适用答复入口及逐份材料定位；版本比较仍报缺席。 |
| F15 | 送审输入齐备、最终结论与交付版本一致 | 已实现 | `tooling/check_feature_records.py` | 拒绝「最新版」/`latest` 等可变指代；两端字面一致时只报覆盖度缺席，不再同时打印易误导的通过。 |
| F16 | 结论链接及逐项处置 | 已实现 | `tooling/check_feature_records.py` |  |
| F17 | 两维经验、依据、更正位置 | 已实现 | `tooling/check_discovery_records.py` | 默认从项目记录入口核对。 |
| F18 | PRD 齐备，逐需求有上游及验收场景、确认入口 | 已实现 | `tooling/check_discovery_records.py` |  |
| F19 | 项目总览三部分、与待决定项一致、链接 PRD | 部分实现（余项缺口） | `tooling/check_discovery_records.py` | 核对总览三部分、待决定项与 PRD 链接；无 PRD 时链接检查缺席。 |
| F20 | 选型三条件及对照 | 已实现 | `tooling/check_discovery_records.py` | 核对调用方明确传入的选型记录。 |
| F21 | 主线小目标及已完成小闭环证据 | 部分实现（余项缺口） | `tooling/check_feature_records.py` | 显式轻量增量规格（`openspec/changes/...`、薄指针或声明「无独立 PRD」）直接核对链接并通过；未声明的非 PRD 链接仍报缺席。 |

## 已知缺席

- 丁-3。C2 对顶层孤儿项与顶层处理决定暂不核对逐编号覆盖。列出 TS9、TS10，只处理 TS9 的对照仍通过。
- 编号边界。`id_prefix` 拒绝编号后直接跟连字符或点号，`locate_entry` 接受其中部分分隔写法。两者都拒绝把 `R1-draft` 或 `M1.1` 匹配为前缀编号。
- 多编号顶层孤儿项。混写文本里的多个候选编号无法唯一对应分条时，沿用 M1 缺席。
- 丁-6。追溯矩阵没有数据行时，扫描可能跨过没有标题标记的后文小节，把该小节的表当成追溯矩阵。
- 待复核项目门禁证据：C6、C7、C8、C9（更新）、C9（待办）、C10、C11、C12（契约）、F2。当前记录检查入口见 [中文 README](../README.zh-CN.md#在项目里检查记录)。
