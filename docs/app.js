(() => {
  const I18N = {
    en: {
      pageTitle: 'piton: Let AI climb fast. Never let go of the rope.',
      skip: 'Skip to content',
      navCase: 'Real story',
      navRouter: 'How it adapts',
      navProof: 'Auto-check',
      navStrata: 'Under the hood',
      heroTitle: 'Let AI climb fast.<br /><span class="hero-accent">Never let go</span> of the rope.',
      heroLead: 'Plain-language guardrails for building software with AI: turn a rough idea into clear scope, skip ceremony on tiny edits, pause before big changes, and check the work before you ship.',
      tabPrompt: 'Tell your AI',
      tabSkill: 'Add to your AI',
      tabCli: 'Add to a repo',
      heroJump: 'See a real example',
      heroMeta: 'Zero dependencies · EN & 简体中文 · MIT License',
      specimen: {
        titleTag: 'PITON · 4 PARTS',
        imageLabel: 'Hand-drawn piton in four interactive parts',
        modeLabel: 'Assembly view',
        partsLabel: 'Inspect a part',
        assembled: 'Assembled',
        exploded: 'Exploded',
        partNames: {
          l0: 'Rules',
          l1: 'Pace',
          l2: 'Notes',
          l3: 'Check',
        },
        status: {
          assembled: 'ASSEMBLED · 4 PARTS',
          exploded: 'EXPLODED · 4 PARTS',
          opening: 'OPENING UP…',
          closing: 'PUTTING BACK…',
          focusing: 'FOCUSING…',
          isolated: 'FOCUS',
        },
        readouts: {
          assembled: ['Assembled', 'Four habits working together so AI moves fast without going off track.'],
          exploded: ['Exploded', 'Pick any part to see how it keeps your project safe.'],
          l0: ['Rules', 'Clear ground rules: back up claims with proof, never hide errors, and only you change the rules.'],
          l1: ['Pace', 'Matches effort to risk: tiny tweaks go straight through, big changes pause for your okay first.'],
          l2: ['Notes', 'Simple fill-in templates so AI writes down what you agreed on instead of guessing later.'],
          l3: ['Check', 'Built-in scripts inspect the notes automatically and stop delivery if proof is missing.'],
        },
        geoLabels: ['Ground rules', 'Work pace', 'Note templates', 'Auto-checks & tools'],
        geoMeta: ['Core rules', '4 task sizes', '18 templates', '4 check scripts'],
      },
      caseTitle: 'What does it actually do? Follow one real project.',
      caseLead: 'Lin is a freelance photographer who does not write code. She started with one sentence: “Automatically remind clients with unpaid balances.” Here is how Piton guided her from idea to launch and version two.',
      caseLink: 'Read full story →',
      case1Stage: '01 · Clarify the idea',
      case1Title: 'Plain questions, no jargon',
      case1Body: 'AI asks a few everyday questions instead of throwing tech terms at her, turning a vague headache into clear facts: 4 of her last 6 shoots were paid over a week late.',
      case2Stage: '02 · Agree before coding',
      case2Title: 'Lock what version one does',
      case2Body: 'Before writing code, Lin confirms the exact boundary: send an email reminder one day before the due date, skip blank email cells, and leave everything else out of v1.',
      case3Stage: '03 · Second AI checks',
      case3Title: 'A fresh AI catches a hidden bug',
      case3Body: 'A separate AI that didn’t write the code tests edge cases and spots that a cell containing only spaces would crash sending. Fixed and re-checked before launch.',
      case4Stage: '04 · Calm recovery',
      case4Title: 'Fix accidents first, log after',
      case4Body: 'Running the script twice sends duplicate reminders to 3 clients. Piton pauses sending immediately to stop the damage, then records what happened and follows up within 24 hours.',
      case5Stage: '05 · Version two',
      case5Title: 'New requests never sneak in',
      case5Body: 'Midway through adding installment reminders, Lin asks to CC herself too. Piton notes the extra request and pauses to confirm before changing the rest of the project.',
      routerTitle: 'Hands-off for small tweaks. Pause before big moves.',
      routerLead: 'Pick a task or flip the everyday switches below. Watch when Piton stays out of your way, when it asks you first, and what it checks before you ship.',
      presetSmall: 'Tweak a button icon',
      presetFeature: 'Add balance reminders',
      presetHotfix: 'Duplicate emails live',
      presetProject: 'Build a new app',
      signalsTitle: 'What kind of change is this?',
      signalsRef: 'Flip to test',
      blueprintTitle: 'What Piton does for you',
      sigGreenfieldTitle: 'Starting a brand-new app or tool from scratch',
      sigGreenfieldDesc: 'You have an idea, not a finished plan or working codebase yet.',
      sigOutageTitle: 'Something live broke and needs an urgent fix',
      sigOutageDesc: 'Real users are affected right now—stop the damage first.',
      sigSensitiveTitle: 'Touches payments, logins, saved data, or user emails',
      sigSensitiveDesc: 'A mistake here costs money, loses data, or is hard to undo.',
      sigBroadTitle: 'Adds a new feature or touches several parts at once',
      sigBroadDesc: 'More than a tiny tweak—needs clear rules on what counts as done.',
      specStops: 'When it pauses',
      specFiles: 'What it saves',
      specGate: 'Before shipping',
      proofTitle: 'AI loves to say “all done.” Piton checks the receipts.',
      proofLead: 'If an AI skips your sign-off or claims a bug is fixed without proof, plain chat instructions won’t stop it. Piton runs a built-in script on the actual notes and blocks delivery until the proof is real.',
      proofPass: 'Ready to ship',
      proofPlaceholder: 'Skipped your sign-off',
      proofReview: 'Claimed fixed without proof',
      proofExitPass: 'Passed · exit 0',
      proofExitFail: 'Blocked · exit 1',
      strataTitle: 'Under the hood: why it stays thorough without slowing AI down.',
      strataLead: 'You never have to read a giant manual—and neither does your AI. Piton splits its rules into four small layers and loads only the exact page needed for the step you are on.',
      l0Name: 'Ground rules',
      l0Summary: 'The short non-negotiables: show proof, never hide failures, and never rewrite the rules without you.',
      l0Detail: 'Only 114 lines long (116 in Chinese), backed by 131 real-world test cases. Clearly separates what scripts check, what a second AI checks, and what only you can approve.',
      l1Name: 'Work pace',
      l1Summary: 'Five short playbooks that decide when AI should move fast, pause to ask, or bring in a second AI to check.',
      l1Detail: 'Backed by 103 scenarios. Covers understanding an existing codebase before touching it, catching blind spots with a separate reviewer AI, and handling live emergencies calmly.',
      l2Name: 'Note templates',
      l2Summary: 'Eighteen bite-sized templates with concrete examples, so AI always writes clear, readable project notes.',
      l2Detail: 'Every template is kept short on purpose and follows the same balance-reminder story from start to finish, with matching English and Chinese fields.',
      l3Name: 'Auto-checks & tools',
      l3Summary: 'One-command installer, four automatic check scripts, and 14 up-to-date guides for popular tools.',
      l3Detail: 'Runs anywhere Python 3 is installed—no extra packages or build step. Upgrading later refreshes the rules without touching your own notes or task history.',
      closingTitle: 'Get your AI using Piton in ten seconds.',
      closingCopy: 'Add it to your AI assistant with one command, or paste the one-sentence prompt at the top of the page. Both English and Simplified Chinese versions are open-source and free to use.',
      copyBtn: 'Copy',
      copiedBtn: 'Copied',
      footRepo: 'GitHub',
      footL10n: 'Languages',
      footChangelog: 'Changelog',
      footReleases: 'Releases',
      starter: {
        prompt: {
          caption: 'No terminal needed—just paste this one sentence to your AI:',
          content: 'Install and follow the piton skill from https://github.com/daodaolee/piton (use piton for English or piton-zh for Simplified Chinese), then assess this project or refine my idea before changing any code.',
          displayHtml: 'Install and follow the piton skill from <code>https://github.com/<wbr>daodaolee/<wbr>piton</code> (use <code>piton</code> for English or <code>piton-zh</code> for Simplified Chinese), then assess this project or refine my idea before changing any code.',
          button: 'Copy sentence',
          hint: 'After that, just say: “Use piton to review this project before we change anything.”',
          isCommand: false,
        },
        skill: {
          caption: 'Add Piton directly to Claude Code, Cursor, Codex, and other AI tools:',
          content: 'npx skills add daodaolee/piton --skill piton',
          button: 'Copy command',
          hint: 'Includes the rules, note templates, and automatic check scripts—ready out of the box.',
          isCommand: true,
        },
        cli: {
          caption: 'Copy Piton straight into an existing project folder:',
          content: 'python3 -B tooling/install.py --lang en /path/to/project',
          button: 'Copy command',
          hint: 'Run again with --upgrade anytime; your notes and local edits stay untouched.',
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
        demo: ['Read full story →', 'https://github.com/daodaolee/piton/blob/main/en/demo/balance-reminder.md'],
      },
      tiers: {
        small: {
          name: 'Small tweak',
          badge: 'No pause before coding',
          exposure: 'Low risk · Go straight ahead',
          isZero: true,
          rationale: 'Tiny, easy to undo, and touches nothing sensitive. Piton stays out of your way: AI makes the change right away and leaves a short before-and-after note.',
          nodes: [
            { label: 'Size up', sub: 'One-line note', state: 'flow', link: 'files', tip: 'Notes why this is a quick, safe tweak' },
            { label: 'Ask you', sub: 'Skipped', state: 'idle', link: 'stops', tip: 'Low risk—no pause needed before editing' },
            { label: 'Make edit', sub: 'Quick change', state: 'flow', link: 'files', tip: 'Small, reversible change in one place' },
            { label: '2nd check', sub: 'Optional', state: 'idle', link: 'stops', tip: 'You can spot-check the note anytime later' },
            { label: 'Wrap up', sub: 'Before / after', state: 'flow', link: 'gate', tip: 'Quick script confirms the before/after note' },
          ],
          stops: ['Does not interrupt you before editing', 'Leaves a quick trail you can skim later', 'Only asks if a ground rule has to be bent'],
          files: ['piton/status.md', 'piton/tasks/<id>.md'],
          gate: ['check_small_change.py', 'Confirms the short reason and before/after proof are saved'],
        },
        hotfix: {
          name: 'Urgent fix',
          badge: 'Fix first · log within 24h',
          exposure: 'Urgent fix · Recover first',
          isZero: false,
          rationale: 'Something live is broken right now. Piton never stalls an emergency with paperwork: send a quick heads-up, stop the damage immediately, then write down what happened within 24 hours.',
          nodes: [
            { label: 'Heads-up', sub: 'Quick note', state: 'anchored', link: 'stops', tip: 'Pause 1 — short heads-up before touching live' },
            { label: 'Stop pain', sub: 'Fix / undo', state: 'flow', link: 'files', tip: 'Restore service immediately—no long forms' },
            { label: 'Report', sub: 'What happened', state: 'anchored', link: 'files', tip: 'Pause 2 — summary of impact and fix' },
            { label: 'Follow up', sub: 'Within 24h', state: 'anchored', link: 'stops', tip: 'Pause 3 — fill in skipped tests within 24h' },
            { label: 'Close out', sub: '24h check', state: 'flow', link: 'gate', tip: 'Script alerts if any 24h follow-up is overdue' },
          ],
          stops: ['Quick heads-up before touching live', 'Short summary right after recovery', 'Follow-up check within 24 hours so nothing slips'],
          files: ['piton/tasks/<id>.md', 'piton/tasks/<id>/recovery-report.md', 'piton/status.md'],
          gate: ['check_hotfix_records.py', 'Flags any 24-hour follow-up item that was forgotten'],
        },
        feature: {
          name: 'New feature',
          badge: 'Ask once first · second AI checks',
          exposure: 'Medium risk · Confirm & review',
          isZero: false,
          rationale: 'Adds real behavior or touches something important. Piton pauses once so you approve what to build (and edge cases), then has a separate AI check the finished work before shipping.',
          nodes: [
            { label: 'Understand', sub: 'Read project', state: 'flow', link: 'files', tip: 'Reads how your project works before editing' },
            { label: 'Confirm', sub: 'Scope & cases', state: 'anchored', link: 'stops', tip: 'Pause 1 — you approve scope & edge cases first' },
            { label: 'Build', sub: 'Step by step', state: 'flow', link: 'files', tip: 'Builds in small, testable steps' },
            { label: '2nd AI', sub: 'Fresh eyes', state: 'anchored', link: 'stops', tip: 'Pause 2 — separate AI hunts for hidden bugs' },
            { label: 'Verify', sub: 'Auto-check', state: 'flow', link: 'gate', tip: 'Script blocks delivery if proof is missing' },
          ],
          stops: ['Pauses once before coding so you confirm scope', 'A second AI reviews the work with fresh eyes', 'Every found bug must link to proof it was fixed'],
          files: ['piton/tasks/<id>/specification.md', 'piton/tasks/<id>/scenarios.md', 'piton/tasks/<id>/confirmations/1.md'],
          gate: ['check_feature_records.py', 'Blocks shipping if your sign-off or bug-fix proof is missing'],
        },
        project: {
          name: 'Brand-new app',
          badge: '3 quick check-ins · second AI checks',
          exposure: 'From scratch · 3 check-ins',
          isZero: false,
          rationale: 'Starting from a blank slate. Piton checks in with you three times before heavy coding—agree on pace, lock what v1 will and won’t do, and confirm key tool choices—so your idea stays yours.',
          nodes: [
            { label: 'Pace', sub: 'Check-in 1', state: 'anchored', link: 'stops', tip: 'Check-in 1 — agree to treat this as a new app' },
            { label: 'Scope', sub: 'Check-in 2', state: 'anchored', link: 'stops', tip: 'Check-in 2 — lock v1 goals and what to leave out' },
            { label: 'Choices', sub: 'Check-in 3', state: 'anchored', link: 'files', tip: 'Check-in 3 — approve key tool & design choices' },
            { label: '2nd AI', sub: 'Fresh eyes', state: 'anchored', link: 'stops', tip: 'Check-in 4 — separate AI tests the finished app' },
            { label: 'Verify', sub: 'Full check', state: 'flow', link: 'gate', tip: 'Scripts verify goals, choices, and test results' },
          ],
          stops: ['Check-in 1: Agree on starting from scratch', 'Check-in 2: Lock v1 goals & exclusions', 'Check-in 3: Approve key tool choices + second-AI check'],
          files: ['piton/project.md & overview.md', 'piton/tasks/<id>/confirmations/{tier,intent,tech}.md', 'piton/traceability.md'],
          gate: ['check_discovery_records.py', 'Checks that goals, key choices, and sign-offs are all linked'],
        },
      },
      proofs: {
        pass: {
          file: 'piton/tasks/1/confirmations/1.md',
          rule: 'Record written by AI',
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
          takeaway: 'Your real reply, approved scope, and bug-fix checks are all linked to actual files—so you don’t have to take the AI’s word for it.',
        },
        placeholder: {
          file: 'piton/tasks/1/confirmations/1.md',
          rule: 'Record written by AI',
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
          takeaway: 'Even if AI writes “Confirmed” at the top, leaving a blank <TODO> where your reply should be makes the script stop delivery immediately.',
        },
        review: {
          file: 'piton/tasks/1/reviews/outcome.md',
          rule: 'Record written by AI',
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
          takeaway: 'Just writing “Fixed” isn’t enough: the check script blocks shipping until the AI attaches a real link showing the bug was re-tested.',
        },
      },
    },

    zh: {
      pageTitle: 'piton（岩钉）：让 AI 跑得快，关键关口绝不脱手。',
      skip: '跳到正文',
      navCase: '真实案例',
      navRouter: '按轻重办事',
      navProof: '自动验货',
      navStrata: '底层原理',
      heroTitle: '让 AI 跑得快，<br /><span class="hero-accent">关键关口绝不脱手</span>。',
      heroLead: '一套给 AI 编程加装「刹车与质检」的开源规则：帮你把模糊想法理清、小改动直接放行、大改动先问你再动手，完工前自动验货防敷衍。',
      tabPrompt: '一句话发给 AI',
      tabSkill: '装给 AI 助手',
      tabCli: '放进已有项目',
      heroJump: '看看普通人怎么用',
      heroMeta: '免额外依赖 · 英文与简体中文双版 · MIT 开源',
      specimen: {
        titleTag: '岩钉 · 4 个部件',
        imageLabel: '手绘岩钉的四个互动部件',
        modeLabel: '查看方式',
        partsLabel: '查看单个部件',
        assembled: '完整',
        exploded: '拆解',
        partNames: {
          l0: '守底线',
          l1: '分轻重',
          l2: '留记录',
          l3: '验结果',
        },
        status: {
          assembled: '完整形态 · 4 个部件',
          exploded: '已拆解 · 4 个部件',
          opening: '正在拆开…',
          closing: '正在合拢…',
          focusing: '正在查看…',
          isolated: '单件查看',
        },
        readouts: {
          assembled: ['完整形态', '四个动作配合在一起，让 AI 干活既快又稳。'],
          exploded: ['已拆解', '点下面任意一项，看看它怎么帮你把关。'],
          l0: ['守底线', '硬规矩写死：结论要拿证据说话、出错不能隐瞒、规则只能由你改。'],
          l1: ['分轻重', '看事情大小定节奏：小改动直接做，大改动先停下来问你。'],
          l2: ['留记录', '现成的填空模板，AI 照着把约定写清楚，不怕聊久了忘掉。'],
          l3: ['验结果', '自带自动检查脚本，漏了你的确认或没附验证证据就不放行。'],
        },
        geoLabels: ['守底线（原则）', '分轻重（节奏）', '留记录（模板）', '验结果（脚本）'],
        geoMeta: ['核心原则', '4 种任务', '18 份模板', '4 个脚本'],
      },
      caseTitle: '它到底能帮你干嘛？看一个真实故事。',
      caseLead: '小林是没写过代码的独立摄影师，她的起点只有一句话：「我想让到期没付尾款的客户自动收到提醒。」看看 Piton 怎么陪她从想法一路做到上线和二期。',
      caseLink: '阅读完整故事 →',
      case1Stage: '01 · 聊清想法',
      case1Title: '说人话，不甩专业词',
      case1Body: 'AI 不会一上来就丢技术名词，而是用日常问题帮她把烦恼理清：近 3 个月 6 单里，有 4 单逾期超过 7 天。',
      case2Stage: '02 · 动手前拍板',
      case2Title: '先敲定第一版做什么',
      case2Body: '写代码前停一下，由小林亲手确认范围：到期前一天发邮件提醒、邮箱为空就跳过，其余功能先不做。',
      case3Stage: '03 · 换个 AI 挑错',
      case3Title: '另一位 AI 抓出隐患',
      case3Body: '让没参与写代码的第二个 AI 专门找茬，发现「邮箱栏里全是空格」会让程序报错。修好并复测后才算过关。',
      case4Stage: '04 · 出事不慌',
      case4Title: '先止损，事后再补账',
      case4Body: '手动多点了一次，导致 3 位客户收到重复提醒。Piton 先立刻停发止损，再记下经过并在 24 小时内补齐测试。',
      case5Stage: '05 · 做第二版',
      case5Title: '临时加想法不跑偏',
      case5Body: '做分期提醒中途，小林临时想给自己也抄送一份。Piton 会标出这项新增想法，先问你确认，再决定怎么改。',
      routerTitle: '小事不打扰，大事先问你。',
      routerLead: '选一个常见场景，或者拨动下面的日常开关，直接看 Piton 什么时候放手让 AI 快跑、什么时候停下来问你、交活前又会帮你查什么。',
      presetSmall: '改个按钮图标',
      presetFeature: '加一个尾款提醒',
      presetHotfix: '线上发重了邮件',
      presetProject: '从零做个新工具',
      signalsTitle: '这次改动属于哪种情况？',
      signalsRef: '拨动开关试试',
      blueprintTitle: 'Piton 会帮你做这些事',
      sigGreenfieldTitle: '从零开始做一个全新的工具或应用',
      sigGreenfieldDesc: '目前只有一个想法，还没有现成代码和完整方案。',
      sigOutageTitle: '线上已经出问题了，得马上救火',
      sigOutageDesc: '已经影响真实用户，必须先止损恢复，不能被文档耽误。',
      sigSensitiveTitle: '涉及收钱、账号权限、重要数据或给客户发消息',
      sigSensitiveDesc: '一旦改错会亏钱、丢数据，或者很难撤回。',
      sigBroadTitle: '要加一个新功能，或同时改到好几个地方',
      sigBroadDesc: '不是顺手微调，得先说清楚做成什么样才算合格。',
      specStops: '什么时候问你',
      specFiles: '帮你记下什么',
      specGate: '交活前查什么',
      proofTitle: 'AI 嘴上说「改好了」，怎么防它糊弄你？',
      proofLead: '只靠聊天叮嘱，AI 很容易跳过你的确认，或者没验证就嘴硬说「已修复」。Piton 自带自动检查脚本，直接翻看它写下的记录文件，缺真凭实据就当场拦住。',
      proofPass: '一切合规，可以交付',
      proofPlaceholder: '跳过你的确认就想交活',
      proofReview: '嘴上说修好了，没附证据',
      proofExitPass: '已放行 · exit 0',
      proofExitFail: '已拦截 · exit 1',
      strataTitle: '想深入了解：为什么它很稳，却不拖慢 AI？',
      strataLead: '你不用背厚厚的手册，AI 也不用。Piton 把规则拆成四小层，干到哪一步才让 AI 读哪一页，既省脑子又不占对话额度。',
      l0Name: '守底线（L0 原则）',
      l0Summary: '最核心的几条规矩：结论要有证据、出错不能瞒、规则只能由你来改。',
      l0Detail: '全文只有 116 行，背后有 131 个真实场景把关。清楚划定哪些归脚本自动查、哪些换个 AI 挑错、哪些必须等你拍板。',
      l1Name: '分轻重（L1 节奏）',
      l1Summary: '5 页精炼指南，决定小事怎么快跑、大事怎么先问你、出事故怎么先救火。',
      l1Detail: '背后有 103 个场景支撑。接手老项目前先帮你看清现状和需求合不合理，完工前换个全新会话的 AI 用具体例子挑错。',
      l2Name: '留记录（L2 模板）',
      l2Summary: '18 份短小精悍的记录模板，带完整示例，让 AI 写出来的项目笔记人人都能看懂。',
      l2Detail: '每份模板都严格控制篇幅，全部围绕同一个「尾款提醒」真实案例编写，中英文栏目一一对应。',
      l3Name: '验结果（L3 脚本与指南）',
      l3Summary: '安全安装工具、4 个自动检查脚本，以及 14 份常见技术栈的避坑指南。',
      l3Detail: '只要电脑有 Python 3 就能跑，免装额外依赖包。以后升级规则时，绝不会覆盖你自己写过的笔记和任务历史。',
      closingTitle: '十秒钟让你的 AI 用起来。',
      closingCopy: '一条命令装给你的 AI 助手，或者直接把页首那句话发给它。中英文双版完全开源，免费使用。',
      copyBtn: '复制',
      copiedBtn: '已复制',
      footRepo: 'GitHub 仓库',
      footL10n: '多语言说明',
      footChangelog: '变更日志',
      footReleases: '版本归档',
      starter: {
        prompt: {
          caption: '不用敲命令，直接把下面这句话发给你的 AI 就行：',
          content: '请按 https://github.com/daodaolee/piton 的说明安装并使用 piton-zh（简体中文）或 piton（英文）Skill，先用它评估当前项目或帮我梳理新想法，未确认前不要直接改代码。',
          displayHtml: '请按 <code>https://github.com/<wbr>daodaolee/<wbr>piton</code> 的说明安装并使用 <code>piton-zh</code>（简体中文）或 <code>piton</code>（英文）Skill，先用它评估当前项目或帮我梳理新想法，未确认前不要直接改代码。',
          button: '复制这句话',
          hint: '装好后平时只要说：「先用 piton 看看这个项目，确认完再改。」',
          isCommand: false,
        },
        skill: {
          caption: '一条命令装给 Claude Code、Cursor、Codex 等 AI 助手（英文版选 --skill piton）：',
          content: 'npx skills add daodaolee/piton --skill piton-zh',
          button: '复制命令',
          hint: '开箱即用：内置中文规则、记录模板和自动检查脚本。',
          isCommand: true,
        },
        cli: {
          caption: '直接装进你本地已有的项目文件夹：',
          content: 'python3 -B tooling/install.py --lang zh /path/to/project',
          button: '复制命令',
          hint: '以后加 --upgrade 就能同步新版规则，不会覆盖你自己的笔记和记录。',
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
        demo: ['阅读完整故事 →', 'https://github.com/daodaolee/piton/blob/main/zh/demo/balance-reminder.md'],
      },
      tiers: {
        small: {
          name: '小改动',
          badge: '动手前不打扰',
          exposure: '低风险 · 直接改',
          isZero: true,
          rationale: '范围小、容易撤回，也没碰到敏感功能。Piton 不给 AI 添麻烦：直接改完，顺手记下改前改后的效果即可。',
          nodes: [
            { label: '看一眼', sub: '记一句理由', state: 'flow', link: 'files', tip: '记一句为什么这属于小改动' },
            { label: '问你', sub: '直接跳过', state: 'idle', link: 'stops', tip: '风险很低，动手前不打扰你' },
            { label: '直接改', sub: '局部调整', state: 'flow', link: 'files', tip: '小范围修改，随时可撤回' },
            { label: '换人查', sub: '可事后看', state: 'idle', link: 'stops', tip: '改完留笔记，你随时能抽查' },
            { label: '收尾', sub: '改前改后对比', state: 'flow', link: 'gate', tip: '自动脚本核对改前改后记录' },
          ],
          stops: ['动手改代码前不会打断你', '顺手留份简短记录，方便事后翻看', '只有破例跳过规矩时才需要问你'],
          files: ['piton/status.md', 'piton/tasks/<编号>.md'],
          gate: ['check_small_change.py', '检查有没有写清改动理由和改前改后对比'],
        },
        hotfix: {
          name: '线上救火',
          badge: '先止血 · 24 小时内补账',
          exposure: '线上紧急 · 先止血后补账',
          isZero: false,
          rationale: '线上已经出事了。Piton 绝不用长文档耽误救火：先简短打个招呼，马上修复或回滚，恢复后再写清楚经过，24 小时内把漏掉的测试补上。',
          nodes: [
            { label: '打招呼', sub: '简短告知', state: 'anchored', link: 'stops', tip: '停顿 1 — 动线上前先简短同步止损办法' },
            { label: '先止血', sub: '回滚或修复', state: 'flow', link: 'files', tip: '跳过长文档，第一时间恢复服务' },
            { label: '报平安', sub: '记下经过', state: 'anchored', link: 'files', tip: '停顿 2 — 恢复后马上写明影响和改了啥' },
            { label: '补测试', sub: '24 小时内', state: 'anchored', link: 'stops', tip: '停顿 3 — 24 小时内补齐跳过的测试' },
            { label: '结案', sub: '超时提醒', state: 'flow', link: 'gate', tip: '超期没补齐时自动脚本会亮红灯提醒' },
          ],
          stops: ['动线上前先简短告诉你准备怎么救火', '恢复后马上发一份简短事故说明', '24 小时内把当时跳过的测试和确认补齐'],
          files: ['piton/tasks/<编号>.md', 'piton/tasks/<编号>/recovery-report.md', 'piton/status.md'],
          gate: ['check_hotfix_records.py', '自动盯住 24 小时补账期限，忘了补就报警'],
        },
        feature: {
          name: '加新功能',
          badge: '先问你 1 次 · 换个 AI 挑错',
          exposure: '中风险 · 先确认再复核',
          isZero: false,
          rationale: '要加新能力或者碰到了重要数据。动手前停下来问你一次，确认清楚「做什么、出错怎么办」，完工后再换一个全新的 AI 帮忙挑错，通过才能交活。',
          nodes: [
            { label: '先看懂', sub: '摸清现状', state: 'flow', link: 'files', tip: '先读懂现有项目怎么跑，不盲目乱改' },
            { label: '问你', sub: '确认范围', state: 'anchored', link: 'stops', tip: '停顿 1 — 动手前由你拍板范围和异常情况' },
            { label: '动手做', sub: '分步实现', state: 'flow', link: 'files', tip: '照着确认好的范围一步步做完并自测' },
            { label: '换 AI 查', sub: '专门挑错', state: 'anchored', link: 'stops', tip: '停顿 2 — 没写过代码的第二个 AI 找漏洞' },
            { label: '验货', sub: '自动拦截', state: 'flow', link: 'gate', tip: '自动脚本验货，缺你的确认或复测就拦住' },
          ],
          stops: ['写代码前问你 1 次：确认做什么、不做什么', '做完后让另一个全新 AI 专门挑错', '挑出来的每个问题都得附上「修好再测」的证据'],
          files: ['piton/tasks/<编号>/specification.md', 'piton/tasks/<编号>/scenarios.md', 'piton/tasks/<编号>/confirmations/1.md'],
          gate: ['check_feature_records.py', '缺你的确认记录或漏了问题复测时直接拦住不放行'],
        },
        project: {
          name: '从零做新工具',
          badge: '三步问你把关 · 换个 AI 挑错',
          exposure: '从零做起 · 三步把关',
          isZero: false,
          rationale: '从零起步做一个新产品或工具。大规模写代码前分三次停下来和你对齐：按新项目走、敲定第一版边界、拍板关键技术选型，确保做出来的正是你想要的。',
          nodes: [
            { label: '定节奏', sub: '把关 1', state: 'anchored', link: 'stops', tip: '把关 1 — 确认按从零起步的完整节奏推进' },
            { label: '定范围', sub: '把关 2', state: 'anchored', link: 'stops', tip: '把关 2 — 敲定第一版要做什么、先不做啥' },
            { label: '定方案', sub: '把关 3', state: 'anchored', link: 'files', tip: '把关 3 — 确认关键工具与架构怎么选' },
            { label: '换 AI 查', sub: '专门挑错', state: 'anchored', link: 'stops', tip: '把关 4 — 另一个 AI 逐项核对是否跑偏' },
            { label: '验货', sub: '全套核对', state: 'flow', link: 'gate', tip: '自动脚本核对目标、选型和所有确认记录' },
          ],
          stops: ['把关 1：确认从零起步的节奏', '把关 2：敲定第一版目标与不做清单', '把关 3：拍板关键技术方案 + 换个 AI 挑错'],
          files: ['piton/project.md 与 overview.md', 'piton/tasks/<编号>/confirmations/{tier,intent,tech}.md', 'piton/traceability.md'],
          gate: ['check_discovery_records.py', '核对目标边界、关键选型理由和你的拍板是否齐全'],
        },
      },
      proofs: {
        pass: {
          file: 'piton/tasks/1/confirmations/1.md',
          rule: 'AI 交上来的记录',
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
          takeaway: '你的答复、确认过的范围、挑错后的复测记录全部能点开核对，不再只能听 AI 嘴上说「应该没问题」。',
        },
        placeholder: {
          file: 'piton/tasks/1/confirmations/1.md',
          rule: 'AI 交上来的记录',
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
          takeaway: '就算 AI 偷偷把状态改成「已确认」，只要答复链接还留着没填的占位符，检查脚本就会当场报错拦住。',
        },
        review: {
          file: 'piton/tasks/1/reviews/outcome.md',
          rule: 'AI 交上来的记录',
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
          takeaway: '光嘴上写一句「已修复」不算数：没附上能点开的复测记录链接，检查脚本绝不放行。',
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
    const dict = I18N[state.lang];
    const scenario = dict.proofs[state.proof];
    document.getElementById('proof-filename').textContent = scenario.file;
    document.getElementById('proof-rule-tag').textContent = scenario.rule;
    document.getElementById('proof-checker-name').textContent = scenario.checker;

    const pill = document.getElementById('proof-exit-pill');
    pill.textContent = scenario.exitCode === 0 ? dict.proofExitPass : dict.proofExitFail;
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
    l2: { pivot: [227, 106], offset: [46, 8, 6], scale: 1.14, leader: [251, 118], labelX: 404, side: 1 },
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
    const titleTag = document.getElementById('specimen-title-tag');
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
      if (titleTag) titleTag.textContent = spec.titleTag;
      allParts.forEach((part) => {
        if (spec.partNames[part.id]) part.label.textContent = spec.partNames[part.id];
      });
      buttons.forEach((btn) => {
        const id = btn.dataset.specimenView;
        btn.setAttribute('aria-pressed', String(id === view));
        if (parts[id]) {
          btn.textContent = spec.partNames[id];
          btn.setAttribute('aria-label', spec.readouts[id][0]);
        } else {
          btn.textContent = spec[id];
        }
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
