(() => {
  const I18N = {
    en: {
      pageTitle: 'piton: Let AI climb fast. Never let go of the rope.',
      skip: 'Skip to content',
      navRouter: 'Risk router',
      navProof: 'Offline checks',
      navStrata: 'Four layers',
      navCase: 'Case study',
      heroTitle: 'Let AI climb fast.<br /><span class="hero-accent">Never let go</span> of the rope.',
      heroLead: 'Piton is a four-layer workflow and Agent Skill for shipping software with AI. It scales ceremony to actual risk, turning raw ideas into confirmed specs, testable scenarios, and offline-checked delivery without slowing down small edits.',
      tabPrompt: 'Tell your AI',
      tabSkill: 'Agent Skill',
      tabCli: 'Project CLI',
      heroJump: 'Test the Belay Router',
      heroMeta: 'Python stdlib only · EN & 简体中文 · MIT License',
      coordL2: '18 field guides',
      coordL3: '4 stdlib checks',
      specimen: {
        loadLockedTag: '18 kN · LOCKED',
        loadSlipTag: 'SLIP · F12 FAIL',
        btnTestSlip: 'Test unanchored',
        btnLockGate: 'Lock gate',
        slipReadoutKey: 'UNANCHORED',
        slipReadoutText: 'Gate open, no human confirmation link on file — the rope slips under load and offline checker exits 1 (F12).',
        parts: {
          l0: { key: 'L0 · FORGED SPINE', text: 'Short constitution (114 lines EN / 116 ZH). Burden of proof and human-only amendments.' },
          l1: { key: 'L1 · OXIDE EYE RING', text: 'Risk-scaled workflow (F1–F22): 0 stops for small edits, 1–3 gates where a fall hurts.' },
          l2: { key: 'L2 · LOCKING GATE', text: '18 minimal record guides with exact required fields and traceable human reply links.' },
          l3: { key: 'L3 · ROCK ANCHOR', text: '4 offline Python stdlib checkers and safe hash-tracked installer. Zero pip or Node deps.' },
        },
        geoLabels: ['Constitution', 'Workflow', 'Record Guides', 'Tooling & Profiles'],
      },
      routerTitle: 'Scale the anchors to the fall.',
      routerLead: 'Toggle the real risk signals of a task or pick a preset to inspect which Piton tier applies, where the AI must stop for your approval, and which offline check guards delivery.',
      presetSmall: 'Fix a sidebar icon',
      presetFeature: 'Add invoice reminders',
      presetHotfix: 'Live duplicate-email outage',
      presetProject: 'Start a new product',
      signalsTitle: 'Risk signals',
      blueprintTitle: 'Execution ledger',
      sigGreenfieldTitle: 'New standalone product or system',
      sigGreenfieldDesc: 'No established architecture, boundaries, or PRD yet.',
      sigOutageTitle: 'Live production failure + marked urgent',
      sigOutageDesc: 'Service is broken right now and the user explicitly calls an emergency.',
      sigSensitiveTitle: 'Touches money, auth, schema, or public contract',
      sigSensitiveDesc: 'Hits any of F2’s seven irreversible or cross-boundary risk classes.',
      sigBroadTitle: 'Expands capability beyond a single local change',
      sigBroadDesc: 'Needs new acceptance scenarios or affects multiple callers.',
      specStops: 'Human stops',
      specFiles: 'Record files',
      specGate: 'Offline checker',
      proofTitle: 'Prompts hope. Offline scripts block.',
      proofLead: 'When an AI skips a reply link or leaves a review finding unaddressed, prompt rules quietly let it slide. Piton’s standard-library Python checkers inspect the actual Markdown records and exit non-zero.',
      proofPass: 'Verified delivery',
      proofPlaceholder: 'Unfilled reply placeholder (F12)',
      proofReview: 'Unresolved review issue (F15)',
      strataTitle: 'Four strata, loaded only when needed.',
      strataLead: 'An agent never dumps the entire rulebook into context. It reads the short constitution first, then pulls only the workflow page, record guide, and technology profile required for the current stage.',
      l0Name: 'Constitution',
      l0Summary: 'M1–M6 and C1–C13: burden of proof, traceability, honest failure reporting, and human-only amendments.',
      l0Detail: 'Short constitution (114 lines in EN, 116 in ZH) backed by 131 maintenance scenarios. Defines check markers ([Script], [Review], [Human]), exception tracking (M5), and reversibility boundaries (C8). AI can propose edits; only humans amend L0.',
      l1Name: 'Workflow',
      l1Summary: 'Five concise pages (F1–F22) covering risk triage, confirmation gates, independent review, discovery, and existing-project intake.',
      l1Detail: 'Backed by 103 scenarios. Includes F22 (inspect an existing repo’s goals and requirements before coding), F15/F16 (fresh-context independent review with concrete counterexamples), and F5/F6 (emergency hotfix recovery plus 24h backfill).',
      l2Name: 'Record Guides',
      l2Summary: 'Eighteen field guides with exact required fields and minimal examples, leaving zero guesswork on what to write.',
      l2Detail: 'Every guide stays strictly length-budgeted and uses the same balance-reminder case study end to end, aligned field-for-field with locales/en.json and locales/zh.json.',
      l3Name: 'Tooling & Profiles',
      l3Summary: 'Safe hash-tracked installer, four offline Python checkers, 14 official-source tech profiles, and bilingual Agent Skills.',
      l3Detail: 'Runs anywhere Python 3 exists with zero pip packages and zero Node build. Safe --upgrade preserves local edits and never overwrites status.md or task history.',
      caseTitle: 'One ascent from idea to phase two: Balance Reminder',
      caseLead: 'A freelance photographer who doesn’t write code starts with one sentence: “Automatically remind clients with unpaid balances.” Every Piton guide shares this single working timeline.',
      caseLink: 'Read full case study →',
      case1Title: 'Plain-language intake',
      case1Body: 'AI adapts questions to non-technical experience and turns “late clients” into evidence: 4 of 6 closed shoots overdue past 7 days.',
      case2Title: 'Confirmed scope',
      case2Body: 'Human locks the first version: email reminder one day before due date, explicit exclusions, and verifiable empty-email failure scenarios.',
      case3Title: 'Fresh review catches the bug',
      case3Body: 'An independent reviewer with zero implementation context finds that whitespace-only email cells aren’t skipped. Fixed and re-verified.',
      case4Title: 'Calm hotfix recovery',
      case4Body: 'Manual script rerun sends duplicate reminders to 3 clients. Piton pauses sending first, logs recovery, and tracks the 24-hour backfill.',
      case5Title: 'Controlled phase two',
      case5Body: 'Installment reminders add a mid-flight request to CC the photographer; Piton marks the spec increment and pauses for confirmation.',
      closingTitle: 'Drive your first anchor in ten seconds.',
      closingCopy: 'Install Piton globally as an Agent Skill, or hand the repository URL straight to your coding agent in one sentence. Both English and Simplified Chinese editions stay byte-verified in CI.',
      copyBtn: 'Copy',
      copiedBtn: 'Copied',
      footRepo: 'Repository',
      footL10n: 'Localization',
      footChangelog: 'Changelog',
      footReleases: 'Releases',
      starter: {
        prompt: {
          caption: 'Paste directly into your coding agent, no manual commands needed:',
          content: 'Install and follow the piton skill from https://github.com/daodaolee/piton (use piton for English or piton-zh for Simplified Chinese), then assess this project or refine my idea before changing any code.',
          displayHtml: 'Install and follow the piton skill from <code>https://github.com/<wbr>daodaolee/<wbr>piton</code> (use <code>piton</code> for English or <code>piton-zh</code> for Simplified Chinese), then assess this project or refine my idea before changing any code.',
          button: 'Copy prompt',
          hint: 'After install, just say: “Use piton to assess this repo before we code.”',
          isCommand: false,
        },
        skill: {
          caption: 'Install the standalone English Agent Skill (select --skill piton-zh for Chinese):',
          content: 'npx skills add daodaolee/piton --skill piton',
          button: 'Copy command',
          hint: 'Self-contained: SKILL.md, rules, templates, and Python checkers.',
          isCommand: true,
        },
        cli: {
          caption: 'Install directly into an existing repository from a local clone:',
          content: 'python3 -B tooling/install.py --lang en /path/to/project',
          button: 'Copy command',
          hint: 'Add --upgrade later to sync rules while keeping local edits & status.md.',
          isCommand: true,
        },
      },
      closingSkill: 'npx skills add daodaolee/piton --skill piton',
      closingInstall: 'python3 -B tooling/install.py --lang en /path/to/project',
      repoLinks: {
        constitution: ['en/constitution/constitution.md →', 'https://github.com/daodaolee/piton/blob/main/en/constitution/constitution.md'],
        flow: ['en/flow/ →', 'https://github.com/daodaolee/piton/tree/main/en/flow'],
        paradigms: ['en/paradigms/ →', 'https://github.com/daodaolee/piton/tree/main/en/paradigms'],
        profiles: ['en/profiles/ →', 'https://github.com/daodaolee/piton/tree/main/en/profiles'],
        demo: ['Read full case study →', 'https://github.com/daodaolee/piton/blob/main/en/demo/balance-reminder.md'],
      },
      tiers: {
        small: {
          name: 'Small change',
          badge: '0 stops before coding',
          rules: 'F1 · F4 · F9–F11 · M5',
          isZero: true,
          rationale: 'Local, independently verifiable, and touches none of F2’s risk categories. Piton stays out of your way: ship fast, record before/after evidence, and leave an audit trail.',
          nodes: [
            { label: 'Intake', sub: 'F1 rationale', state: 'flow' },
            { label: 'Confirm', sub: 'Skipped (low risk)', state: 'idle' },
            { label: 'Build', sub: 'Local edit', state: 'flow' },
            { label: 'Review', sub: 'Post-hoc audit', state: 'idle' },
            { label: 'Deliver', sub: 'Before / after', state: 'flow' },
          ],
          stops: ['No pre-code interruption', 'Post-hoc human audit', 'Exception entry only if MUST violated (M5)'],
          files: ['piton/status.md', 'piton/tasks/<id>.md'],
          gate: ['check_small_change.py', 'Enforces F1, F4, F9–F11, M5'],
        },
        hotfix: {
          name: 'Hotfix',
          badge: 'Notify first · 24h backfill',
          rules: 'F5 · F6 · F12',
          isZero: false,
          rationale: 'Production is failing and marked urgent (F5). Piton never blocks recovery with paperwork: notify before acting, stop the bleeding first, then report recovery and close missing evidence within 24 hours (F6).',
          nodes: [
            { label: 'Notify', sub: 'Pre-fix notice', state: 'anchored' },
            { label: 'Recover', sub: 'Rollback / fix', state: 'flow' },
            { label: 'Report', sub: 'Immediate log', state: 'anchored' },
            { label: 'Backfill', sub: '24h deadline', state: 'anchored' },
            { label: 'Close', sub: 'Verified F5/F6', state: 'flow' },
          ],
          stops: ['Pre-fix notification (F5)', 'Immediate recovery report', 'Backfill confirmation within 24h (F6)'],
          files: ['piton/tasks/<id>.md', 'piton/tasks/<id>/recovery-report.md', 'piton/status.md'],
          gate: ['check_hotfix_records.py', 'Flags overdue 24h backfill items'],
        },
        feature: {
          name: 'New feature',
          badge: '1 human stop + fresh review',
          rules: 'F7 · F12 · F15 · F16',
          isZero: false,
          rationale: 'Expands capability or hits a risk signal (F2/F7). Piton hammers one anchor before coding (confirming the spec increment and failure scenarios), then requires a fresh-context independent review (F15/F16) before delivery.',
          nodes: [
            { label: 'Intake', sub: 'F1 / F22', state: 'flow' },
            { label: 'Confirm', sub: 'Spec + scenarios', state: 'anchored' },
            { label: 'Build', sub: 'Small loops', state: 'flow' },
            { label: 'Review', sub: 'Fresh context', state: 'anchored' },
            { label: 'Deliver', sub: 'Script check', state: 'flow' },
          ],
          stops: ['1 pre-code gate: spec & scenarios (F7/F12)', 'Fresh-context independent review (F15/F16)', 'Explicit disposition for every finding'],
          files: ['piton/tasks/<id>/specification.md', 'piton/tasks/<id>/scenarios.md', 'piton/tasks/<id>/confirmations/1.md'],
          gate: ['check_feature_records.py', 'Enforces F7, F12–F16, F21'],
        },
        project: {
          name: 'New project',
          badge: '3 human stops + fresh review',
          rules: 'F8 · F17–F20 · C1–C4',
          isZero: false,
          rationale: 'Greenfield product or system (F8). Piton places three explicit anchors before major investment: tier confirmation, intent & boundaries (PRD), and key technology decisions, so architecture never drifts without your sign-off.',
          nodes: [
            { label: 'Tier', sub: 'Gate 1 (F1)', state: 'anchored' },
            { label: 'Intent', sub: 'Gate 2 (PRD)', state: 'anchored' },
            { label: 'Tech', sub: 'Gate 3 (F20)', state: 'anchored' },
            { label: 'Review', sub: 'Fresh context', state: 'anchored' },
            { label: 'Deliver', sub: 'Traceable C2', state: 'flow' },
          ],
          stops: ['Gate 1: Tier confirmation', 'Gate 2: Intent, boundaries & PRD (F17–F19)', 'Gate 3: Key tech trade-offs (F20) + Review'],
          files: ['piton/project.md & overview.md', 'piton/tasks/<id>/confirmations/{tier,intent,tech}.md', 'piton/traceability.md'],
          gate: ['check_discovery_records.py', 'check_feature_records.py (F8, F17–F20, C1–C4)'],
        },
      },
      proofs: {
        pass: {
          file: 'piton/tasks/1/confirmations/1.md',
          rule: 'F12 · F15 · F16',
          exitCode: 0,
          checker: 'check_feature_records.py',
          cmd: '$ python3 -B tooling/check_feature_records.py .',
          lines: [
            { text: '# Confirmation: Task 1', flag: null },
            { text: 'Current gate = Before implementation', flag: null },
            { text: 'Gate status = Confirmed', flag: 'ok' },
            { text: '## Materials', flag: null },
            { text: '- [Specification](../specification.md), v1', flag: null },
            { text: '- [Scenarios](../scenarios.md), v1', flag: null },
            { text: '## Questions', flag: null },
            { text: '- Q1 Confirm balance reminder timing and empty-email skip', flag: null },
            { text: '  Reply status = Replied', flag: 'ok' },
            { text: '  Reply link = [Human reply](../replies/r1.md#L4)', flag: 'ok' },
          ],
          terminal: [
            { text: 'PASS | F9 Task records and overview index (1 checked)', cls: 'is-pass' },
            { text: 'PASS | F12 Project gate materials and replies (1 checked)', cls: 'is-pass' },
            { text: 'PASS | F15 Review outcomes and issue dispositions (1 checked)', cls: 'is-pass' },
            { text: 'PASS | F21 Main goal and milestones (1 checked)', cls: 'is-pass' },
          ],
          takeaway: 'Every linked reply, version stamp, and review disposition resolves locally. Delivery is backed by verifiable evidence, not agent self-reporting.',
        },
        placeholder: {
          file: 'piton/tasks/1/confirmations/1.md',
          rule: 'F12 Gate',
          exitCode: 1,
          checker: 'check_feature_records.py',
          cmd: '$ python3 -B tooling/check_feature_records.py .',
          lines: [
            { text: '# Confirmation: Task 1', flag: null },
            { text: 'Current gate = Before implementation', flag: null },
            { text: 'Gate status = Confirmed', flag: null },
            { text: '## Materials', flag: null },
            { text: '- [Specification](../specification.md), v1', flag: null },
            { text: '- [Scenarios](../scenarios.md), v1', flag: null },
            { text: '## Questions', flag: null },
            { text: '- Q1 Confirm balance reminder timing and empty-email skip', flag: null },
            { text: '  Reply status = Replied', flag: null },
            { text: '  Reply link = [Reply](<TODO: relative-path>)', flag: 'fail' },
          ],
          terminal: [
            { text: 'PASS | F9 Task records and overview index (1 checked)', cls: 'is-pass' },
            { text: 'FAIL | F12 Project gate materials and replies', cls: 'is-fail' },
            { text: '  - Q1 in confirmations/1.md: cannot parse link <TODO: relative-path>', cls: 'is-detail' },
            { text: '  - Gate is marked "Confirmed" without a valid human reply link', cls: 'is-detail' },
          ],
          takeaway: 'Even if an AI edits Gate status to “Confirmed”, leaving an unfilled <TODO: ...> link fails F12 with exit code 1.',
        },
        review: {
          file: 'piton/tasks/1/reviews/outcome.md',
          rule: 'F15 Review',
          exitCode: 1,
          checker: 'check_feature_records.py',
          cmd: '$ python3 -B tooling/check_feature_records.py .',
          lines: [
            { text: '# Review outcome: Task 1', flag: null },
            { text: 'Change version = commit 8a2c4f1', flag: null },
            { text: 'Reviewer context = Clean (no implementation history)', flag: null },
            { text: 'Conclusion = Approved with fixes', flag: null },
            { text: '## Findings', flag: null },
            { text: '- [Finding 1](request.md#R1): Whitespace-only email triggers crash', flag: null },
            { text: '  Counterexample = row 14 email="   " throws SMTP error', flag: null },
            { text: '  Disposition = Fixed', flag: 'fail' },
            { text: '  Verification link = (missing)', flag: 'fail' },
          ],
          terminal: [
            { text: 'PASS | F12 Project gate materials and replies (1 checked)', cls: 'is-pass' },
            { text: 'FAIL | F15 Review outcomes and issue dispositions', cls: 'is-fail' },
            { text: '  - Issue 1 in reviews/outcome.md is marked "Fixed" and needs a "Verification link"', cls: 'is-detail' },
            { text: '  - Delivery blocked until re-verification evidence is linked', cls: 'is-detail' },
          ],
          takeaway: 'Writing “Fixed” in prose isn’t enough: F15 requires an addressable verification link for every finding marked resolved.',
        },
      },
    },

    zh: {
      pageTitle: 'piton（岩钉）：让 AI 跑得快，关键关口绝不脱手。',
      skip: '跳到正文',
      navRouter: '风险定档',
      navProof: '离线校验',
      navStrata: '四层结构',
      navCase: '实战案例',
      heroTitle: '让 AI 跑得快，<br /><span class="hero-accent">关键关口绝不脱手</span>。',
      heroLead: 'Piton（岩钉）是一套四层工作流与标准 Agent Skill。它按真实风险决定流程轻重：小改动不打断，新功能与新项目先确认范围和验收场景，交付前由离线 Python 脚本逐项核验。',
      tabPrompt: '一句话发给 AI',
      tabSkill: 'Agent Skill',
      tabCli: '项目安装脚本',
      heroJump: '试试交互式风险定档仪',
      heroMeta: '纯 Python 标准库 · 英文与简体中文双版 · MIT 许可',
      coordL2: '18 页记录范式',
      coordL3: '4 个离线检查脚本',
      specimen: {
        loadLockedTag: '18 kN · 已锁定',
        loadSlipTag: '脱手 · F12 拦截',
        btnTestSlip: '模拟未打钉',
        btnLockGate: '锁紧保护点',
        slipReadoutKey: '未打保护点',
        slipReadoutText: '快挂未锁、缺少人工确认答复链接——受载时主绳直接滑脱，离线检查脚本以退出码 1 拦截（F12）。',
        parts: {
          l0: { key: 'L0 · 锻钢脊骨', text: '116 行宪法（M1–M6、C1–C13）：举证责任、失败不遮掩，且仅由人修订。' },
          l1: { key: 'L1 · 铁锈钉眼', text: '按风险定档（F1–F22）：小改动 0 次打断，新功能与新项目在关键处打钉确认。' },
          l2: { key: 'L2 · 螺旋锁门', text: '18 页极简记录范式，明确必填字段与可追溯的人工答复链接。' },
          l3: { key: 'L3 · 岩缝锚固', text: '4 个纯 Python 标准库离线检查脚本与哈希安全安装器，零第三方依赖。' },
        },
        geoLabels: ['宪法（道）', '流程（法）', '范式（术）', '落地（器）'],
      },
      routerTitle: '按坠落风险，只在必要处打钉。',
      routerLead: '勾选当前任务的真实风险信号，或直接点一个典型场景，立刻看到 Piton 判定的档位、AI 必须停下来问你的关口位置，以及对应的离线检查命令。',
      presetSmall: '改侧边栏图标',
      presetFeature: '新增尾款提醒功能',
      presetHotfix: '线上重复发邮件事故',
      presetProject: '从零做一个新产品',
      signalsTitle: '风险信号勾选',
      blueprintTitle: '落盘与门禁清单',
      sigGreenfieldTitle: '新建独立产品或完整系统',
      sigGreenfieldDesc: '尚未定型架构、产品边界或需求文档（PRD）。',
      sigOutageTitle: '线上已有故障，且明确标记为紧急',
      sigOutageDesc: '业务已经受损，需要立刻恢复而不是先写长文档。',
      sigSensitiveTitle: '涉及资金、权限、数据结构或对外契约',
      sigSensitiveDesc: '命中 F2 七类高风险信号中的任意一项。',
      sigBroadTitle: '扩展系统能力或影响超出单一局部',
      sigBroadDesc: '需要新增验收场景，或会波及多个调用方。',
      specStops: '人工介入关口',
      specFiles: '落盘记录文件',
      specGate: '离线校验脚本',
      proofTitle: '提示词只能寄望，离线脚本负责拦截。',
      proofLead: '当 AI 漏填确认答复链接，或把评审问题随口标成「已修复」却没附验证证据时，纯提示词很容易放行。Piton 自带纯标准库校验脚本，直接检查 Markdown 记录并以非零退出码拦截。',
      proofPass: '证据完整的交付',
      proofPlaceholder: '残留答复占位符（F12）',
      proofReview: '评审问题缺复核链接（F15）',
      strataTitle: '道、法、术、器四层，按阶段按需加载。',
      strataLead: 'AI 不会把整本规范一次性塞进上下文。它只先读 116 行宪法，再按当前阶段读取对应的流程页、记录范式与技术选型条目。',
      l0Name: '宪法（道）',
      l0Summary: 'M1–M6 与 C1–C13：举证责任、可溯源、失败不遮掩，宪法只由人修订。',
      l0Detail: '正文 116 行，由 131 个维护场景支撑。明确 [脚本]、[评审]、[人] 三类检查标记、M5 例外登记与 C8 可逆性分级；AI 只能提议，绝不能擅自修改 L0。',
      l1Name: '流程（法）',
      l1Summary: '5 页精炼流程（F1–F22），覆盖风险定档、确认关口、独立评审、需求梳理与已有项目接手。',
      l1Detail: '由 103 个场景支撑。涵盖 F22（接手已有项目先对齐目标、评审需求合理性再写代码）、F15/F16（新上下文独立评审，无具体反例不提问题）及 F5/F6（紧急修复与 24 小时追补）。',
      l2Name: '范式（术）',
      l2Summary: '18 页记录范式，每页只写必填栏目与最小示例，彻底消除「记录该怎么写」的猜测。',
      l2Detail: '严格控制篇幅预算，全套 18 页共用同一个「尾款提醒」真实时间线示例，所有栏目名与 locales/zh.json / locales/en.json 一一对应。',
      l3Name: '落地（器）',
      l3Summary: '带哈希清单的安全升级安装器、4 个离线校验脚本、14 项官方来源选型条目与双语 Skill。',
      l3Detail: '只要有 Python 3 即可运行，零三方依赖、无需 Node 构建。--upgrade 升级托管规则时绝不覆盖 status.md 及本地改过的文件。',
      caseTitle: '一条从想法走到二期的真实路线：尾款提醒',
      caseLead: '小林是没写过代码的独立摄影师，她的起点只有一句话：「我想让到期没付尾款的客户自动收到提醒。」Piton 全套范式共用这条完整时间线。',
      caseLink: '阅读完整案例时间线 →',
      case1Title: '白话梳理需求',
      case1Body: 'AI 按非技术背景调整问法，把模糊烦恼落成事实证据：近 3 个月 6 单里有 4 单逾期超过 7 天。',
      case2Title: '停下确认范围',
      case2Body: '小林亲手敲定首版边界：到期前一天发邮件提醒、写明排除项，以及「邮箱为空时跳过」的失败场景。',
      case3Title: '独立评审抓出隐患',
      case3Body: '不参与实现的独立评审 AI 发现：邮箱栏仅含空格时不会跳过而触发异常。修复后重新验证。',
      case4Title: '事故冷静恢复',
      case4Body: '手动重跑脚本导致 3 位客户收到重复提醒。先暂停发送止血、登记恢复报告，24 小时内追补日志。',
      case5Title: '二期守住边界',
      case5Body: '二期中途临时提出给自己抄送一份；Piton 明确标注规格增量并停下确认，避免范围悄悄失控。',
      closingTitle: '十秒钟打下第一颗岩钉。',
      closingCopy: '一条命令装成全局 Agent Skill，或直接把仓库地址用一句话发给你的 AI。英文版（piton）与简体中文版（piton-zh）均由 CI 字节级校验零漂移。',
      copyBtn: '复制',
      copiedBtn: '已复制',
      footRepo: 'GitHub 仓库',
      footL10n: '多语言说明',
      footChangelog: '变更日志',
      footReleases: '版本归档',
      starter: {
        prompt: {
          caption: '不用记命令，直接把下面这句话发给你的 AI 即可：',
          content: '请按 https://github.com/daodaolee/piton 的说明安装并使用 piton-zh（简体中文）或 piton（英文）Skill，先用它评估当前项目或帮我梳理新想法，未确认前不要直接改代码。',
          displayHtml: '请按 <code>https://github.com/<wbr>daodaolee/<wbr>piton</code> 的说明安装并使用 <code>piton-zh</code>（简体中文）或 <code>piton</code>（英文）Skill，先用它评估当前项目或帮我梳理新想法，未确认前不要直接改代码。',
          button: '复制这句话',
          hint: '装好后日常只需说：「用 piton 评估一下当前项目再动手。」',
          isCommand: false,
        },
        skill: {
          caption: '安装简体中文独立 Agent Skill（英文版选择 --skill piton）：',
          content: 'npx skills add daodaolee/piton --skill piton-zh',
          button: '复制命令',
          hint: '自包含发布：含 SKILL.md、中文规则、四档模板与 Python 校验脚本。',
          isCommand: true,
        },
        cli: {
          caption: '从本地克隆直接安装到已有项目目录：',
          content: 'python3 -B tooling/install.py --lang zh /path/to/project',
          button: '复制命令',
          hint: '后续加 --upgrade 安全升级规则，绝不覆盖 status.md 和本地改动。',
          isCommand: true,
        },
      },
      closingSkill: 'npx skills add daodaolee/piton --skill piton-zh',
      closingInstall: 'python3 -B tooling/install.py --lang zh /path/to/project',
      repoLinks: {
        constitution: ['zh/constitution/constitution.md →', 'https://github.com/daodaolee/piton/blob/main/zh/constitution/constitution.md'],
        flow: ['zh/flow/ →', 'https://github.com/daodaolee/piton/tree/main/zh/flow'],
        paradigms: ['zh/paradigms/ →', 'https://github.com/daodaolee/piton/tree/main/zh/paradigms'],
        profiles: ['zh/profiles/ →', 'https://github.com/daodaolee/piton/tree/main/zh/profiles'],
        demo: ['阅读完整案例时间线 →', 'https://github.com/daodaolee/piton/blob/main/zh/demo/balance-reminder.md'],
      },
      tiers: {
        small: {
          name: '小改动',
          badge: '写代码前 0 次打断',
          rules: 'F1 · F4 · F9–F11 · M5',
          isZero: true,
          rationale: '局部改动、可独立验证且未触碰 F2 任何风险类别。Piton 不额外增加流程阻力：直接改完，留下改前改后证据供事后审计。',
          nodes: [
            { label: '定档', sub: 'F1 一句话理由', state: 'flow' },
            { label: '确认', sub: '跳过（低风险）', state: 'idle' },
            { label: '实现', sub: '局部修改', state: 'flow' },
            { label: '评审', sub: '事后审计', state: 'idle' },
            { label: '交付', sub: '改前改后证据', state: 'flow' },
          ],
          stops: ['实现前不打断用户', '事后抽查审计', '仅违反 MUST 时填 M5 例外登记'],
          files: ['piton/status.md', 'piton/tasks/<编号>.md'],
          gate: ['check_small_change.py', '核验 F1、F4、F9–F11、M5'],
        },
        hotfix: {
          name: '紧急修复',
          badge: '先告知止血 · 24h 追补',
          rules: 'F5 · F6 · F12',
          isZero: false,
          rationale: '线上已出故障且你明确说紧急（F5）。Piton 绝不用文档卡住止血：事前简短告知，立刻回滚或修复，恢复后马上报告并在 24 小时内补齐缺项证据（F6）。',
          nodes: [
            { label: '告知', sub: '事前简报', state: 'anchored' },
            { label: '恢复', sub: '回滚或止血', state: 'flow' },
            { label: '报告', sub: '立即出恢复记录', state: 'anchored' },
            { label: '追补', sub: '24 小时期限', state: 'anchored' },
            { label: '闭环', sub: '校验 F5/F6', state: 'flow' },
          ],
          stops: ['修复前简短告知（F5）', '恢复后立即提交恢复报告', '24 小时内追补缺项并补确认（F6）'],
          files: ['piton/tasks/<编号>.md', 'piton/tasks/<编号>/recovery-report.md', 'piton/status.md'],
          gate: ['check_hotfix_records.py', '自动对超期未补缺项报警'],
        },
        feature: {
          name: '新功能',
          badge: '1 次人工停顿 + 独立评审',
          rules: 'F7 · F12 · F15 · F16',
          isZero: false,
          rationale: '扩展系统能力或命中 F2 风险信号（F7）。实现前停一次确认规格增量与失败场景，完工后交给无实现上下文的独立评审（F15/F16），逐项处置问题后方可交付。',
          nodes: [
            { label: '定档', sub: 'F1 / F22', state: 'flow' },
            { label: '确认', sub: '规格与场景', state: 'anchored' },
            { label: '实现', sub: '小闭环推进', state: 'flow' },
            { label: '评审', sub: '新上下文挑错', state: 'anchored' },
            { label: '交付', sub: '脚本校验', state: 'flow' },
          ],
          stops: ['实现前停 1 次：确认规格与验收场景（F7/F12）', '新上下文独立评审（F15/F16）', '每条评审意见必须有处置与验证链接'],
          files: ['piton/tasks/<编号>/specification.md', 'piton/tasks/<编号>/scenarios.md', 'piton/tasks/<编号>/confirmations/1.md'],
          gate: ['check_feature_records.py', '核验 F7、F12–F16、F21'],
        },
        project: {
          name: '新项目',
          badge: '3 次人工停顿 + 独立评审',
          rules: 'F8 · F17–F20 · C1–C4',
          isZero: false,
          rationale: '从零起步的独立产品或系统（F8）。在大规模编码前依次打下三颗保护点：档位确认、意图与边界（PRD）、关键技术选型，确保方向始终由你掌控。',
          nodes: [
            { label: '档位', sub: '关口 1（F1）', state: 'anchored' },
            { label: '边界', sub: '关口 2（PRD）', state: 'anchored' },
            { label: '选型', sub: '关口 3（F20）', state: 'anchored' },
            { label: '评审', sub: '独立上下文', state: 'anchored' },
            { label: '交付', sub: 'C2 编号追溯', state: 'flow' },
          ],
          stops: ['关口 1：确认新项目档位', '关口 2：确认意图、边界与 PRD（F17–F19）', '关口 3：确认关键技术取舍（F20）+ 独立评审'],
          files: ['piton/project.md 与 overview.md', 'piton/tasks/<编号>/confirmations/{tier,intent,tech}.md', 'piton/traceability.md'],
          gate: ['check_discovery_records.py', 'check_feature_records.py（F8、F17–F20、C1–C4）'],
        },
      },
      proofs: {
        pass: {
          file: 'piton/tasks/1/confirmations/1.md',
          rule: 'F12 · F15 · F16',
          exitCode: 0,
          checker: 'check_feature_records.py',
          cmd: '$ python3 -B tooling/check_feature_records.py .',
          lines: [
            { text: '# 确认记录：任务 1', flag: null },
            { text: '当前关口 = 实现前确认', flag: null },
            { text: '关口状态 = 已确认', flag: 'ok' },
            { text: '## 确认材料', flag: null },
            { text: '- [规格增量](../specification.md)，v1', flag: null },
            { text: '- [行为场景](../scenarios.md)，v1', flag: null },
            { text: '## 所问事项', flag: null },
            { text: '- Q1 确认尾款提醒发送时机与空邮箱跳过规则', flag: null },
            { text: '  答复状态 = 已答复', flag: 'ok' },
            { text: '  答复链接 = [人工答复](../replies/r1.md#L4)', flag: 'ok' },
          ],
          terminal: [
            { text: '通过｜F9 任务记录与总览索引（检查 1 项）', cls: 'is-pass' },
            { text: '通过｜F12 项目确认点的材料与答复（检查 1 项）', cls: 'is-pass' },
            { text: '通过｜F15 评审结论与问题处置（检查 1 项）', cls: 'is-pass' },
            { text: '通过｜F21 主线目标与小闭环（检查 1 项）', cls: 'is-pass' },
          ],
          takeaway: '答复链接、版本标识与评审处置全部可在本地解析命中。交付由客观脚本证明，而不是靠 AI 自报「应该没问题」。',
        },
        placeholder: {
          file: 'piton/tasks/1/confirmations/1.md',
          rule: 'F12 关口',
          exitCode: 1,
          checker: 'check_feature_records.py',
          cmd: '$ python3 -B tooling/check_feature_records.py .',
          lines: [
            { text: '# 确认记录：任务 1', flag: null },
            { text: '当前关口 = 实现前确认', flag: null },
            { text: '关口状态 = 已确认', flag: null },
            { text: '## 确认材料', flag: null },
            { text: '- [规格增量](../specification.md)，v1', flag: null },
            { text: '- [行为场景](../scenarios.md)，v1', flag: null },
            { text: '## 所问事项', flag: null },
            { text: '- Q1 确认尾款提醒发送时机与空邮箱跳过规则', flag: null },
            { text: '  答复状态 = 已答复', flag: null },
            { text: '  答复链接 = [答复](<待填：相对路径>)', flag: 'fail' },
          ],
          terminal: [
            { text: '通过｜F9 任务记录与总览索引（检查 1 项）', cls: 'is-pass' },
            { text: '失败｜F12 项目确认点的材料与答复', cls: 'is-fail' },
            { text: '  - confirmations/1.md 的 Q1：链接 <待填：相对路径> 无法解析', cls: 'is-detail' },
            { text: '  - 关口标为「已确认」，但缺少有效的人工答复链接', cls: 'is-detail' },
          ],
          takeaway: '即使 AI 把关口状态改成了「已确认」，只要答复链接仍是未填写的模板占位，F12 会直接以退出码 1 拦截。',
        },
        review: {
          file: 'piton/tasks/1/reviews/outcome.md',
          rule: 'F15 评审',
          exitCode: 1,
          checker: 'check_feature_records.py',
          cmd: '$ python3 -B tooling/check_feature_records.py .',
          lines: [
            { text: '# 评审结论：任务 1', flag: null },
            { text: '改动版本标识 = commit 8a2c4f1', flag: null },
            { text: '评审上下文 = 独立新会话（未参与实现）', flag: null },
            { text: '结论 = 修改后通过', flag: null },
            { text: '## 问题处置', flag: null },
            { text: '- [问题 1](request.md#R1)：邮箱栏仅含空格时触发发送异常', flag: null },
            { text: '  触发反例 = 第 14 行 email="   " 抛出 SMTP 错误', flag: null },
            { text: '  处置状态 = 已修复', flag: 'fail' },
            { text: '  验证链接 = （缺失）', flag: 'fail' },
          ],
          terminal: [
            { text: '通过｜F12 项目确认点的材料与答复（检查 1 项）', cls: 'is-pass' },
            { text: '失败｜F15 评审结论与问题处置', cls: 'is-fail' },
            { text: '  - reviews/outcome.md 问题第 1 条标为「已修复」，缺「验证链接」', cls: 'is-detail' },
            { text: '  - 未附复核验证证据前拦截交付', cls: 'is-detail' },
          ],
          takeaway: '口头写一句「已修复」不算数：F15 要求每条标为已修复的评审问题必须指向可打开的验证记录链接。',
        },
      },
    },
  };

  const PRESETS = {
    small: { greenfield: false, outage: false, sensitive: false, broad: false },
    feature: { greenfield: false, outage: false, sensitive: true, broad: true },
    hotfix: { greenfield: false, outage: true, sensitive: true, broad: false },
    project: { greenfield: true, outage: false, sensitive: true, broad: true },
  };

  const ROPE_GEOMETRY = [
    { x1: 100, y1: 184, x2: 330, y2: 164 },
    { x1: 330, y1: 164, x2: 560, y2: 142 },
    { x1: 560, y1: 142, x2: 790, y2: 120 },
    { x1: 790, y1: 120, x2: 1020, y2: 100 },
  ];

  function detectInitialLang() {
    try {
      const params = new URLSearchParams(window.location.search);
      const q = (params.get('lang') || '').toLowerCase();
      if (q === 'zh' || q === 'zh-cn') return 'zh';
      if (q === 'en') return 'en';
      const langs = navigator.languages || [navigator.language || 'en'];
      if (langs.some((l) => /^zh\b/i.test(l))) return 'zh';
    } catch {
      // Fallback to English in restricted environments
    }
    return 'en';
  }

  const state = {
    lang: detectInitialLang(),
    starter: 'prompt',
    signals: { ...PRESETS.feature },
    proof: 'pass',
    specimenPart: 'l1',
    anchorLocked: true,
    activeStratum: 0,
  };

  function computeTier(signals) {
    if (signals.outage) return 'hotfix';
    if (signals.greenfield) return 'project';
    if (signals.sensitive || signals.broad) return 'feature';
    return 'small';
  }

  function matchingPreset(signals) {
    for (const [name, preset] of Object.entries(PRESETS)) {
      if (Object.keys(preset).every((k) => preset[k] === signals[k])) {
        return name;
      }
    }
    return null;
  }

  function renderText() {
    const dict = I18N[state.lang];
    document.documentElement.lang = state.lang === 'zh' ? 'zh-CN' : 'en';
    document.title = dict.pageTitle;

    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const key = el.getAttribute('data-i18n');
      if (dict[key] !== undefined) el.textContent = dict[key];
    });

    document.querySelectorAll('[data-i18n-html]').forEach((el) => {
      const key = el.getAttribute('data-i18n-html');
      if (dict[key] !== undefined) el.innerHTML = dict[key];
    });

    document.querySelectorAll('[data-repo-link]').forEach((el) => {
      const key = el.getAttribute('data-repo-link');
      const pair = dict.repoLinks[key];
      if (pair) {
        el.textContent = pair[0];
        el.setAttribute('href', pair[1]);
      }
    });

    document.getElementById('closing-skill-cmd').textContent = dict.closingSkill;
    document.getElementById('closing-install-cmd').textContent = dict.closingInstall;

    document.querySelectorAll('.lang-btn').forEach((btn) => {
      btn.setAttribute('aria-pressed', String(btn.dataset.lang === state.lang));
    });
  }

  function renderStarter() {
    const item = I18N[state.lang].starter[state.starter];
    const output = document.getElementById('starter-output');
    document.getElementById('starter-caption').textContent = item.caption;
    if (item.displayHtml) {
      output.innerHTML = item.displayHtml;
    } else {
      output.textContent = item.content;
    }
    output.classList.toggle('is-command', item.isCommand);
    document.getElementById('starter-copy-label').textContent = item.button;
    document.getElementById('starter-hint').textContent = item.hint;

    const panel = document.getElementById('starter-panel');
    panel.setAttribute('aria-labelledby', `tab-${state.starter}`);

    document.querySelectorAll('.starter-tab').forEach((tab) => {
      tab.setAttribute('aria-selected', String(tab.dataset.starter === state.starter));
    });
  }

  function renderRouter() {
    const tierKey = computeTier(state.signals);
    const tier = I18N[state.lang].tiers[tierKey];

    document.getElementById('route-tier-name').textContent = tier.name;
    document.getElementById('route-rule-summary').textContent = tier.rules;
    const badge = document.getElementById('route-stop-badge');
    badge.textContent = tier.badge;
    badge.classList.toggle('is-zero', Boolean(tier.isZero));
    document.getElementById('route-rationale').textContent = tier.rationale;

    document.querySelectorAll('[data-signal]').forEach((input) => {
      const key = input.dataset.signal;
      input.checked = Boolean(state.signals[key]);
      const wrap = document.querySelector(`[data-signal-wrap="${key}"]`);
      if (wrap) wrap.classList.toggle('is-active', Boolean(state.signals[key]));
    });

    const matched = matchingPreset(state.signals);
    document.querySelectorAll('.preset-btn').forEach((btn) => {
      btn.setAttribute('aria-pressed', String(btn.dataset.preset === matched));
    });

    // Update forged piton anchor nodes
    tier.nodes.forEach((node, idx) => {
      const group = document.querySelector(`.pitch-node[data-node="${idx}"]`);
      if (!group) return;
      group.classList.toggle('is-anchored', node.state === 'anchored');
      group.classList.toggle('is-flow', node.state === 'flow');
      const lbl = group.querySelector(`[data-node-label="${idx}"]`);
      const sub = group.querySelector(`[data-node-sub="${idx}"]`);
      if (lbl) lbl.textContent = node.label;
      if (sub) sub.textContent = node.sub;
    });

    // Update rope tension: taut rust when anchored, solid iron on flow, slack catenary sag when skipped
    ROPE_GEOMETRY.forEach((seg, idx) => {
      const path = document.getElementById(`rope-seg-${idx}`);
      if (!path) return;
      const a = tier.nodes[idx].state;
      const b = tier.nodes[idx + 1].state;
      const isTaut = a === 'anchored' || b === 'anchored';
      const isIdle = a === 'idle' || b === 'idle';
      const mx = (seg.x1 + seg.x2) / 2;
      const my = (seg.y1 + seg.y2) / 2 + (isIdle ? 24 : 0);
      path.setAttribute('d', `M ${seg.x1} ${seg.y1} Q ${mx} ${my}, ${seg.x2} ${seg.y2}`);
      path.classList.toggle('is-taut', isTaut);
      path.classList.toggle('is-flow', !isTaut && !isIdle);
    });

    const fillList = (id, items, mode) => {
      const ul = document.getElementById(id);
      ul.replaceChildren();
      items.forEach((text, i) => {
        const li = document.createElement('li');
        if (mode === 'all' || (mode === 'first' && i === 0)) {
          const code = document.createElement('code');
          code.className = 'spec-code';
          code.textContent = text;
          li.appendChild(code);
        } else {
          li.textContent = text;
        }
        ul.appendChild(li);
      });
    };

    fillList('spec-stops', tier.stops, 'none');
    fillList('spec-files', tier.files, 'all');
    fillList('spec-gate', tier.gate, 'first');
  }

  function renderProof() {
    const scenario = I18N[state.lang].proofs[state.proof];
    document.getElementById('proof-filename').textContent = scenario.file;
    document.getElementById('proof-rule-tag').textContent = scenario.rule;
    document.getElementById('proof-checker-name').textContent = scenario.checker;

    const pill = document.getElementById('proof-exit-pill');
    pill.textContent = `exit ${scenario.exitCode}`;
    pill.classList.toggle('is-pass', scenario.exitCode === 0);
    pill.classList.toggle('is-fail', scenario.exitCode !== 0);

    const recordWrap = document.getElementById('proof-record-lines');
    recordWrap.replaceChildren();
    scenario.lines.forEach((line, index) => {
      const row = document.createElement('div');
      row.className = 'record-line';
      if (line.flag === 'fail') row.classList.add('is-flagged');
      if (line.flag === 'ok') row.classList.add('is-ok');

      const num = document.createElement('span');
      num.className = 'line-num tabular';
      num.textContent = String(index + 1);

      const content = document.createElement('span');
      content.className = 'line-text';
      content.textContent = line.text;

      row.append(num, content);
      recordWrap.appendChild(row);
    });

    const term = document.getElementById('proof-terminal');
    term.replaceChildren();
    const cmdLine = document.createElement('div');
    cmdLine.className = 'term-cmd';
    cmdLine.textContent = scenario.cmd;
    term.appendChild(cmdLine);

    scenario.terminal.forEach((entry) => {
      const div = document.createElement('div');
      div.className = `term-line ${entry.cls}`;
      div.textContent = entry.text;
      term.appendChild(div);
    });

    document.getElementById('proof-takeaway').textContent = scenario.takeaway;

    document.querySelectorAll('.proof-btn').forEach((btn) => {
      btn.setAttribute('aria-selected', String(btn.dataset.proof === state.proof));
    });
  }

  function renderSpecimen() {
    const spec = I18N[state.lang].specimen;
    const stage = document.getElementById('specimen-stage');
    if (!stage) return;

    stage.dataset.activePart = state.specimenPart;
    stage.dataset.anchorState = state.anchorLocked ? 'locked' : 'unanchored';

    const loadTag = document.getElementById('specimen-load-tag');
    if (loadTag) loadTag.textContent = state.anchorLocked ? spec.loadLockedTag : spec.loadSlipTag;

    const ropeD = state.anchorLocked
      ? 'M 318 161 Q 374 184, 434 202'
      : 'M 318 161 Q 352 222, 396 286';
    const rope = document.getElementById('specimen-rope');
    const ropeCore = document.getElementById('specimen-rope-core');
    if (rope) rope.setAttribute('d', ropeD);
    if (ropeCore) ropeCore.setAttribute('d', ropeD);

    const loadBtn = document.getElementById('anchor-load-btn');
    const loadLbl = document.getElementById('anchor-load-label');
    if (loadBtn) loadBtn.setAttribute('aria-pressed', String(!state.anchorLocked));
    if (loadLbl) loadLbl.textContent = state.anchorLocked ? spec.btnTestSlip : spec.btnLockGate;

    document.querySelectorAll('[data-part-btn]').forEach((btn) => {
      btn.setAttribute('aria-selected', String(btn.dataset.partBtn === state.specimenPart));
    });

    const readout = document.getElementById('specimen-readout');
    if (readout) {
      readout.replaceChildren();
      const strong = document.createElement('strong');
      if (state.anchorLocked) {
        const part = spec.parts[state.specimenPart];
        strong.textContent = part.key;
        readout.append(strong, document.createTextNode(part.text));
      } else {
        strong.textContent = spec.slipReadoutKey;
        readout.append(strong, document.createTextNode(spec.slipReadoutText));
      }
    }
  }

  function renderStrataGeo() {
    const labels = I18N[state.lang].specimen.geoLabels;
    document.querySelectorAll('[data-geo-label]').forEach((el) => {
      const idx = Number(el.dataset.geoLabel);
      if (labels[idx]) el.textContent = labels[idx];
    });
    document.querySelectorAll('[data-geo-stratum]').forEach((band) => {
      band.classList.toggle('is-active', Number(band.dataset.geoStratum) === state.activeStratum);
    });
  }

  async function copyText(text, button, labelEl, defaultText) {
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      const area = document.createElement('textarea');
      area.value = text;
      area.style.position = 'fixed';
      area.style.opacity = '0';
      document.body.appendChild(area);
      area.select();
      document.execCommand('copy');
      area.remove();
    }
    const target = labelEl || button;
    target.textContent = I18N[state.lang].copiedBtn;
    button.classList.add('is-copied');
    window.clearTimeout(button._copyTimer);
    button._copyTimer = window.setTimeout(() => {
      target.textContent = defaultText();
      button.classList.remove('is-copied');
    }, 1800);
  }

  function bindEvents() {
    document.querySelectorAll('.lang-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.lang = btn.dataset.lang;
        try {
          const url = new URL(window.location.href);
          url.searchParams.set('lang', state.lang);
          window.history.replaceState(null, '', url.toString());
        } catch {
          // Ignore history restriction on file://
        }
        renderAll();
      });
    });

    document.querySelectorAll('.starter-tab').forEach((tab) => {
      tab.addEventListener('click', () => {
        state.starter = tab.dataset.starter;
        renderStarter();
      });
    });

    const starterCopyBtn = document.getElementById('starter-copy-btn');
    const starterCopyLabel = document.getElementById('starter-copy-label');
    starterCopyBtn.addEventListener('click', () => {
      const text = I18N[state.lang].starter[state.starter].content;
      copyText(text, starterCopyBtn, starterCopyLabel, () => I18N[state.lang].starter[state.starter].button);
    });

    document.querySelectorAll('.preset-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.signals = { ...PRESETS[btn.dataset.preset] };
        renderRouter();
      });
    });

    document.querySelectorAll('[data-signal]').forEach((input) => {
      input.addEventListener('change', () => {
        state.signals[input.dataset.signal] = input.checked;
        renderRouter();
      });
    });

    document.querySelectorAll('.proof-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.proof = btn.dataset.proof;
        renderProof();
      });
    });

    document.querySelectorAll('.stratum-trigger').forEach((trigger) => {
      trigger.addEventListener('click', () => {
        const expanded = trigger.getAttribute('aria-expanded') === 'true';
        const panel = document.getElementById(trigger.getAttribute('aria-controls'));
        trigger.setAttribute('aria-expanded', String(!expanded));
        if (panel) panel.hidden = expanded;
        if (!expanded) {
          state.activeStratum = Number(trigger.dataset.stratum);
          renderStrataGeo();
        }
      });
    });

    const selectPart = (part) => {
      state.specimenPart = part;
      state.anchorLocked = true;
      renderSpecimen();
    };

    document.querySelectorAll('[data-part-btn]').forEach((btn) => {
      btn.addEventListener('click', () => selectPart(btn.dataset.partBtn));
    });

    document.querySelectorAll('[data-part], [data-part-trigger]').forEach((el) => {
      const part = el.dataset.part || el.dataset.partTrigger;
      el.addEventListener('click', () => selectPart(part));
      el.addEventListener('keydown', (ev) => {
        if (ev.key === 'Enter' || ev.key === ' ') {
          ev.preventDefault();
          selectPart(part);
        }
      });
    });

    const loadBtn = document.getElementById('anchor-load-btn');
    if (loadBtn) {
      loadBtn.addEventListener('click', () => {
        state.anchorLocked = !state.anchorLocked;
        renderSpecimen();
      });
    }

    document.querySelectorAll('[data-geo-stratum]').forEach((band) => {
      const activateStratum = () => {
        const idx = Number(band.dataset.geoStratum);
        state.activeStratum = idx;
        document.querySelectorAll('.stratum-trigger').forEach((trigger) => {
          const match = Number(trigger.dataset.stratum) === idx;
          trigger.setAttribute('aria-expanded', String(match));
          const panel = document.getElementById(trigger.getAttribute('aria-controls'));
          if (panel) panel.hidden = !match;
        });
        renderStrataGeo();
      };
      band.addEventListener('click', activateStratum);
      band.addEventListener('keydown', (ev) => {
        if (ev.key === 'Enter' || ev.key === ' ') {
          ev.preventDefault();
          activateStratum();
        }
      });
    });

    document.querySelectorAll('[data-copy-target]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const el = document.getElementById(btn.dataset.copyTarget);
        if (!el) return;
        copyText(el.textContent.trim(), btn, null, () => I18N[state.lang].copyBtn);
      });
    });
  }

  function renderAll() {
    renderText();
    renderStarter();
    renderRouter();
    renderProof();
    renderSpecimen();
    renderStrataGeo();
  }

  bindEvents();
  renderAll();
})();
