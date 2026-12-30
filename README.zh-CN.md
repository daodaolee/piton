<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/piton-logo-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/piton-logo.png" />
    <img src="docs/assets/piton-logo.png" alt="piton — hand-drawn climbing piton logo" width="180" />
  </picture>
</p>

# piton

[English](README.md) · 简体中文 · [交互展示页](https://daodaolee.cn/piton/)

> 岩钉（piton）——攀岩时每爬一段先打下可靠的保护点。让 AI 跑得快，但关键关口绝不脱手。

这套规则帮一个人借助 AI 把想法整理成需求，再开发和交付。没有产品或开发经验也能用，AI 会调整问法，项目决定始终由你做出。

> **状态：v0.6.0。** 详见[项目状态](#项目状态)与 [CHANGELOG](CHANGELOG.md)。

## 轻量模式：四杠杆快车道

实际项目接入时不必堆叠冗余文档，聚焦四个最高信噪比杠杆即可（安装后同步落盘至 `piton/README.md`）：

1. **一行人工确认**：改动行为、权限或发布前冻结范围；事后补审用 `已事后豁免` 与 `事后补录与风险豁免`，绝不倒填。
2. **红绿反例测试 + 真实运行/浏览器实证**：保留可重跑命令与输出，脚本自动提示浏览器/截图声称与纯静态/隐私命令明显不匹配的情况。
3. **独立上下文 / 跨模型对抗评审（最高 ROI 杠杆）**：通过 `piton.py review-bundle` 锁定不可变版本标识，交由全新只读上下文挑错复核。
4. **`--base` 变更触发 CI 门禁**：运行 `piton.py check <项目目录> --base origin/main`，若实质代码路径改动但 `piton/status.md` 未登记任务则显式失败，彻底防静默跳过。

已有 `openspec/changes/*/spec.md` 或 ADR 时，在 `specification.md` 使用 `权威规格` 薄指针即可满足 F7/C12/F15，零双录、无冗余 PRD 噪声。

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
| 想法 | 小林想自动催尾款，AI 用日常语言逐项询问 | [用户经验判断](zh/paradigms/user-experience-profile.md) |
| 需求 | 近三个月结清的 6 单里有 4 单尾款逾期超过 7 天，小林选定到期前一天发邮件提醒 | [产品需求文档](zh/paradigms/product-requirements.md) |
| 首版评审 | 首版只生成提醒文本，评审发现邮箱栏只有空格时未跳过，修正后复核 | [评审结论与问题处置](zh/paradigms/review-outcome-and-disposition.md) |
| 事故 | 小林手动重跑脚本，三位客户收到两封相同提醒，随后暂停发送并补查日志 | [恢复报告与事故跟踪](zh/paradigms/recovery-report-and-incident-tracking.md) |
| 二期 | 增加分期尾款提醒，小林中途提出给自己也发一份，新增范围需确认 | [规格增量](zh/paradigms/specification-increment.md) |

各范式页共用[尾款提醒的事实表和时间线](zh/demo/balance-reminder.md)。

独立配套的尾款提醒示例项目是可运行的完整样板，使用 React + Vite + TypeScript + Zustand + React Hook Form + Zod。它走完新项目、新功能（独立评审发现问题并复核修复）和小改动，演示最小项目门禁脚本（C6、C7、C9、C10、F2），并通过本仓库的小改动、新功能、需求前半段三条记录检查。

## 设计思路：道、法、术、器

| 层 | 用途 | 文件 |
|---|---|---|
| L0 宪法（道） | 适用于需求和开发的约定，由人修订 | [宪法正文](zh/constitution/constitution.md) |
| L1 流程（法） | 规定各档的步骤、确认和收尾 | [流程](zh/flow/) 5 个文件，F1 到 F22 |
| L2 范式（术） | 给出各环节的记录写法和示例 | [范式](zh/paradigms/) 18 页 |
| L3 落地（器） | 安装模板，检查项目记录，提供通用能力索引 | [检查覆盖表](tooling/coverage.zh-CN.md)、[能力索引](zh/profiles/README.md) |

AI 按风险定档并写一句理由。新项目的档位由你确认。

| 档位 | 适用 | 你在哪里介入 |
|---|---|---|
| 小改动 | 局部、可独立验证、没碰风险类别 | 不打断，事后审计 |
| 紧急修复 | 线上已有故障，且你明确说紧急 | 修之前告知，修完立即报告 |
| 新功能 | 需要扩展系统能力或影响超出局部 | 实现前停一次，确认规格和验收场景 |
| 新项目 | 新建独立产品或系统 | 停三次：档位、意图与边界、关键技术决策 |

规则里的检查标记：`[脚本]` 由工具检查，`[评审]` 由未参与实现的 AI 在新上下文检查，`[人]` 由你核对。检查手段不存在时，记「该检查缺席」。

## 怎么用

项目安装和升级沿用同一语言。英文版用 `--lang en`，其中的市场 Skill 名为 `piton`。详见[本地化说明](docs/localization.md)。

### 一句话让 AI 开始用

不想手动敲命令时，直接把这句话发给你的 AI：

> 请按 https://github.com/daodaolee/piton 的说明安装并使用 `piton` Skill（简体中文项目初始化时传 `--lang zh`），先用它评估当前项目或帮我梳理新想法，未确认前不要直接改代码。

装好 Skill 后，日常只需一句话唤起：*「用 piton 评估一下当前项目再动手」* 或 *「用 piton 跑这个新功能：……」*。

### 手动安装到已有项目

在本仓库根目录运行安装器，指定一个已经存在的项目目录。

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B tooling/install.py --lang zh <项目目录>
# 选型后按需补装命中能力条目（支持重复运行，已存在文件自动跳过）：
python3 -B tooling/install.py --lang zh --profiles react,nodejs <项目目录>
# 尚未选型或需离线全量查阅时：
python3 -B tooling/install.py --lang zh --profiles all <项目目录>
# 套件升级后安全同步只读规则与模板（绝不覆盖 status.md 及本地改过的文件）：
python3 -B tooling/install.py --lang zh --upgrade <项目目录>
```

安装器创建 `piton/tasks/`，从 `templates/zh/` 安装四档模板、入口模板（含四档速查、按阶段路由表和常用检查命令）与任务总览，并在 `piton/.piton-manifest.json` 记录只读层校验和以支持后续 `--upgrade` 安全升级；默认不复制无关技术栈的能力条目，按需通过 `--profiles` 补装。已存在的文件会列出并跳过。若项目会将根目录打入发布产物（如微信小程序），接入前须在构建/打包配置中排除 `piton/`（如 `project.config.json` 的 `packOptions.ignore`）。

1. 在项目的 AI 入口文件中指向 `piton/constitution/constitution.md`，也可按需将 `piton/templates/AGENTS.md` 复制到项目根目录。项目若已有根目录 `AGENTS.md`（如 Next.js 脚手架），把指向 `piton/` 的指引合并进去，保留原有内容。
2. 从 `piton/templates/` 选对应档位的任务模板，保存为 `piton/tasks/<编号>.md`，并更新 `piton/status.md`。编号用纯数字，填实际证据，并将链接占位换成记录所在位置能访问的相对路径。随进度添加确认、送审和交付等材料的链接。
3. 新功能的规格和行为场景分别存为 `piton/tasks/<编号>/specification.md` 和 `piton/tasks/<编号>/scenarios.md`。实现前确认放在同一任务目录的 `confirmations/` 下。
4. 新项目在 `piton/tasks/` 占一个编号任务。档位、意图与边界、关键技术决策三处确认分别存为 `piton/tasks/<编号>/confirmations/` 下的 `tier.md`、`intent.md`、`tech.md`。`piton/project.md` 放经验判断和 `需求文档 =` 相对链接，项目总览存为 `piton/overview.md`。登记独立需求后，可把 `piton/templates/project/traceability.md` 复制为 `piton/traceability.md`，填写时参照[编号与追溯范式](zh/paradigms/identifiers-and-traceability.md)。

`zh/profiles/` 提供选型能力条目。项目自动门禁（C6–C12、F2 风险信号）由项目自己的 CI 或 hook 提供。

### 外置引擎（多仓库 / CI 推荐）

多仓库或 CI 接入时无需把 `piton/scripts/`、`piton/flow/`、`piton/paradigms/`、`piton/locales/` 和通用模板复制到每个业务仓，只需保留**薄状态**项目数据：

```text
piton/
  .piton-manifest.json     # kit_version、lang/language、engine_mode: "external"、可选 diff_gate
  constitution.md          # 项目宪法快照
  status.md                # 任务状态总览
  tasks/                   # 任务记录与确认材料
  README.md                # 可选工作区说明
  templates/delta-spec.md  # 可选项目自定义模板
```

在 GitHub Actions 中直接调用本仓内置的 Composite Action（`action.yml`，零第三方 Action 依赖，仅需 runner 自带 `python3 >= 3.9`）。**传入 `base:` 时须配合 `fetch-depth: 0`**（或先拉取基准引用）：

```yaml
- uses: actions/checkout@v4
  with:
    fetch-depth: 0
- uses: daodaolee/piton@v0.6.0
  with:
    path: .
    base: ${{ github.base_ref && format('origin/{0}', github.base_ref) || '' }}
```

本地或任意 CI 可通过 `uvx`（或 `pipx` / `pip install git+...`）零克隆直接运行：

```sh
uvx --from git+https://github.com/daodaolee/piton.git@v0.6.0 piton check . --base origin/main
uvx --from git+https://github.com/daodaolee/piton.git@v0.6.0 piton install --external --lang zh .
uvx --from git+https://github.com/daodaolee/piton.git@v0.6.0 piton new-task . --tier feature --title "简短标题"
```

离线环境或单仓库场景仍可继续使用全量本地安装（`install.py`），100% 向后兼容。

### 作为标准 Agent Skill 安装（Skill 市场 / 本地导出）

本仓库在 `skills/piton/` 维护与主仓源码字节级一致的标准 [agentskills.io](https://agentskills.io/specification) 单一双语自包含 Skill（含英文主 `SKILL.md`、单份统一 `scripts/piton.py` 与校验脚本、中英双语 `references/` 与 `assets/`，零绝对路径，由 CI 校验零漂移；原 `piton-zh` 已并入 `piton`，存量中文项目用 `--lang zh --upgrade` 无缝兼容）：

```sh
# 方式一：通过 Skill CLI 一键安装
npx skills add daodaolee/piton

# 方式二：从本地仓库导出到本机全局 Skill 目录
export PYTHONDONTWRITEBYTECODE=1
python3 -B tooling/export_skill.py ~/.agents/skills/piton --force
# 校验已导出目录是否与主仓源码保持一致（防漂移）：
python3 -B tooling/export_skill.py --check ~/.agents/skills/piton
# 构建对外发布归档（tar.gz + zip + sha256，不自动 git tag / push）：
python3 -B maintenance/release.py --tag v$(cat VERSION)
```

## 给 AI：读什么，不读什么

先读宪法，再按当前阶段选读范式的「必填栏目」和「最小示例」。下表路径对应本仓库，复制进项目的流程和范式在 `piton/` 下查阅。

| 阶段 | 读 |
|---|---|
| 已有项目首次接入/评估 | `zh/flow/discovery.md` 的 F22、F19、F17；`zh/paradigms/` 下的 `project-overview`、`user-experience-profile`（先对齐目标、审需求合理性与进度，再谈实现） |
| 新想法，开始沟通 | `zh/flow/discovery.md` 的 F17–F19；`zh/paradigms/` 下的 `user-experience-profile`、`product-requirements`、`project-overview` |
| 定档与确认 | `zh/flow/tiers.md`、`zh/flow/gates.md`；`tier-rationale-and-reassessment`、`confirmation-request-and-response`；新项目加 `project-intent-and-boundaries`，新功能加 `specification-increment`、`behavior-scenarios` |
| 选型 | `zh/flow/discovery.md` 的 F20；新项目再加 `zh/flow/lifecycle.md` 的 F8 和 `confirmation-request-and-response`；`decision-record`；`zh/profiles/README.md` 索引里命中的条目 |
| 实现 | `zh/flow/lifecycle.md` 里本档的规则、`zh/flow/discovery.md` 的 F21；`small-loop-contract`、`task-record`、`status-overview`、`behavior-scenarios` |
| 验证、评审、交付 | `zh/flow/record.md`、`zh/flow/gates.md`；`verification-and-delivery`、`review-request`、`review-outcome-and-disposition` |
| 紧急修复与事故 | `zh/flow/lifecycle.md` 的紧急修复部分；`recovery-report-and-incident-tracking`、`confirmation-request-and-response` |

只在这些情况加读：必须违反某条 MUST 读 `exception-register`；要标上游编号或查孤儿项读 `identifiers-and-traceability`。

## 仓库结构

```
AGENTS.md                本仓库维护入口（面向维护本仓的 AI）
VERSION / CHANGELOG.md   统一版本源与对外变更日志
docs/                    架构双产线说明、维护交付规范与品牌 Logo
skills/piton/            同步的单一双语标准 Agent Skill 发布目录（供 Skill 市场直装）
zh/
  constitution/          L0 正文
  flow/                  L1 流程
  paradigms/             L2 范式
  demo/                  尾款提醒示例
  profiles/              14 项能力条目及索引
maintenance/
  verify.py / release.py 一键全量自检与对外发布打包脚本
  field-notes.md         真实项目实战使用与判定回溯台账
  constitution/          宪法生成器、场景和维护记录
  flow/                  流程校验、场景与追溯表
  paradigms/             范式校验、场景与页清单
  profiles/              能力条目校验与测试
locales/zh.json          中文栏目、状态和检查标记
templates/
  zh/                    中文业务项目入口、任务总览和四档模板
  skill/zh/              标准 Agent Skill 源模板
tooling/                 安装器、Skill 导出器、记录检查、覆盖表及测试夹具
decisions.md             决策日志
```

规则和范式的支撑场景见 `maintenance/` 各层的 `scenarios.md`。

## 项目状态

| 层 | 状态 | 验证 |
|---|---|---|
| L0 | v0.6.0，已提交 | 131 个场景支撑 |
| L1 | v0.2（F1 到 F22），已提交 | 106 个场景。小改动、新功能、新项目和 F17–F21 已完成真实 AI 试跑（新功能和新项目含独立评审）；F22 源自已有项目评估发现，并补齐 F2 收窄与 F15 未提交哈希/跨宿主评审场景。 |
| L2 | v0.2（18 页），已提交 | 83 个场景。三档试跑使用了对应范式，React + Vite 配套 Demo 校验了从需求到交付的记录。 |
| L3 | 安装器、中文模板、记录检查脚本和能力条目已落地 | React + Vite 配套 Demo 的单测、构建、门禁和三条记录检查均通过。Next.js（App Router）实测通过零侵入安装、生产构建、浏览器交互和小改动记录检查。 |

已知局限

- 紧急修复（F5、F6）尚未在真实线上故障中试跑。
- 各项记录检查、项目门禁与未覆盖项见 [检查覆盖表](tooling/coverage.zh-CN.md)。
- 24 小时的事故追补期限、风险信号路径、档位判据松紧都是暂定值。
- L1 待处理的问题见 `decisions.md`，包括同一任务同时处于「待补」和「待确认」时的记录写法。

## 在项目里检查记录

填写模板里的占位后，从本仓库根目录按所需记录运行对应入口。

| 记录 | 命令 |
|---|---|
| 一键全量 + 防静默跳过变更门禁 | `python3 -B tooling/piton.py check <项目目录> --base main` |
| 小改动 | `python3 -B tooling/check_small_change.py <项目目录> [--base main]` |
| 新功能 | `python3 -B tooling/check_feature_records.py <项目目录> [--base main]` |
| 紧急修复 | `python3 -B tooling/check_hotfix_records.py <项目目录>` |
| 需求前半段 | `python3 -B tooling/check_discovery_records.py <项目目录>` |

检查选型取舍（F20）和新增对象的决策入口（C1）时，显式传入项目内的决策路径。两个参数都可重复传入。

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B tooling/check_discovery_records.py <项目目录> \
  --selection <决策相对路径> \
  --decision <对象> <决策相对路径>
```

默认依次读取项目的 `piton/locales/zh.json` 和 `locales/zh.json`。两处都没有中文配置时，按相同目录顺序选用第一个仅含一份 JSON 配置的目录，也可用 `--locale` 指定文件。缺键优先用套件自带的同名配置补齐，否则使用套件的中文配置。

## 校验

校验只用 Python 标准库，在仓库根目录一键运行（串联 6 项基线校验、版本号一致性、超期能力条目提醒及字节码残留检测）：

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B maintenance/verify.py --max-age-days 90
```

分项排查命令：

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B maintenance/constitution/build.py --check
python3 -B maintenance/flow/check.py
python3 -B maintenance/paradigms/check.py
python3 -B maintenance/profiles/check.py
python3 -B maintenance/profiles/test_check.py
python3 -B -m unittest discover -s tooling -p 'test_*.py'
```

`build.py --check` 比对生成物，带检查参数时只读。按已批准的修订生成正文时，运行 `python3 -B maintenance/constitution/build.py`。

## 参与修改

详见 [架构说明](docs/architecture.md)、[维护与交付规范](docs/contributing.md) 与 [维护入口 AGENTS.md](AGENTS.md)：

- 改规则或范式前，先在 `maintenance/` 对应层的 `scenarios.md` 写场景，再改正文。
- 宪法不接受 AI 自行修改；发现问题请提议，由人决定。
- 每次修订在 [`decisions.md`](decisions.md) 追加一行，写明推翻了哪一条，不改旧行。
- 改完先运行上面的校验脚本。

## 许可证

本仓库采用 [MIT 许可证](LICENSE)。
