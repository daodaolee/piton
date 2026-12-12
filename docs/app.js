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
        imageLabel: 'Anatomy of a hand-drawn piton in four parts',
        modeLabel: 'Assembly view',
        partsLabel: 'Isolate a part',
        assembled: 'Assembled',
        exploded: 'Exploded',
        status: {
          assembled: 'ASSEMBLED · 4 PARTS',
          exploded: 'EXPLODED · 4 PARTS',
          opening: 'TAKING APART…',
          closing: 'CLOSING UP…',
          focusing: 'ISOLATING…',
          isolated: 'ISOLATED',
        },
        readouts: {
          assembled: ['ASSEMBLED', 'Four layers form one workflow.'],
          exploded: ['EXPLODED', 'Select a layer to inspect its role.'],
          l0: ['L0 FORGED BLADE', 'The constitution sets the governing rules.'],
          l1: ['L1 EYE RING', 'The workflow scales approval to risk.'],
          l2: ['L2 CARABINER', 'Record guides define required evidence.'],
          l3: ['L3 LIMESTONE', 'Offline checks verify delivery records.'],
        },
        geoLabels: ['Constitution', 'Workflow', 'Record Guides', 'Tooling & Profiles'],
        geoMeta: ['Core charter', '4 risk tiers', '18 guides', '4 scripts'],
      },
      routerTitle: 'Scale the anchors to the fall.',
      routerLead: 'Pick a realistic task or toggle its risk signals below. Watch the cliff exposure, hammered piton stops, saved records, and offline checks adapt in lockstep.',
      presetSmall: 'Fix a sidebar icon',
      presetFeature: 'Add invoice reminders',
      presetHotfix: 'Live duplicate-email outage',
      presetProject: 'Start a new product',
      signalsTitle: 'Risk signals',
      signalsRef: 'Toggle to test',
      blueprintTitle: 'Execution & gate ledger',
      sigGreenfieldTitle: 'New standalone product or system',
      sigGreenfieldDesc: 'No established architecture, boundaries, or PRD yet.',
      sigOutageTitle: 'Live production failure + marked urgent',
      sigOutageDesc: 'Service is broken right now and recovery comes first.',
      sigSensitiveTitle: 'Touches money, auth, schema, or public contract',
      sigSensitiveDesc: 'High cost of mistake, data loss, or breaking downstream callers.',
      sigBroadTitle: 'Expands capability beyond a single local change',
      sigBroadDesc: 'Needs new acceptance scenarios or affects multiple callers.',
      specStops: 'Human stops',
      specFiles: 'Record files',
      specGate: 'Offline checker',
      proofTitle: 'Prompts hope. Offline scripts block.',
      proofLead: 'When an AI skips a reply link or leaves a review finding unaddressed, prompt rules quietly let it slide. Piton’s standard-library Python checkers inspect the actual Markdown records and exit non-zero.',
      proofPass: 'Verified delivery',
      proofPlaceholder: 'Unfilled reply placeholder',
      proofReview: 'Unresolved review finding',
      strataTitle: 'Four strata, loaded only when needed.',
      strataLead: 'An agent never dumps the entire rulebook into context. It reads the short constitution first, then pulls only the workflow page, record guide, and technology profile required for the current stage.',
      l0Name: 'Constitution',
      l0Summary: 'Core principles: burden of proof, traceability, honest failure reporting, and human-only amendments.',
      l0Detail: 'Short constitution (114 lines in EN, 116 in ZH) backed by 131 maintenance scenarios. Defines verification roles (script, review, human), exception tracking, and reversibility boundaries. AI can propose edits; only humans amend L0.',
      l1Name: 'Workflow',
      l1Summary: 'Five concise pages covering risk triage, confirmation gates, independent review, discovery, and existing-project intake.',
      l1Detail: 'Backed by 103 scenarios. Covers inspecting an existing repo’s goals before coding, fresh-context independent review with concrete counterexamples, and urgent hotfix recovery plus 24-hour backfill.',
      l2Name: 'Record Guides',
      l2Summary: 'Eighteen field guides with exact required fields and minimal examples, leaving zero guesswork on what to write.',
      l2Detail: 'Every guide stays strictly length-budgeted and uses the same balance-reminder case study end to end, aligned field-for-field with locales/en.json and locales/zh.json.',
      l3Name: 'Tooling & Profiles',
      l3Summary: 'Safe hash-tracked installer, four offline Python checkers, 14 official-source tech profiles, and bilingual Agent Skills.',
      l3Detail: 'Runs anywhere Python 3 exists with zero pip packages and zero Node build. Safe --upgrade preserves local edits and never overwrites status.md or task history.',
      caseTitle: 'One ascent from idea to phase two: Balance Reminder',
      caseLead: 'A freelance photographer who doesn’t write code starts with one sentence: “Automatically remind clients with unpaid balances.” Every Piton guide shares this single working timeline.',
      caseLink: 'Read full case study →',
      case1Stage: '01 · Discovery',
      case1Title: 'Plain-language intake',
      case1Body: 'AI adapts questions to non-technical experience and turns “late clients” into evidence: 4 of 6 closed shoots overdue past 7 days.',
      case2Stage: '02 · Scope lock',
      case2Title: 'Confirmed scope',
      case2Body: 'Human locks the first version: email reminder one day before due date, explicit exclusions, and verifiable empty-email failure scenarios.',
      case3Stage: '03 · Fresh review',
      case3Title: 'Fresh review catches the bug',
      case3Body: 'An independent reviewer with zero implementation context finds that whitespace-only email cells aren’t skipped. Fixed and re-verified.',
      case4Stage: '04 · Hotfix',
      case4Title: 'Calm hotfix recovery',
      case4Body: 'Manual script rerun sends duplicate reminders to 3 clients. Piton pauses sending first, logs recovery, and tracks the 24-hour backfill.',
      case5Stage: '05 · Phase two',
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
          exposure: 'LOW EXPOSURE · 15M LEDGE',
          isZero: true,
          rationale: 'Local, easily reversible, and touches no sensitive boundaries. Piton stays out of your way: ship fast, log before/after evidence, and leave a clean audit trail.',
          nodes: [
            { label: 'Assess', sub: 'One-line reason', state: 'flow', link: 'files', tip: 'Logs a quick scope note in status & task file' },
            { label: 'Confirm', sub: 'Skipped (low risk)', state: 'idle', link: 'stops', tip: 'No pre-code stop — proceed immediately' },
            { label: 'Build', sub: 'Local edit', state: 'flow', link: 'files', tip: 'Small reversible edit inside one area' },
            { label: 'Review', sub: 'Post-hoc audit', state: 'idle', link: 'stops', tip: 'Reviewed asynchronously after shipping' },
            { label: 'Deliver', sub: 'Before / after', state: 'flow', link: 'gate', tip: 'Verified offline by check_small_change.py' },
          ],
          stops: ['No pre-code interruption', 'Lightweight post-hoc audit', 'Exception entry only when a rule is bypassed'],
          files: ['piton/status.md', 'piton/tasks/<id>.md'],
          gate: ['check_small_change.py', 'Verifies scope rationale, before/after evidence, and overview sync'],
        },
        hotfix: {
          name: 'Hotfix',
          badge: 'Notify first · 24h backfill',
          exposure: 'URGENT OVERHANG · 90M RESCUE',
          isZero: false,
          rationale: 'Production is failing right now. Piton never blocks recovery with paperwork: send a brief pre-fix notice, stop the bleeding first, then report recovery and close missing evidence within 24 hours.',
          nodes: [
            { label: 'Notify', sub: 'Brief notice', state: 'anchored', link: 'stops', tip: 'Anchor 1 — short pre-fix heads-up before touching prod' },
            { label: 'Recover', sub: 'Rollback / fix', state: 'flow', link: 'files', tip: 'Restore service immediately without ceremony' },
            { label: 'Report', sub: 'Recovery log', state: 'anchored', link: 'files', tip: 'Anchor 2 — immediate incident & impact summary' },
            { label: 'Backfill', sub: '24h deadline', state: 'anchored', link: 'stops', tip: 'Anchor 3 — close skipped tests & docs within 24h' },
            { label: 'Close', sub: 'Backfill check', state: 'flow', link: 'gate', tip: 'Verified offline by check_hotfix_records.py' },
          ],
          stops: ['Brief pre-fix notification', 'Immediate post-recovery report', 'Backfill missing evidence within 24 hours'],
          files: ['piton/tasks/<id>.md', 'piton/tasks/<id>/recovery-report.md', 'piton/status.md'],
          gate: ['check_hotfix_records.py', 'Flags any overdue 24h backfill items automatically'],
        },
        feature: {
          name: 'New feature',
          badge: '1 human stop + fresh review',
          exposure: 'MODERATE WALL · 60M PITCH',
          isZero: false,
          rationale: 'Expands capability or touches a sensitive boundary. Piton drives one piton before coding (confirming scope and failure scenarios), then requires a fresh-context independent review before delivery.',
          nodes: [
            { label: 'Assess', sub: 'Goals & scope', state: 'flow', link: 'files', tip: 'Reads existing project context before proposing edits' },
            { label: 'Confirm', sub: 'Spec + scenarios', state: 'anchored', link: 'stops', tip: 'Anchor 1 — human approves scope & failure cases pre-code' },
            { label: 'Build', sub: 'Small loops', state: 'flow', link: 'files', tip: 'Ships incrementally against the agreed scenarios' },
            { label: 'Review', sub: 'Fresh context', state: 'anchored', link: 'stops', tip: 'Anchor 2 — clean-context reviewer hunts real edge cases' },
            { label: 'Deliver', sub: 'Offline check', state: 'flow', link: 'gate', tip: 'Verified offline by check_feature_records.py' },
          ],
          stops: ['1 pre-code gate: confirm spec & failure scenarios', 'Fresh-context independent review before shipping', 'Every review finding resolved with verification link'],
          files: ['piton/tasks/<id>/specification.md', 'piton/tasks/<id>/scenarios.md', 'piton/tasks/<id>/confirmations/1.md'],
          gate: ['check_feature_records.py', 'Blocks delivery if reply links or review fixes are missing'],
        },
        project: {
          name: 'New project',
          badge: '3 human stops + fresh review',
          exposure: 'BIG WALL · 120M MULTI-PITCH',
          isZero: false,
          rationale: 'A brand-new product or standalone system. Piton places three explicit anchors before major investment—tier sign-off, product intent & boundaries, and key technology trade-offs—so architecture never drifts.',
          nodes: [
            { label: 'Tier', sub: 'Gate 1 · Fit', state: 'anchored', link: 'stops', tip: 'Anchor 1 — agree on project-level rigor up front' },
            { label: 'Intent', sub: 'Gate 2 · PRD', state: 'anchored', link: 'stops', tip: 'Anchor 2 — lock user goals, boundaries, and non-goals' },
            { label: 'Tech', sub: 'Gate 3 · Trade-offs', state: 'anchored', link: 'files', tip: 'Anchor 3 — approve key architecture & stack decisions' },
            { label: 'Review', sub: 'Fresh context', state: 'anchored', link: 'stops', tip: 'Anchor 4 — independent reviewer verifies implementation' },
            { label: 'Deliver', sub: 'Full traceability', state: 'flow', link: 'gate', tip: 'Verified offline by discovery & feature checkers' },
          ],
          stops: ['Gate 1: Confirm project tier', 'Gate 2: Approve goals, boundaries & PRD', 'Gate 3: Sign off key tech trade-offs + fresh review'],
          files: ['piton/project.md & overview.md', 'piton/tasks/<id>/confirmations/{tier,intent,tech}.md', 'piton/traceability.md'],
          gate: ['check_discovery_records.py', 'Verifies PRD, tech trade-offs, and end-to-end traceability'],
        },
      },
      proofs: {
        pass: {
          file: 'piton/tasks/1/confirmations/1.md',
          rule: 'Confirmation & Review',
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
            { text: 'PASS | Task records and overview index (1 checked)', cls: 'is-pass' },
            { text: 'PASS | Gate materials and human replies (1 checked)', cls: 'is-pass' },
            { text: 'PASS | Review outcomes and issue dispositions (1 checked)', cls: 'is-pass' },
            { text: 'PASS | Main goal and milestones (1 checked)', cls: 'is-pass' },
          ],
          takeaway: 'Every linked reply, version stamp, and review disposition resolves locally. Delivery is backed by verifiable evidence, not agent self-reporting.',
        },
        placeholder: {
          file: 'piton/tasks/1/confirmations/1.md',
          rule: 'Confirmation Gate',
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
            { text: 'PASS | Task records and overview index (1 checked)', cls: 'is-pass' },
            { text: 'FAIL | Gate materials and human replies', cls: 'is-fail' },
            { text: '  - Q1 in confirmations/1.md: cannot parse link <TODO: relative-path>', cls: 'is-detail' },
            { text: '  - Gate is marked "Confirmed" without a valid human reply link', cls: 'is-detail' },
          ],
          takeaway: 'Even if an AI edits Gate status to “Confirmed”, leaving an unfilled <TODO: ...> placeholder fails the offline check with exit code 1.',
        },
        review: {
          file: 'piton/tasks/1/reviews/outcome.md',
          rule: 'Independent Review',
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
            { text: 'PASS | Gate materials and human replies (1 checked)', cls: 'is-pass' },
            { text: 'FAIL | Review outcomes and issue dispositions', cls: 'is-fail' },
            { text: '  - Issue 1 in reviews/outcome.md is marked "Fixed" and needs a "Verification link"', cls: 'is-detail' },
            { text: '  - Delivery blocked until re-verification evidence is linked', cls: 'is-detail' },
          ],
          takeaway: 'Writing “Fixed” in prose isn’t enough: the checker requires an addressable verification link for every review finding marked resolved.',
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
        imageLabel: '手绘岩钉的四部件解剖图',
        modeLabel: '组装视图',
        partsLabel: '聚焦单件',
        assembled: '完整',
        exploded: '拆解',
        status: {
          assembled: '已组装 · 4 部件',
          exploded: '已拆解 · 4 部件',
          opening: '正在拆解…',
          closing: '正在归位…',
          focusing: '正在聚焦…',
          isolated: '单件聚焦',
        },
        readouts: {
          assembled: ['完整', '四层共同构成一套工作流。'],
          exploded: ['拆解', '选一层查看它的作用。'],
          l0: ['L0 锻钢钉身', '宪法规定基本准则。'],
          l1: ['L1 铁锈钉眼', '工作流按风险设置确认关口。'],
          l2: ['L2 锁扣快挂', '记录范式明确需要留存的证据。'],
          l3: ['L3 石灰岩', '离线脚本校验交付记录。'],
        },
        geoLabels: ['宪法（道）', '流程（法）', '范式（术）', '落地（器）'],
        geoMeta: ['核心原则', '4 档风险流', '18 份范式', '4 个脚本'],
      },
      routerTitle: '按坠落风险，只在必要处打钉。',
      routerLead: '点一个典型任务或拨动下方的风险开关，直接看岩壁落差、需要打钉停顿的关口、落盘文件和离线检查如何同步变化。',
      presetSmall: '改侧边栏图标',
      presetFeature: '新增尾款提醒功能',
      presetHotfix: '线上重复发邮件事故',
      presetProject: '从零做一个新产品',
      signalsTitle: '风险信号开关',
      signalsRef: '拨动开关实时联动',
      blueprintTitle: '落盘与门禁清单',
      sigGreenfieldTitle: '新建独立产品或完整系统',
      sigGreenfieldDesc: '尚未定型架构、产品边界或需求文档（PRD）。',
      sigOutageTitle: '线上已有故障，且明确标记为紧急',
      sigOutageDesc: '业务已经受损，必须先止血恢复而不是先写长文档。',
      sigSensitiveTitle: '涉及资金、权限、数据结构或对外契约',
      sigSensitiveDesc: '一旦改错代价高、难以回滚，或会影响下游调用方。',
      sigBroadTitle: '扩展系统能力或影响超出单一局部',
      sigBroadDesc: '需要新增验收场景，或会波及多个调用方。',
      specStops: '人工介入关口',
      specFiles: '落盘记录文件',
      specGate: '离线校验脚本',
      proofTitle: '提示词只能寄望，离线脚本负责拦截。',
      proofLead: '当 AI 漏填确认答复链接，或把评审问题随口标成「已修复」却没附验证证据时，纯提示词很容易放行。Piton 自带纯标准库校验脚本，直接检查 Markdown 记录并以非零退出码拦截。',
      proofPass: '证据完整的交付',
      proofPlaceholder: '残留答复占位符',
      proofReview: '评审问题缺复核链接',
      strataTitle: '道、法、术、器四层，按阶段按需加载。',
      strataLead: 'AI 不会把整本规范一次性塞进上下文。它只先读 116 行宪法，再按当前阶段读取对应的流程页、记录范式与技术选型条目。',
      l0Name: '宪法（道）',
      l0Summary: '底线原则：举证责任、全链路可溯源、失败不遮掩，且宪法只由人修订。',
      l0Detail: '正文 116 行，由 131 个维护场景支撑。明确脚本检查、独立评审与人工拍板的边界、例外登记与高风险操作确认；AI 只能提议，绝不能擅自修改 L0。',
      l1Name: '流程（法）',
      l1Summary: '5 页精炼流程，覆盖风险定档、确认关口、独立评审、需求梳理与已有项目接手。',
      l1Detail: '由 103 个场景支撑。涵盖接手已有项目先对齐目标、评审需求合理性再写代码，新上下文独立评审用具体反例挑错，以及线上事故先止血、24 小时内追补证据。',
      l2Name: '范式（术）',
      l2Summary: '18 页记录范式，每页只写必填栏目与最小示例，彻底消除「记录该怎么写」的猜测。',
      l2Detail: '严格控制篇幅预算，全套 18 页共用同一个「尾款提醒」真实时间线示例，所有栏目名与 locales/zh.json / locales/en.json 一一对应。',
      l3Name: '落地（器）',
      l3Summary: '带哈希清单的安全升级安装器、4 个离线校验脚本、14 项官方来源选型条目与双语 Skill。',
      l3Detail: '只要有 Python 3 即可运行，零三方依赖、无需 Node 构建。--upgrade 升级托管规则时绝不覆盖 status.md 及本地改过的文件。',
      caseTitle: '一条从想法走到二期的真实路线：尾款提醒',
      caseLead: '小林是没写过代码的独立摄影师，她的起点只有一句话：「我想让到期没付尾款的客户自动收到提醒。」Piton 全套范式共用这条完整时间线。',
      caseLink: '阅读完整案例时间线 →',
      case1Stage: '01 · 需求梳理',
      case1Title: '白话梳理需求',
      case1Body: 'AI 按非技术背景调整问法，把模糊烦恼落成事实证据：近 3 个月 6 单里有 4 单逾期超过 7 天。',
      case2Stage: '02 · 范围确认',
      case2Title: '停下确认范围',
      case2Body: '小林亲手敲定首版边界：到期前一天发邮件提醒、写明排除项，以及「邮箱为空时跳过」的失败场景。',
      case3Stage: '03 · 独立评审',
      case3Title: '独立评审抓出隐患',
      case3Body: '不参与实现的独立评审 AI 发现：邮箱栏仅含空格时不会跳过而触发异常。修复后重新验证。',
      case4Stage: '04 · 事故止血',
      case4Title: '事故冷静恢复',
      case4Body: '手动重跑脚本导致 3 位客户收到重复提醒。先暂停发送止血、登记恢复报告，24 小时内追补日志。',
      case5Stage: '05 · 二期迭代',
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
          exposure: '低落差 · 15M 缓坡微调',
          isZero: true,
          rationale: '局部改动、可独立验证且未触碰任何高风险边界。Piton 不额外增加流程阻力：直接改完，留下改前改后证据供事后审计。',
          nodes: [
            { label: '定档', sub: '一句话理由', state: 'flow', link: 'files', tip: '在总览与任务记录留一句话范围说明' },
            { label: '确认', sub: '跳过（低风险）', state: 'idle', link: 'stops', tip: '编码前无需停顿，直接推进' },
            { label: '实现', sub: '局部修改', state: 'flow', link: 'files', tip: '在局部范围完成可回滚改动' },
            { label: '评审', sub: '事后抽查', state: 'idle', link: 'stops', tip: '改完后异步留痕供抽查' },
            { label: '交付', sub: '改前改后证据', state: 'flow', link: 'gate', tip: '由 check_small_change.py 离线核验' },
          ],
          stops: ['实现前不打断用户', '事后抽查留痕审计', '仅打破硬性约束时登记例外'],
          files: ['piton/status.md', 'piton/tasks/<编号>.md'],
          gate: ['check_small_change.py', '自动核验定档理由、改前改后证据与总览同步'],
        },
        hotfix: {
          name: '紧急修复',
          badge: '先告知止血 · 24h 追补',
          exposure: '高危仰角 · 90M 应急止血',
          isZero: false,
          rationale: '线上已出故障且标记紧急。Piton 绝不用文档卡住止血：事前简短告知，立刻回滚或修复，恢复后马上报告并在 24 小时内补齐缺项证据。',
          nodes: [
            { label: '告知', sub: '事前简报', state: 'anchored', link: 'stops', tip: '保护点 1 — 动线上前先简短同步止血方案' },
            { label: '恢复', sub: '回滚或止血', state: 'flow', link: 'files', tip: '跳过长文档，第一时间恢复线上服务' },
            { label: '报告', sub: '恢复记录', state: 'anchored', link: 'files', tip: '保护点 2 — 恢复后立刻写明影响与处理经过' },
            { label: '追补', sub: '24 小时期限', state: 'anchored', link: 'stops', tip: '保护点 3 — 24 小时内补齐测试与缺失确认' },
            { label: '闭环', sub: '追补核验', state: 'flow', link: 'gate', tip: '由 check_hotfix_records.py 拦截超期未补项' },
          ],
          stops: ['修复前简短告知', '恢复后立即提交恢复报告', '24 小时内追补缺项并补确认'],
          files: ['piton/tasks/<编号>.md', 'piton/tasks/<编号>/recovery-report.md', 'piton/status.md'],
          gate: ['check_hotfix_records.py', '自动对超期未补的 24 小时缺项报警'],
        },
        feature: {
          name: '新功能',
          badge: '1 次人工停顿 + 独立评审',
          exposure: '陡壁攀登 · 60M 风险落差',
          isZero: false,
          rationale: '扩展系统能力或触及高风险边界。实现前停一次确认规格增量与失败场景，完工后交给无实现上下文的独立评审，逐项处置问题后方可交付。',
          nodes: [
            { label: '评估', sub: '对齐目标', state: 'flow', link: 'files', tip: '先读懂已有项目目标与约束，避免盲改' },
            { label: '确认', sub: '规格与场景', state: 'anchored', link: 'stops', tip: '保护点 1 — 编码前停下由人拍板范围与异常场景' },
            { label: '实现', sub: '小闭环推进', state: 'flow', link: 'files', tip: '按确认好的场景分小步推进实现' },
            { label: '评审', sub: '新上下文挑错', state: 'anchored', link: 'stops', tip: '保护点 2 — 独立新会话用具体反例查漏' },
            { label: '交付', sub: '脚本校验', state: 'flow', link: 'gate', tip: '由 check_feature_records.py 离线拦截缺项' },
          ],
          stops: ['实现前停 1 次：确认规格范围与异常场景', '交付前由独立新会话评审挑错', '每条评审意见必须附修复与验证链接'],
          files: ['piton/tasks/<编号>/specification.md', 'piton/tasks/<编号>/scenarios.md', 'piton/tasks/<编号>/confirmations/1.md'],
          gate: ['check_feature_records.py', '缺确认答复链接或评审验证证据时直接阻断交付'],
        },
        project: {
          name: '新项目',
          badge: '3 次人工停顿 + 独立评审',
          exposure: '大岩壁多段 · 120M 全局高风险',
          isZero: false,
          rationale: '从零起步的独立产品或系统。在大规模编码前依次打下三颗保护点：档位确认、意图与边界（PRD）、关键技术选型，确保方向始终由你掌控。',
          nodes: [
            { label: '定档', sub: '关口 1 · 档位', state: 'anchored', link: 'stops', tip: '保护点 1 — 确认按新项目完整节奏推进' },
            { label: '边界', sub: '关口 2 · PRD', state: 'anchored', link: 'stops', tip: '保护点 2 — 敲定目标用户、核心功能与不做项' },
            { label: '选型', sub: '关口 3 · 取舍', state: 'anchored', link: 'files', tip: '保护点 3 — 确认关键架构与技术栈权衡' },
            { label: '评审', sub: '独立上下文', state: 'anchored', link: 'stops', tip: '保护点 4 — 独立评审核验实现与边界一致' },
            { label: '交付', sub: '全链路追溯', state: 'flow', link: 'gate', tip: '由需求与功能双脚本离线核验全链路记录' },
          ],
          stops: ['关口 1：确认新项目档位', '关口 2：确认目标、边界与需求文档（PRD）', '关口 3：确认关键技术选型 + 独立评审'],
          files: ['piton/project.md 与 overview.md', 'piton/tasks/<编号>/confirmations/{tier,intent,tech}.md', 'piton/traceability.md'],
          gate: ['check_discovery_records.py', '自动核验需求边界、关键选型记录与全链路追溯'],
        },
      },
      proofs: {
        pass: {
          file: 'piton/tasks/1/confirmations/1.md',
          rule: '确认与评审校验',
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
            { text: '通过｜任务记录与总览索引（检查 1 项）', cls: 'is-pass' },
            { text: '通过｜确认关口的材料与人工答复（检查 1 项）', cls: 'is-pass' },
            { text: '通过｜评审结论与问题处置（检查 1 项）', cls: 'is-pass' },
            { text: '通过｜主线目标与小闭环（检查 1 项）', cls: 'is-pass' },
          ],
          takeaway: '答复链接、版本标识与评审处置全部可在本地解析命中。交付由客观脚本证明，而不是靠 AI 自报「应该没问题」。',
        },
        placeholder: {
          file: 'piton/tasks/1/confirmations/1.md',
          rule: '确认关口校验',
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
            { text: '通过｜任务记录与总览索引（检查 1 项）', cls: 'is-pass' },
            { text: '失败｜确认关口的材料与人工答复', cls: 'is-fail' },
            { text: '  - confirmations/1.md 的 Q1：链接 <待填：相对路径> 无法解析', cls: 'is-detail' },
            { text: '  - 关口标为「已确认」，但缺少有效的人工答复链接', cls: 'is-detail' },
          ],
          takeaway: '即使 AI 把关口状态改成了「已确认」，只要答复链接仍是未填写的模板占位，离线检查脚本就会直接以退出码 1 拦截。',
        },
        review: {
          file: 'piton/tasks/1/reviews/outcome.md',
          rule: '独立评审校验',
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
            { text: '通过｜确认关口的材料与人工答复（检查 1 项）', cls: 'is-pass' },
            { text: '失败｜评审结论与问题处置', cls: 'is-fail' },
            { text: '  - reviews/outcome.md 问题第 1 条标为「已修复」，缺「验证链接」', cls: 'is-detail' },
            { text: '  - 未附复核验证证据前拦截交付', cls: 'is-detail' },
          ],
          takeaway: '口头写一句「已修复」不算数：离线脚本要求每条标为已修复的评审问题必须指向可打开的验证记录链接。',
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

  const WALL_NODE_X = [146, 360, 580, 800, 1020];
  const WALL_PROFILES = {
    small:   [264, 258, 252, 246, 240],
    feature: [250, 214, 184, 156, 134],
    hotfix:  [246, 178, 154, 132, 112],
    project: [262, 212, 162, 118, 86],
  };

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

  function detectInitialTier() {
    try {
      const t = (new URLSearchParams(window.location.search).get('tier') || '').toLowerCase();
      if (PRESETS[t]) return t;
    } catch {
      // Ignore
    }
    return 'feature';
  }

  const initialTier = detectInitialTier();
  const state = {
    lang: detectInitialLang(),
    starter: 'prompt',
    signals: { ...PRESETS[initialTier] },
    selectedStation: 1,
    proof: 'pass',
    activeStratum: 0,
  };

  const wallMotion = {
    currentY: [...WALL_PROFILES[initialTier]],
    targetY: [...WALL_PROFILES[initialTier]],
    frame: 0,
    last: 0,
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

  function drawBelayWallGeometry(ys, tier) {
    const [y0, y1, y2, y3, y4] = ys;
    const leftEdgeY = Math.min(282, y0 + 14);
    const rightEdgeY = Math.max(70, y4 - 10);
    const ridgePts = `M 56 ${leftEdgeY.toFixed(1)} L ${WALL_NODE_X[0]} ${y0.toFixed(1)} L ${WALL_NODE_X[1]} ${y1.toFixed(1)} L ${WALL_NODE_X[2]} ${y2.toFixed(1)} L ${WALL_NODE_X[3]} ${y3.toFixed(1)} L ${WALL_NODE_X[4]} ${y4.toFixed(1)} L 1096 ${rightEdgeY.toFixed(1)}`;
    const fillPath = `${ridgePts} L 1096 326 L 56 326 Z`;

    const backPath = `M 56 326 L 56 ${(leftEdgeY - 18).toFixed(1)} L 290 ${(y1 - 20).toFixed(1)} L 560 ${(y2 - 22).toFixed(1)} L 830 ${(y3 - 24).toFixed(1)} L 1096 ${(rightEdgeY - 18).toFixed(1)} L 1096 326 Z`;
    const strataA = `M 56 ${(leftEdgeY + 26).toFixed(1)} L 360 ${(y1 + 36).toFixed(1)} L 740 ${(y3 + 42).toFixed(1)} L 1096 ${(rightEdgeY + 46).toFixed(1)}`;
    const strataB = `M 200 326 L 580 ${(y2 + 78).toFixed(1)} L 900 ${(y4 + 86).toFixed(1)} L 1096 ${(rightEdgeY + 92).toFixed(1)}`;

    document.getElementById('cliff-back').setAttribute('d', backPath);
    document.getElementById('cliff-fill').setAttribute('d', fillPath);
    document.getElementById('cliff-hatch').setAttribute('d', fillPath);
    document.getElementById('cliff-ridge').setAttribute('d', ridgePts);
    document.getElementById('cliff-strata-a').setAttribute('d', strataA);
    document.getElementById('cliff-strata-b').setAttribute('d', strataB);

    tier.nodes.forEach((node, idx) => {
      const x = WALL_NODE_X[idx];
      const y = ys[idx];
      const group = document.querySelector(`.pitch-node[data-node="${idx}"]`);
      if (group) group.setAttribute('transform', `translate(${x}, ${y.toFixed(1)})`);
      const zone = document.getElementById(`fall-zone-${idx}`);
      if (zone) {
        zone.setAttribute('x', String(x - 14));
        zone.setAttribute('y', y.toFixed(1));
        zone.setAttribute('height', Math.max(0, 326 - y).toFixed(1));
        zone.classList.toggle('is-visible', node.state === 'anchored');
      }
    });

    for (let idx = 0; idx < 4; idx += 1) {
      const path = document.getElementById(`rope-seg-${idx}`);
      if (!path) continue;
      const a = tier.nodes[idx].state;
      const b = tier.nodes[idx + 1].state;
      const isTaut = a === 'anchored' || b === 'anchored';
      const isIdle = a === 'idle' || b === 'idle';
      const x1 = WALL_NODE_X[idx];
      const y1p = ys[idx];
      const x2 = WALL_NODE_X[idx + 1];
      const y2p = ys[idx + 1];
      const mx = (x1 + x2) / 2;
      const my = (y1p + y2p) / 2 + (isIdle ? 24 : 0);
      path.setAttribute('d', `M ${x1} ${y1p.toFixed(1)} Q ${mx.toFixed(1)} ${my.toFixed(1)}, ${x2} ${y2p.toFixed(1)}`);
      path.classList.toggle('is-taut', isTaut);
      path.classList.toggle('is-flow', !isTaut && !isIdle);
    }
  }

  function animateBelayWall(tierKey) {
    const target = WALL_PROFILES[tierKey];
    wallMotion.targetY = [...target];
    const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const tier = I18N[state.lang].tiers[tierKey];
    if (reduced) {
      if (wallMotion.frame) {
        cancelAnimationFrame(wallMotion.frame);
        wallMotion.frame = 0;
      }
      wallMotion.currentY = [...target];
      drawBelayWallGeometry(wallMotion.currentY, tier);
      return;
    }
    if (wallMotion.frame) return;
    wallMotion.last = performance.now();
    const step = (now) => {
      wallMotion.frame = 0;
      const dt = Math.min((now - wallMotion.last) / 1000, 1 / 30);
      wallMotion.last = now;
      const alpha = 1 - Math.exp(-dt / 0.14);
      let moving = false;
      for (let i = 0; i < 5; i += 1) {
        const diff = wallMotion.targetY[i] - wallMotion.currentY[i];
        if (Math.abs(diff) > 0.25) {
          wallMotion.currentY[i] += diff * alpha;
          moving = true;
        } else {
          wallMotion.currentY[i] = wallMotion.targetY[i];
        }
      }
      const activeTier = I18N[state.lang].tiers[computeTier(state.signals)];
      drawBelayWallGeometry(wallMotion.currentY, activeTier);
      if (moving) wallMotion.frame = requestAnimationFrame(step);
    };
    wallMotion.frame = requestAnimationFrame(step);
  }

  function renderRouter(keepStation = false) {
    const tierKey = computeTier(state.signals);
    const tier = I18N[state.lang].tiers[tierKey];

    const inst = document.getElementById('belay-instrument');
    if (inst) inst.dataset.tier = tierKey;

    document.getElementById('route-tier-name').textContent = tier.name;
    document.getElementById('route-exposure-tag').textContent = tier.exposure;
    const badge = document.getElementById('route-stop-badge');
    badge.textContent = tier.badge;
    badge.classList.toggle('is-zero', Boolean(tier.isZero));
    document.getElementById('route-rationale').textContent = tier.rationale;

    if (!keepStation) {
      const firstAnchored = tier.nodes.findIndex((n) => n.state === 'anchored');
      state.selectedStation = firstAnchored >= 0 ? firstAnchored : 4;
    }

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

    tier.nodes.forEach((node, idx) => {
      const group = document.querySelector(`.pitch-node[data-node="${idx}"]`);
      if (!group) return;
      group.classList.toggle('is-anchored', node.state === 'anchored');
      group.classList.toggle('is-flow', node.state === 'flow');
      group.classList.toggle('is-idle', node.state === 'idle');
      group.classList.toggle('is-selected', idx === state.selectedStation);
      const lbl = group.querySelector(`[data-node-label="${idx}"]`);
      const sub = group.querySelector(`[data-node-sub="${idx}"]`);
      if (lbl) lbl.textContent = node.label;
      if (sub) sub.textContent = node.sub;
    });

    const activeNode = tier.nodes[state.selectedStation] || tier.nodes[0];
    const tip = document.getElementById('station-tip');
    if (tip) tip.textContent = activeNode.tip;

    document.querySelectorAll('[data-ledger-row]').forEach((row) => {
      row.classList.toggle('is-linked', row.dataset.ledgerRow === activeNode.link);
    });

    drawBelayWallGeometry(wallMotion.currentY, tier);
    animateBelayWall(tierKey);

    const fillList = (id, items, mode) => {
      const ul = document.getElementById(id);
      ul.replaceChildren();
      items.forEach((text, i) => {
        const li = document.createElement('li');
        if (mode === 'all' || (mode === 'first' && i === 0)) {
          const code = document.createElement('code');
          code.className = 'spec-code';
          code.setAttribute('translate', 'no');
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

  const specimenGeometry = {
    // The pivots are the measured centroids of each vector's painted silhouette.
    l0: { pivot: [139, 169], offset: [0, -2, 0], scale: 1.14, leader: [134, 128], labelX: 128, side: -1 },
    l1: { pivot: [200, 54], offset: [18, -26, 0], scale: 1.12, focusY: 10, leader: [230, 28], labelX: 375, side: 1 },
    l2: { pivot: [227, 106], offset: [46, 8, 6], scale: 1.14, leader: [251, 118], labelX: 426, side: 1 },
    l3: { pivot: [136, 228], offset: [-10, 26, 0], scale: 1.10, leader: [30, 278], labelX: 68, side: -1 },
  };
  const openingOrder = ['l2', 'l1', 'l0', 'l3'];
  const closingOrder = [...openingOrder].reverse();
  const assembledPose = [0, 0, 0, 1, 1];
  const stiffness = 68;
  const drag = 13.8;
  const settleThreshold = 5e-4;

  function specimenPose(part, view) {
    if (view === 'assembled') return assembledPose;
    const { offset: [x, y, angle], scale, focusY = 0 } = specimenGeometry[part];
    if (view === part) return [x, y + focusY, angle, scale, 1];
    return [x, y, angle, 1, view === 'exploded' ? 1 : 0.16];
  }

  function advanceSpecimenPart(part, dt) {
    if (part.settled) return;
    const activeTime = Math.max(0, dt - part.delay);
    part.delay = Math.max(0, part.delay - dt);
    if (!activeTime) return;

    const step = activeTime / 4;
    part.values.forEach((value, i) => {
      let speed = part.velocity[i];
      for (let substep = 0; substep < 4; substep += 1) {
        speed += (stiffness * (part.target[i] - value) - drag * speed) * step;
        value += speed * step;
      }
      part.values[i] = value;
      part.velocity[i] = speed;
    });

    part.settled = part.values.every((value, i) =>
      Math.abs(value - part.target[i]) < settleThreshold && Math.abs(part.velocity[i]) < settleThreshold);
    if (part.settled) {
      part.values = [...part.target];
      part.velocity.fill(0);
    }
  }

  function drawSpecimenPart(part, progress) {
    const [tx, ty, rot, scale, opacity] = part.values;
    const { pivot: [cx, cy], leader: [lx, ly], labelX, side } = part.geometry;
    const { node, leader, label } = part;
    if (tx === 0 && ty === 0 && rot === 0 && scale === 1) {
      node.removeAttribute('transform');
    } else {
      node.setAttribute('transform', `translate(${tx} ${ty}) translate(${cx} ${cy}) rotate(${rot}) scale(${scale}) translate(${-cx} ${-cy})`);
    }
    node.setAttribute('opacity', opacity);
    const ghost = Math.max(0, Math.min(1, (1 - opacity) / 0.84));
    const lift = Math.max(0, Math.min(1, (scale - 1) / 0.14));
    node.style.filter = ghost > 0.001 || lift > 0.001
      ? `grayscale(${ghost}) drop-shadow(0 2px 2px rgb(17 24 39 / ${lift * 0.22}))`
      : '';

    const radians = rot * Math.PI / 180;
    const dx = scale * (lx - cx);
    const dy = scale * (ly - cy);
    const endX = 80 + tx + cx + dx * Math.cos(radians) - dy * Math.sin(radians);
    const endY = 32 + ty + cy + dx * Math.sin(radians) + dy * Math.cos(radians);
    const x = labelX + tx * 0.16;
    const startX = x - side * 6;
    const elbowX = x - side * 17;
    const y = endY + (part.id === 'l3' ? -4 : 0);
    leader.setAttribute('d', `M${startX} ${y} H${elbowX} L${endX} ${endY}`);
    leader.setAttribute('opacity', progress * opacity);
    label.setAttribute('x', x);
    label.setAttribute('y', y);
    label.setAttribute('opacity', progress * opacity);
  }

  function initSpecimen() {
    const stage = document.getElementById('specimen-stage');
    const svg = stage.querySelector('.piton-specimen');
    const axes = svg.querySelector('.explosion-axes');
    const leaders = svg.querySelector('.specimen-leaders');
    const labels = svg.querySelector('.specimen-labels');
    const status = document.getElementById('specimen-status-tag');
    const readout = document.getElementById('specimen-readout');
    const modes = stage.querySelector('.specimen-modes');
    const selectors = stage.querySelector('.specimen-part-tabs');
    const buttons = [...stage.querySelectorAll('[data-specimen-view]')];
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
    const queryView = new URLSearchParams(window.location.search).get('view');
    let view = buttons.some((btn) => btn.dataset.specimenView === queryView) ? queryView : 'assembled';
    let baseView = view === 'assembled' ? 'assembled' : 'exploded';
    let visible = !('IntersectionObserver' in window);
    let frame = 0;
    let last = 0;

    const parts = Object.fromEntries(openingOrder.map((id) => {
      const target = specimenPose(id, view);
      return [id, {
        id, target, values: [...target], velocity: [0, 0, 0, 0, 0], delay: 0, settled: true,
        geometry: specimenGeometry[id],
        node: document.getElementById(`piton-part-${id}`),
        leader: svg.querySelector(`[data-leader="${id}"]`),
        label: svg.querySelector(`[data-callout="${id}"]`),
      }];
    }));
    const allParts = Object.values(parts);
    const separationSquared = allParts.reduce((total, { geometry: { offset: [x, y] } }) => total + x * x + y * y, 0);
    const moving = () => allParts.some((part) => !part.settled);

    function renderStatus() {
      const spec = I18N[state.lang].specimen;
      const phase = view === 'assembled' ? 'closing' : view === 'exploded' ? 'opening' : 'focusing';
      const text = moving()
        ? spec.status[phase]
        : spec.status[view] || `${spec.status.isolated} · ${spec.readouts[view][0]}`;
      if (status.textContent !== text) status.textContent = text;
    }

    function render() {
      const spec = I18N[state.lang].specimen;
      svg.setAttribute('aria-label', spec.imageLabel);
      modes.setAttribute('aria-label', spec.modeLabel);
      selectors.setAttribute('aria-label', spec.partsLabel);
      buttons.forEach((btn) => {
        const id = btn.dataset.specimenView;
        btn.setAttribute('aria-pressed', String(id === view));
        if (parts[id]) btn.setAttribute('aria-label', spec.readouts[id][0]);
        else btn.textContent = spec[id];
      });
      const [heading, description] = spec.readouts[view];
      const strong = document.createElement('strong');
      strong.textContent = heading;
      readout.replaceChildren(strong, ` ${description}`);
      renderStatus();
    }

    function draw() {
      // Project live travel onto the separation vectors so reversal also reverses the fade.
      const distance = allParts.reduce((total, { geometry: { offset: [x, y] }, values: [tx, ty] }) =>
        total + x * tx + y * ty, 0);
      const progress = Math.max(0, Math.min(1, distance / separationSquared));
      axes.setAttribute('opacity', progress * 0.85);
      leaders.setAttribute('opacity', Number(progress > 0));
      labels.setAttribute('opacity', Number(progress > 0));
      allParts.forEach((part) => drawSpecimenPart(part, progress));
      renderStatus();
    }

    function stop() {
      if (frame) cancelAnimationFrame(frame);
      frame = 0;
    }

    function tick(now) {
      frame = 0;
      const dt = Math.min((now - last) / 1000, 1 / 30);
      last = now;
      allParts.forEach((part) => advanceSpecimenPart(part, dt));
      draw();
      if (moving() && visible) frame = requestAnimationFrame(tick);
    }

    function run() {
      if (frame || !visible || !moving()) return;
      last = performance.now();
      frame = requestAnimationFrame(tick);
    }

    function settle() {
      stop();
      allParts.forEach((part) => {
        part.values = [...part.target];
        part.velocity.fill(0);
        part.delay = 0;
        part.settled = true;
      });
      draw();
    }

    function select(id) {
      if (id === view && !parts[id]) return;
      view = id === view ? baseView : id;
      if (!parts[view]) baseView = view;
      const order = view === 'assembled' ? closingOrder : openingOrder;
      let delay = 0;
      order.forEach((partId) => {
        const part = parts[partId];
        const target = specimenPose(partId, view);
        part.leader.classList.toggle('is-active', partId === view);
        part.label.classList.toggle('is-active', partId === view);
        if (target.every((value, i) => value === part.target[i])) return;
        part.target = target;
        part.settled = target.every((value, i) => value === part.values[i] && part.velocity[i] === 0);
        part.delay = delay;
        if (!part.settled) delay += 0.04;
      });
      try {
        const url = new URL(window.location.href);
        url.searchParams.set('view', view);
        window.history.replaceState(window.history.state, '', url);
      } catch {
        // Some browsers restrict history updates on file://.
      }
      render();
      if (reduced.matches) settle();
      else run();
    }

    buttons.forEach((btn) => btn.addEventListener('click', () => select(btn.dataset.specimenView)));
    allParts.forEach((part) => {
      part.node.addEventListener('click', () => select(part.id));
      part.leader.classList.toggle('is-active', part.id === view);
      part.label.classList.toggle('is-active', part.id === view);
    });
    reduced.addEventListener('change', () => {
      if (reduced.matches) settle();
    });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver((entries) => {
        visible = entries[entries.length - 1].isIntersecting;
        if (visible) run();
        else stop();
      }, { rootMargin: '120px 0px' }).observe(svg);
    }
    draw();
    return { render };
  }

  function renderStrataGeo() {
    const labels = I18N[state.lang].specimen.geoLabels;
    const metas = I18N[state.lang].specimen.geoMeta;
    document.querySelectorAll('[data-geo-label]').forEach((el) => {
      const idx = Number(el.dataset.geoLabel);
      if (labels[idx]) el.textContent = labels[idx];
    });
    document.querySelectorAll('[data-geo-meta]').forEach((el) => {
      const idx = Number(el.dataset.geoMeta);
      if (metas[idx]) el.textContent = metas[idx];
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
        renderRouter(false);
      });
    });

    document.querySelectorAll('[data-signal]').forEach((input) => {
      input.addEventListener('change', () => {
        state.signals[input.dataset.signal] = input.checked;
        renderRouter(false);
      });
    });

    document.querySelectorAll('.pitch-node').forEach((node) => {
      node.addEventListener('click', () => {
        state.selectedStation = Number(node.dataset.node);
        renderRouter(true);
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

    document.querySelectorAll('[data-geo-stratum]').forEach((band) => {
      band.addEventListener('click', () => {
        const idx = Number(band.dataset.geoStratum);
        state.activeStratum = idx;
        document.querySelectorAll('.stratum-trigger').forEach((trigger) => {
          const match = Number(trigger.dataset.stratum) === idx;
          trigger.setAttribute('aria-expanded', String(match));
          const panel = document.getElementById(trigger.getAttribute('aria-controls'));
          if (panel) panel.hidden = !match;
        });
        renderStrataGeo();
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
    specimen.render();
    renderStrataGeo();
  }

  const specimen = initSpecimen();
  bindEvents();
  renderAll();
})();
