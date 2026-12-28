#!/usr/bin/env python3
'''check_hotfix_records.py 的样例：应通过的退出码为 0，应拦截的由对应规则报失败或到期提醒，歧义项输出缺席。

用法：python3 tooling/test_check_hotfix_records.py [-v]
每个样例在临时目录里生成一个小项目，不改仓库文件。每条规则的函数既经命令行跑，也直接调用，比较时刻固定。
'''

import io
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta
from pathlib import Path

if __package__:
    from . import check_feature_records as cfr
    from . import check_hotfix_records as chk
    from .record_io import load_locale
else:
    import check_feature_records as cfr
    import check_hotfix_records as chk
    from record_io import load_locale

SCRIPT = Path(__file__).with_name('check_hotfix_records.py')
FIXTURES = Path(__file__).with_name('fixtures') / 'check_hotfix_records'
TODAY = '2026-12-07'
H = 'piton/'
STA, TASK, D = H + 'status.md', H + 'tasks/4.md', H + 'tasks/4/'
INC, VER, CONF = D + 'incident.md', D + 'verification.md', D + 'confirmations/1.md'
EVIDENCE = D + 'evidence/'

STATUS = '''| 任务编号 | 当前档位 | 当前状态 | 任务记录链接 |
| --- | --- | --- | --- |
| 4 | 紧急修复 | 待补 | [重复发送提醒邮件](tasks/4.md) |
'''

TASK_TEXT = '''任务编号 = 4
当前状态 = 待补
待决定项 = 无
档位与理由 = 紧急修复。三位客户收到两封相同提醒，小林要求停止
故障证据 = [发送记录](4/evidence/send-log.md)
用户紧急要求 = [小林的答复](4/evidence/urgent.md)
事前告知 = [暂停告知](4/evidence/notice.md)
回滚结果 = [暂停与回退日志](4/evidence/rollback.md)
恢复报告 = [报告及事故待补条目](4/incident.md)
做了什么 = 暂停定时任务，脚本改为只生成不发送
验证结果 = 无
例外登记 = 无
待办
- 补 09:00 与 09:05 两次运行的完整日志，截止时间见待补条目
'''

INCIDENT = '''已恢复的范围 = 提醒邮件不再重复发送
恢复手段 = 暂停定时任务，脚本改为只生成不发送，见[暂停与回退日志](evidence/rollback.md)
缺项
- 09:00 与 09:05 两次运行的完整日志
  恢复时间 = 2026-12-07T09:40:00+08:00
  截止时间 = 2026-12-08T09:40:00+08:00
'''

VERIFICATION = '''已验证
- 暂停后不再重复发送（abc123）
  命令 = python -m pytest tests/test_reminder.py
  输出 = 4 passed
未验证
- 无
已知问题
- 无
'''


def base():
    return {
        STA: STATUS, TASK: TASK_TEXT, INC: INCIDENT,
        EVIDENCE + 'send-log.md': '09:00 与 09:05 各发出一封，收件人相同\n',
        EVIDENCE + 'urgent.md': '小林：马上停掉，别再发了\n',
        EVIDENCE + 'notice.md': '已告知小林：先暂停定时任务，脚本改为只生成不发送\n',
        EVIDENCE + 'rollback.md': '回退到上一版失败，改为暂停定时任务\n',
    }


def sub(files, path, old, new):
    assert old in files[path], f'样例文本里找不到：{old}'
    files[path] = files[path].replace(old, new, 1)
    return files


def edit(*changes, build=base):
    files = build()
    for path, old, new in changes:
        sub(files, path, old, new)
    return files


def without(*paths, build=base):
    files = build()
    for path in paths:
        files.pop(path)
    return files


def drop_line(path, line, build=base):
    return edit((path, line + '\n', ''), build=build)


def delivered():
    '''已交付：缺项已补，验证记录齐备。'''
    return edit(
        (STA, '待补', '已交付'),
        (TASK, '当前状态 = 待补', '当前状态 = 已交付'),
        (TASK, '验证结果 = 无', '验证结果 = [验证记录](4/verification.md)'),
        (INC, '- 09:00 与 09:05 两次运行的完整日志', '- 已完成 09:00 与 09:05 两次运行的完整日志'),
        build=lambda: dict(base(), **{VER: VERIFICATION}),
    )


def no_rollback():
    return edit((TASK, '回滚结果 = [暂停与回退日志](4/evidence/rollback.md)',
                 '回滚结果 = 无法回滚：上一版同样会重复发送，依据见[调度器版本记录](4/evidence/no-rollback.md)'),
                build=lambda: dict(base(), **{EVIDENCE + 'no-rollback.md': '上一版调度器同样有重复发送的缺陷\n'}))


def early():
    '''刚开始：只有故障证据，恢复后的回滚结果与恢复报告不要求。'''
    return {
        STA: STATUS.replace('待补', '进行中'),
        TASK: '''任务编号 = 4
当前状态 = 进行中
待决定项 = 无
档位与理由 = 紧急修复。三位客户收到两封相同提醒，小林要求停止
故障证据 = [发送记录](4/evidence/send-log.md)
做了什么 = 正在定位
验证结果 = 无
例外登记 = 无
待办
- 无
''',
        EVIDENCE + 'send-log.md': '09:00 与 09:05 各发出一封\n',
    }


def waiting_too():
    '''待补与待确认并存：有未补缺项，状态是待确认，等待项指向未答事项。'''
    return edit(
        (STA, '待补', '待确认'),
        (TASK, '当前状态 = 待补', '当前状态 = 待确认'),
        (TASK, '待决定项 = 无', '待决定项 = [处置范围是否涉及补发](4/confirmations/1.md#Q1)'),
        (TASK, '待办\n', '确认记录\n- [处置范围确认](4/confirmations/1.md)\n待办\n'),
        build=lambda: dict(base(), **{CONF: '''当前关口 = 紧急修复补确认
关口状态 = 待确认
所问事项
- Q1 处置范围是否涉及补发？
  来源类型 = 系统回执
'''}),
    )


def with_missing(extra):
    return edit((INC, '  截止时间 = 2026-12-08T09:40:00+08:00\n', '  截止时间 = 2026-12-08T09:40:00+08:00\n' + extra))


def deadline(recovered, due, build=base):
    return edit((INC, '2026-12-07T09:40:00+08:00', recovered), (INC, '2026-12-08T09:40:00+08:00', due), build=build)


# (名称, 构造函数, 命令行 --today)
PASS = [
    ('基准：回滚结果齐备，缺项未到期', base, TODAY),
    ('无法回滚，回滚结果栏写依据', no_rollback, TODAY),
    ('回滚结果写成文字，不带链接', lambda: edit((TASK, '[暂停与回退日志](4/evidence/rollback.md)', '先回退上一版，失败后改为暂停定时任务')), TODAY),
    ('恢复报告是任务内的条目', lambda: edit((TASK, '恢复报告 = [报告及事故待补条目](4/incident.md)', '恢复报告\n- 已恢复，暂停定时任务后不再重复发送\n缺项\n- 09:00 与 09:05 两次运行的完整日志\n  恢复时间 = 2026-12-07T09:40:00+08:00\n  截止时间 = 2026-12-08T09:40:00+08:00')), TODAY),
    ('缺项已补，已交付', delivered, TODAY),
    ('缺项标作废不再提醒', lambda: edit((INC, '- 09:00 与 09:05 两次运行的完整日志', '- 09:00 与 09:05 两次运行的完整日志，作废'),
                                 (INC, '2026-12-08T09:40:00+08:00', '2026-11-25T09:40:00+08:00')), TODAY),
    ('刚开始：回滚结果和恢复报告不要求', early, TODAY),
    ('没有缺项，已交付', lambda: edit((INC, '缺项\n- 09:00 与 09:05 两次运行的完整日志\n  恢复时间 = 2026-12-07T09:40:00+08:00\n  截止时间 = 2026-12-08T09:40:00+08:00\n', ''),
                              (TASK, '待办\n- 补 09:00 与 09:05 两次运行的完整日志，截止时间见待补条目\n', '待办\n- 无\n'),
                              (STA, '待补', '已交付'), (TASK, '当前状态 = 待补', '当前状态 = 已交付'),
                              (TASK, '验证结果 = 无', '验证结果 = [验证记录](4/verification.md)'),
                              build=lambda: dict(base(), **{VER: VERIFICATION})), TODAY),
    ('同一天、带时刻的比较：截止在当前时刻之后', lambda: edit((INC, '2026-12-08T09:40:00+08:00', '2026-12-07T18:00:00+08:00')), '2026-12-07T12:00:00+08:00'),
    ('截止只写日期，当天不算到期', lambda: edit((INC, '2026-12-07T09:40:00+08:00', '2026-12-07'), (INC, '2026-12-08T09:40:00+08:00', '2026-12-08')), '2026-12-08'),
    ('恢复时间沿用文件顶部的写法', lambda: edit((INC, '缺项\n', '恢复时间 = 2026-12-07T09:40:00+08:00\n缺项\n'),
                                   (INC, '  恢复时间 = 2026-12-07T09:40:00+08:00\n', '')), TODAY),
    ('时间带说明文字，不影响读取', lambda: edit((INC, '2026-12-07T09:40:00+08:00', '2026-12-07 09:40（北京时间），见[发送记录](evidence/send-log.md)'),
                                   (INC, '2026-12-08T09:40:00+08:00', '2026-12-08 09:40（北京时间）')), TODAY),
]

ABSENT = [
    ('F6', '待补与待确认并存，状态写法未约定', waiting_too, TODAY, '待补与待确认并存'),
    ('F6', '多个调整依据，取值未约定', lambda: with_missing('  调整依据 = [技术栈配置](evidence/send-log.md)，[试跑结果](evidence/urgent.md)\n'), TODAY, '多个依据冲突'),
    ('F6', '截止不是 24 小时又没有调整依据', lambda: edit((INC, '2026-12-08T09:40:00+08:00', '2026-12-09T09:40:00+08:00')), TODAY, '不是默认的 24 小时'),
    ('F6', '当天带时刻的截止，只给日期的当前时刻判不了', lambda: edit((INC, '2026-12-08T09:40:00+08:00', '2026-12-07T18:00:00+08:00')), TODAY, '精度或时区不足'),
    ('F6', '截止带时区，当前时刻不带', lambda: edit((INC, '2026-12-08T09:40:00+08:00', '2026-12-07T18:00:00+08:00')), '2026-12-07T12:00:00', '精度或时区不足'),
    ('F5', '证据是外部链接，不联网核对', lambda: edit((TASK, '[发送记录](4/evidence/send-log.md)', '[发送记录](https://logs.example.com/s/1)')), TODAY, '外部链接，本脚本不联网核对'),
]

BLOCK = [
    ('F5', '缺故障证据', lambda: drop_line(TASK, '故障证据 = [发送记录](4/evidence/send-log.md)'), '缺「故障证据」', TODAY),
    ('F5', '缺用户紧急要求', lambda: drop_line(TASK, '用户紧急要求 = [小林的答复](4/evidence/urgent.md)'), '缺「用户紧急要求」', TODAY),
    ('F5', '缺事前告知', lambda: drop_line(TASK, '事前告知 = [暂停告知](4/evidence/notice.md)'), '缺「事前告知」', TODAY),
    ('F5', '证据只写了文字没有链接', lambda: edit((TASK, '[小林的答复](4/evidence/urgent.md)', '小林说马上停')), '「用户紧急要求」没有链接', TODAY),
    ('F5', '证据链接打不开', lambda: edit((TASK, '4/evidence/send-log.md', '4/evidence/none.md')), '打不开', TODAY),
    ('F5', '证据是空文件', lambda: edit((EVIDENCE + 'notice.md', '已告知小林：先暂停定时任务，脚本改为只生成不发送\n', '')), '空文件', TODAY),
    ('F5', '证据链接的片段找不到条目', lambda: edit((TASK, '4/evidence/send-log.md', '4/evidence/send-log.md#没有这条')), '找不到条目', TODAY),
    ('F5', '缺回滚结果，也没有无法回滚的依据', lambda: drop_line(TASK, '回滚结果 = [暂停与回退日志](4/evidence/rollback.md)'), '缺「回滚结果」', TODAY),
    ('F5', '回滚结果只写了无', lambda: edit((TASK, '回滚结果 = [暂停与回退日志](4/evidence/rollback.md)', '回滚结果 = 无')), '缺「回滚结果」', TODAY),
    ('F5', '回滚结果链接打不开', lambda: edit((TASK, '4/evidence/rollback.md', '4/evidence/none.md')), '「回滚结果」：链接 4/evidence/none.md 打不开', TODAY),
    ('F5', '无法回滚的依据链接打不开', lambda: edit((TASK, '4/evidence/no-rollback.md', '4/evidence/none.md'), build=no_rollback), '打不开', TODAY),
    ('F5', '恢复报告缺失', lambda: drop_line(TASK, '恢复报告 = [报告及事故待补条目](4/incident.md)'), '缺「恢复报告」', TODAY),
    ('F5', '恢复报告链接打不开', lambda: edit((TASK, '4/incident.md', '4/none.md')), '打不开', TODAY),
    ('F5', '恢复报告没写恢复手段', lambda: drop_line(INC, '恢复手段 = 暂停定时任务，脚本改为只生成不发送，见[暂停与回退日志](evidence/rollback.md)'), '缺「恢复手段」', TODAY),
    ('F5', '恢复报告条目写了子栏目却缺恢复手段', lambda: edit((TASK, '恢复报告 = [报告及事故待补条目](4/incident.md)', '恢复报告\n- 恢复手段 = \n  已恢复的范围 = 提醒不再重复发送')), '缺「恢复手段」', TODAY),
    ('F5', '已交付但五项都没写', lambda: edit((TASK, '故障证据 = [发送记录](4/evidence/send-log.md)\n用户紧急要求 = [小林的答复](4/evidence/urgent.md)\n事前告知 = [暂停告知](4/evidence/notice.md)\n回滚结果 = [暂停与回退日志](4/evidence/rollback.md)\n恢复报告 = [报告及事故待补条目](4/incident.md)\n', ''), build=delivered), '缺「故障证据」', TODAY),
    ('F6', '缺项没写恢复时间', lambda: drop_line(INC, '  恢复时间 = 2026-12-07T09:40:00+08:00'), '缺「恢复时间」', TODAY),
    ('F6', '缺项没写截止时间', lambda: drop_line(INC, '  截止时间 = 2026-12-08T09:40:00+08:00'), '缺「截止时间」', TODAY),
    ('F6', '截止时间读不成 ISO 8601', lambda: edit((INC, '2026-12-08T09:40:00+08:00', '明天上午')), '应以 ISO 8601', TODAY),
    ('F6', '恢复时间不是真实日期', lambda: edit((INC, '2026-12-07T09:40:00+08:00', '2026-13-45T09:40:00+08:00')), '应以 ISO 8601', TODAY),
    ('F6', '截止早于恢复', lambda: deadline('2026-12-07T09:40:00+08:00', '2026-12-06T09:40:00+08:00'), '早于', TODAY),
    ('F6', '调整依据链接打不开', lambda: with_missing('  调整依据 = [技术栈配置](evidence/none.md)\n'), '「调整依据」', TODAY),
    ('F6', '恢复时间的来源链接打不开', lambda: edit((INC, '2026-12-07T09:40:00+08:00', '2026-12-07T09:40:00+08:00，见[发送记录](evidence/none.md)')), '「恢复时间」', TODAY),
    ('F6', '状态是待补但没有缺项', lambda: edit((INC, '缺项\n- 09:00 与 09:05 两次运行的完整日志\n  恢复时间 = 2026-12-07T09:40:00+08:00\n  截止时间 = 2026-12-08T09:40:00+08:00\n', '')), '没有条目', TODAY),
    ('F6提醒', '缺项已到期', lambda: deadline('2026-11-24T09:40:00+08:00', '2026-11-25T09:40:00+08:00'), '已于 2026-11-25T09:40:00+08:00 到期仍未补', TODAY),
    ('F6提醒', '截止只写日期，过了当天', lambda: deadline('2026-11-24', '2026-11-25'), '已于 2026-11-25 到期仍未补', TODAY),
    ('F6提醒', '同一天带时刻，已过截止时刻', lambda: edit((INC, '2026-12-08T09:40:00+08:00', '2026-12-07T10:00:00+08:00')), '已于 2026-12-07T10:00:00+08:00 到期仍未补', '2026-12-07T12:00:00+08:00'),
    ('F6提醒', '按已登记的截止提醒，不用默认 24 小时推翻', lambda: edit(
        (INC, '2026-12-08T09:40:00+08:00', '2026-12-05T09:40:00+08:00'), (INC, '2026-12-07T09:40:00+08:00', '2026-12-01T09:40:00+08:00')), '已于 2026-12-05T09:40:00+08:00 到期仍未补', TODAY),
    ('F9', '缺必填栏目（复用 F9）', lambda: drop_line(TASK, '例外登记 = 无'), '缺必填栏目「例外登记」', TODAY),
    ('F10', '总览状态与记录不一致（复用 F10）', lambda: edit((STA, '| 紧急修复 | 待补 |', '| 紧急修复 | 进行中 |')), '总览状态', TODAY),
    ('F11', '已交付但验证缺命令（复用 F11）', lambda: edit((VER, '  命令 = python -m pytest tests/test_reminder.py\n', ''), build=delivered), '缺「命令」', TODAY),
    ('F12', '待确认但没有等待项（复用 F12）', lambda: edit((TASK, '待决定项 = [处置范围是否涉及补发](4/confirmations/1.md#Q1)', '待决定项 = 无'), build=waiting_too), '没有等待项', TODAY),
]

FUNCTIONS = {
    'F5': chk.check_recovery_record, 'F6': chk.check_backfill, 'F6提醒': chk.check_backfill,
    'F9': cfr.check_index, 'F10': cfr.check_status_sync, 'F11': cfr.check_verification, 'F12': cfr.check_gate,
}


def write(tmp, files):
    for name, text in files.items():
        path = Path(tmp) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')


def run(files, today=TODAY):
    with tempfile.TemporaryDirectory() as tmp:
        write(tmp, files)
        result = subprocess.run([sys.executable, '-B', str(SCRIPT), tmp, '--today', today], capture_output=True, text=True, encoding='utf-8')
    failed = set(re.findall(r'^(?:失败|提醒)｜(F\d+)', result.stdout, re.M))
    return result.returncode, failed, result.stdout


def section(out, rule):
    '''取某条规则在输出里的那一段，让期望文字只在对应规则下查找。'''
    shown = rule.removesuffix('提醒')
    lines, hit = [], False
    for line in out.splitlines():
        if line.startswith((f'失败｜{shown} ', f'提醒｜{shown} ')):
            hit = True
            lines.append(line)
        elif hit and line.startswith('  - '):
            lines.append(line)
        else:
            hit = False
    return '\n'.join(lines)


def function_result(files, function, today=TODAY):
    with tempfile.TemporaryDirectory() as tmp:
        write(tmp, files)
        _, loc = load_locale(Path(tmp), None)
        ctx = cfr.Context(Path(tmp).resolve(), loc, chk.parse_now(today))
        function(ctx)
        return {rule: list(messages) for rule, messages in ctx.errs.items() if messages}, list(ctx.absent), dict(ctx.counts)


class HotfixRecordChecks(unittest.TestCase):
    maxDiff = None

    def test_f12_blocks_partially_answered_delivered_hotfix_gate(self):
        output = io.StringIO()
        with redirect_stdout(output):
            code = chk.main([str(FIXTURES / 'bad-f12-partial-hotfix-delivered'), '--today', TODAY])
        self.assertEqual(code, 1, output.getvalue())
        self.assertIn('任务 4 状态是「已交付」，仍有待确认的关口：piton/tasks/4/confirmations/1.md',
                      section(output.getvalue(), 'F12'))

    def test_f12_accepts_answered_delivered_hotfix_gates(self):
        for case in ('ok-f12-delivered-hotfix-answered-gate', 'ok-f12-multi-question-hotfix-confirmed'):
            with self.subTest(case=case):
                output = io.StringIO()
                with redirect_stdout(output):
                    code = chk.main([str(FIXTURES / case), '--today', TODAY])
                self.assertEqual(code, 0, output.getvalue())
                self.assertIn('通过｜F12', output.getvalue())

    def test_f12_rejects_reply_fragment_with_dot_suffix(self):
        output = io.StringIO()
        with redirect_stdout(output):
            code = chk.main([str(FIXTURES / 'bad-f12-reply-fragment-dot-suffix'), '--today', TODAY])
        self.assertEqual(code, 1, output.getvalue())
        self.assertIn('q1-reply.md 里找不到条目「M1」', section(output.getvalue(), 'F12'))

    def test_b1_total_tier_must_match_task_tier(self):
        for overview_tier, expected in (
            ('小改动', '与当前档位「紧急修复」不一致'),
            ('临时任务', '不是档位名之一'),
        ):
            with self.subTest(overview_tier):
                code, failed, out = run(edit((STA, '| 紧急修复 |', f'| {overview_tier} |')))
                self.assertEqual((code, failed), (1, {'F10'}), out)
                self.assertIn(expected, section(out, 'F10'))
        files = edit((TASK, '档位与理由 = 紧急修复。', '档位与理由 = 临时任务。'))
        code, failed, out = run(files)
        self.assertEqual((code, failed), (1, {'F10'}), out)
        self.assertIn('无法取得当前档位', section(out, 'F10'))

    def test_b2_pending_backfill_and_confirmation_is_absent(self):
        files = edit((STA, '待确认', '待补'), (TASK, '当前状态 = 待确认', '当前状态 = 待补'), build=waiting_too)
        code, failed, out = run(files)
        self.assertEqual((code, failed), (0, set()), out)
        self.assertRegex(out, r'缺席｜F12 .*待补与待确认并存')
        self.assertRegex(out, r'缺席｜F6 .*待补与待确认并存')

    def test_b2_waiting_without_open_backfill_still_requires_pending_status(self):
        files = edit((STA, '待确认', '待补'), (TASK, '当前状态 = 待确认', '当前状态 = 待补'),
                     (INC, '- 09:00', '- 已完成 09:00'), build=waiting_too)
        code, failed, out = run(files)
        self.assertEqual((code, failed), (1, {'F12'}), out)
        self.assertIn('应是待确认', section(out, 'F12'))

    def test_b6_inline_report_evidence_does_not_need_recovery_method(self):
        inline = ('恢复报告\n'
                  '- 恢复手段 = 暂停定时任务，见[回退日志](4/evidence/rollback.md)\n'
                  '  已恢复的范围 = 停止重复发送\n'
                  '缺项\n- 补运行日志\n'
                  '  恢复时间 = 2026-12-07T09:40:00+08:00\n'
                  '  截止时间 = 2026-12-08T09:40:00+08:00')
        files = edit((TASK, '恢复报告 = [报告及事故待补条目](4/incident.md)', inline))
        code, failed, out = run(files)
        self.assertEqual((code, failed), (0, set()), out)
        self.assertIn('通过｜F5', out)

        files = sub(files, TASK, '[回退日志](4/evidence/rollback.md)', '[回退日志](4/evidence/missing.md)')
        code, failed, out = run(files)
        self.assertEqual((code, failed), (1, {'F5'}), out)
        self.assertIn('链接 4/evidence/missing.md 打不开', section(out, 'F5'))

    def test_b6_top_level_recovery_report_checks_all_links_with_trailing_text(self):
        files = edit((TASK, '[报告及事故待补条目](4/incident.md)',
                      '[第一份报告](4/incident.md)，[第二份报告](4/second.md)，已归档'),
                     build=delivered)
        files[INC] = '已恢复的范围 = 停止重复发送\n'
        files[D + 'second.md'] = '已恢复的范围 = 停止重复发送\n'
        code, failed, out = run(files)
        self.assertEqual((code, failed), (1, {'F5'}), out)
        for name in ('incident.md', 'second.md'):
            self.assertIn(f'{name} 缺「恢复手段」', section(out, 'F5'))

    def test_b7_hotfix_reports_broken_verification_before_review(self):
        files = edit((TASK, '验证结果 = 无', '验证结果 = [验证记录](4/missing.md)'))
        code, failed, out = run(files)
        self.assertEqual((code, failed), (1, {'F11'}), out)
        self.assertIn('piton/tasks/4.md 的「验证结果」：链接 4/missing.md 打不开', section(out, 'F11'))

    def test_pass(self):
        for name, build, today in PASS:
            with self.subTest(name):
                code, failed, out = run(build(), today)
                self.assertEqual((code, failed), (0, set()), out)
                self.assertNotIn('Traceback', out)

    def test_pass_directly(self):
        for name, build, today in PASS:
            with self.subTest(name):
                for function in (chk.check_recovery_record, chk.check_backfill):
                    errs, _, _ = function_result(build(), function, today)
                    self.assertEqual(errs, {}, errs)

    def test_block(self):
        for rule, name, build, needle, today in BLOCK:
            with self.subTest(f'{rule} {name}'):
                code, failed, out = run(build(), today)
                self.assertEqual(code, 1, out)
                self.assertIn(rule.removesuffix('提醒'), failed, out)
                self.assertIn(needle, section(out, rule), out)
                self.assertNotIn('Traceback', out)

    def test_block_directly(self):
        for rule, name, build, needle, today in BLOCK:
            with self.subTest(f'{rule} {name}'):
                errs, _, _ = function_result(build(), FUNCTIONS[rule], today)
                self.assertTrue(any(needle in message for message in errs.get(rule, [])), errs)

    def test_absent(self):
        for rule, name, build, today, needle in ABSENT:
            with self.subTest(f'{rule} {name}'):
                code, failed, out = run(build(), today)
                self.assertEqual((code, failed), (0, set()), out)
                lines = [line for line in out.splitlines() if line.startswith(f'缺席｜{rule} ')]
                self.assertTrue(any(needle in line for line in lines), out)

    def test_absent_directly(self):
        for rule, name, build, today, needle in ABSENT:
            with self.subTest(f'{rule} {name}'):
                errs, absent, _ = function_result(build(), FUNCTIONS[rule], today)
                self.assertEqual(errs, {}, errs)
                self.assertTrue(any(line.startswith(rule + ' ') and needle in line for line in absent), absent)

    def test_each_rule_has_pass_block_cases(self):
        self.assertEqual({rule for rule, *_ in BLOCK}, set(FUNCTIONS))

    def test_shared_checks_are_reused_not_copied(self):
        for name in ('check_index', 'check_status_sync', 'check_verification', 'check_gate'):
            self.assertIn(getattr(cfr, name), chk.CHECKS)
            self.assertFalse(hasattr(chk, name), f'{name} 应复用 check_feature_records 里的，不在本脚本重写')

    def test_overdue_follows_registered_deadline_not_default_gap(self):
        files = edit((INC, '2026-12-08T09:40:00+08:00', '2026-12-05T09:40:00+08:00'), (INC, '2026-12-07T09:40:00+08:00', '2026-12-01T09:40:00+08:00'))
        errs, _, _ = function_result(files, chk.check_backfill, '2026-12-07')
        self.assertEqual(list(errs), ['F6提醒'], errs)
        files = edit((INC, '2026-12-08T09:40:00+08:00', '2026-12-30T09:40:00+08:00'))
        errs, _, _ = function_result(files, chk.check_backfill, '2026-12-07')
        self.assertEqual(errs, {}, errs)

    def test_reminder_is_decoupled_from_status(self):
        for state in ('待补', '进行中', '已交付'):
            with self.subTest(state):
                files = edit((TASK, '当前状态 = 待补', f'当前状态 = {state}'),
                             (INC, '2026-12-08T09:40:00+08:00', '2026-11-25T09:40:00+08:00'),
                             (INC, '2026-12-07T09:40:00+08:00', '2026-11-24T09:40:00+08:00'))
                errs, _, _ = function_result(files, chk.check_backfill, '2026-12-07')
                self.assertEqual(list(errs), ['F6提醒'], errs)

    def test_now_argument_overrides_context_time(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, base())
            _, loc = load_locale(Path(tmp), None)
            early_ctx = cfr.Context(Path(tmp).resolve(), loc, chk.parse_now('2026-12-07'))
            chk.check_backfill(early_ctx)
            self.assertEqual(dict(early_ctx.errs), {})
            late_ctx = cfr.Context(Path(tmp).resolve(), loc, chk.parse_now('2026-12-07'))
            chk.check_backfill(late_ctx, chk.parse_now('2026-12-20T00:00:00+08:00'))
            self.assertEqual(list(late_ctx.errs), ['F6提醒'])

    def test_untouched_rules_report_skip_not_pass(self):
        code, _, out = run(early())
        self.assertEqual(code, 0, out)
        self.assertIn('跳过｜F6 ', out)
        self.assertIn('通过｜F5 ', out)

    def test_non_hotfix_task_is_not_checked(self):
        files = edit((STA, '紧急修复', '小改动'), (TASK, '档位与理由 = 紧急修复。', '档位与理由 = 小改动。'),
                     (INC, '截止时间 = 2026-12-08T09:40:00+08:00', '截止时间 = 2026-11-25T09:40:00+08:00'))
        files.pop(EVIDENCE + 'send-log.md')
        out = run(files)[2]
        self.assertIn('跳过｜F5 ', out)

    def test_v050_f12_does_not_duplicate_feature_tier_gate_failures(self):
        files = {
            STA: (
                '| 任务编号 | 当前档位 | 当前状态 | 任务记录链接 |\n'
                '| --- | --- | --- | --- |\n'
                '| 1 | 新功能 | 已交付 | [某功能](tasks/1.md) |\n'
            ),
            H + 'tasks/1.md': (
                '任务编号 = 1\n'
                '当前状态 = 已交付\n'
                '待决定项 = 无\n'
                '档位与理由 = 新功能。扩展能力\n'
                '确认记录 = [实现前确认](1/confirmations/1.md)\n'
                '做了什么 = 完成功能\n'
                '验证结果 = [验证](1/verification.md)\n'
                '例外登记 = 无\n'
                '待办 = 无\n'
            ),
            H + 'tasks/1/confirmations/1.md': (
                '当前关口 = 新功能实现前确认\n'
                '关口状态 = 待确认\n'
                '所问事项\n'
                '- Q1 是否同意？\n'
            ),
            H + 'tasks/1/verification.md': VERIFICATION,
        }
        # check_feature_records reports the Feature F12 failure
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, files)
            feat = subprocess.run(
                [sys.executable, '-B', str(Path(__file__).with_name('check_feature_records.py')), tmp, '--today', TODAY],
                capture_output=True, text=True, encoding='utf-8',
            )
            self.assertEqual(feat.returncode, 1, feat.stdout)
            self.assertIn('失败｜F12', feat.stdout)
        # check_hotfix_records scopes F12 to Hotfix only and does NOT duplicate the Feature F12 failure
        code, failed, out = run(files)
        self.assertEqual((code, failed), (0, set()), out)
        self.assertIn('跳过｜F12 等待项与关口状态（仅紧急修复补确认；新功能/新项目由 check_feature_records.py 核对）', out)

    def test_p2_2_symmetric_single_owner_f11_and_f12_in_piton_check(self):
        # Hotfix F12 failure must ONLY be reported by check_hotfix_records, NOT check_feature_records
        hotfix_fixture = FIXTURES / 'bad-f12-partial-hotfix-delivered'
        feat = subprocess.run(
            [sys.executable, '-B', str(Path(__file__).with_name('check_feature_records.py')), str(hotfix_fixture), '--today', TODAY],
            capture_output=True, text=True, encoding='utf-8',
        )
        self.assertEqual(feat.returncode, 0, feat.stdout)
        self.assertIn('跳过｜F12', feat.stdout)
        self.assertIn('跳过｜F11', feat.stdout)

        # Feature F11 warning must ONLY be reported by check_feature_records, NOT check_hotfix_records
        files = {
            STA: (
                '| 任务编号 | 当前档位 | 当前状态 | 任务记录链接 |\n'
                '| --- | --- | --- | --- |\n'
                '| 1 | 新功能 | 已交付 | [渲染功能](tasks/1.md) |\n'
            ),
            H + 'tasks/1.md': (
                '任务编号 = 1\n当前状态 = 已交付\n待决定项 = 无\n'
                '档位与理由 = 新功能。渲染升级\n做了什么 = 完成升级\n'
                '验证结果 = [验证](1/verification.md)\n例外登记 = 无\n待办 = 无\n'
            ),
            H + 'tasks/1/verification.md': (
                '已验证\n- 改后：无头浏览器 Chrome WebGL 验证\n'
                '  命令 = node scripts/check-privacy.mjs\n'
                '  输出 = headless Chrome WebGL screenshot ok\n'
                '未验证\n- 无\n已知问题\n- 无\n'
            ),
        }
        code, failed, out = run(files)
        self.assertEqual((code, failed), (0, set()), out)
        self.assertIn('跳过｜F11', out)
        self.assertNotIn('验证证据一致性提示', out)

    def test_missing_input_is_readable_not_traceback(self):
        for name, files in {
            '空任务目录': {STA: STATUS, H + 'tasks/.keep': ''},
            '没有 piton': {'readme.txt': 'x\n'},
        }.items():
            with self.subTest(name):
                code, _, out = run(files)
                self.assertEqual(code, 1, out)
                self.assertNotIn('Traceback', out)
                self.assertRegex(out, '失败｜')
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, {STA: STATUS, TASK: ''})
            (Path(tmp) / TASK).write_bytes(b'\xff\xfe\x00bad')
            result = subprocess.run([sys.executable, '-B', str(SCRIPT), tmp, '--today', TODAY], capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn('读取失败', result.stdout)
        self.assertNotIn('Traceback', result.stdout + result.stderr)

    def test_missing_project_directory(self):
        result = subprocess.run([sys.executable, '-B', str(SCRIPT), '/nonexistent/e4-project'], capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(result.returncode, 2)
        self.assertIn('Project directory does not exist', result.stdout)
        self.assertNotIn('Traceback', result.stdout + result.stderr)

    def test_today_forms(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, base())
            for value, code in (('2026-12-07', 0), ('2026-12-07T10:00:00+08:00', 0), ('2026-12-07 10:00', 0), ('12/07', 2), ('2026-12-07 随便', 2), ('2026-13-01', 2)):
                with self.subTest(value):
                    result = subprocess.run([sys.executable, '-B', str(SCRIPT), tmp, '--today', value], capture_output=True, text=True, encoding='utf-8')
                    self.assertEqual(result.returncode, code, result.stdout + result.stderr)
                    self.assertNotIn('Traceback', result.stdout + result.stderr)
            today = datetime.now().astimezone().date()
            for days, code, expected in ((0, 0, '通过｜F6 到期未补'),
                                          (-2, 1, '提醒｜F6 到期未补')):
                recovered = today + timedelta(days=days)
                due = recovered + timedelta(days=1)
                write(tmp, deadline(recovered.isoformat(), due.isoformat()))
                result = subprocess.run([sys.executable, '-B', str(SCRIPT), tmp], capture_output=True, text=True, encoding='utf-8')
                self.assertEqual(result.returncode, code, result.stdout)
                self.assertIn(expected, result.stdout)
                self.assertNotIn('Traceback', result.stdout + result.stderr)

    def test_fixtures_match_expectations(self):
        cases = sorted(p for p in FIXTURES.iterdir() if (p / 'expect').is_file())
        self.assertGreaterEqual(len(cases), 6)
        for case in cases:
            with self.subTest(case.name):
                want, contains, args = None, [], ['--today', TODAY]
                for line in (case / 'expect').read_text(encoding='utf-8').splitlines():
                    key, _, value = line.partition('=')
                    if key.strip() == 'exit':
                        want = int(value)
                    elif key.strip() == 'contains':
                        contains.append(value.strip())
                    elif key.strip() == 'args':
                        args = value.split()
                result = subprocess.run([sys.executable, '-B', str(SCRIPT), str(case)] + args, capture_output=True, text=True, encoding='utf-8')
                self.assertEqual(result.returncode, want, result.stdout)
                for text in contains:
                    self.assertIn(text, result.stdout)
                self.assertNotIn('Traceback', result.stdout + result.stderr)

    def test_fixture_set_covers_required_cases(self):
        names = {p.name for p in FIXTURES.iterdir() if p.is_dir()}
        for required in ('ok-hotfix-rollback', 'ok-hotfix-no-rollback', 'bad-f5-no-report', 'bad-f6-overdue', 'ok-f6-not-due', 'ok-f6-backfilled'):
            self.assertIn(required, names)


class MomentHelpers(unittest.TestCase):
    def test_parse_moment_forms(self):
        for text, has_time, offset in (
            ('2026-11-25', False, None),
            ('2026-11-25 09:40', True, None),
            ('2026-11-25T09:40:30', True, None),
            ('2026-11-25T09:40:00+08:00', True, timedelta(hours=8)),
            ('2026-11-25T09:40:00Z', True, timedelta()),
            ('2026-11-25T09:40:00-0530', True, -timedelta(hours=5, minutes=30)),
            ('2026-11-25 09:40（北京时间），见[记录](a.md)', True, None),
        ):
            with self.subTest(text):
                moment = chk.parse_moment(text)
                self.assertIsNotNone(moment)
                self.assertEqual((moment.has_time, moment.offset), (has_time, offset))

    def test_parse_moment_rejects(self):
        for text in ('', '明天', '2026-13-01', '2026-02-30', '2026-11-25x', '11-25', '25/11/2026'):
            with self.subTest(text):
                self.assertIsNone(chk.parse_moment(text))

    def test_overdue(self):
        m = chk.parse_moment
        cases = [
            ('截止日期 当天', '2026-12-07', '2026-12-07', False),
            ('截止日期 次日', '2026-12-07', '2026-12-08', True),
            ('带时刻 已过', '2026-12-07T10:00:00+08:00', '2026-12-07T10:00:01+08:00', True),
            ('带时刻 未到', '2026-12-07T10:00:00+08:00', '2026-12-07T09:59:59+08:00', False),
            ('不同时区按绝对时刻比', '2026-12-07T10:00:00+08:00', '2026-12-07T03:00:00+00:00', True),
            ('时区缺一边', '2026-12-07T10:00:00+08:00', '2026-12-07T12:00:00', None),
            ('当前只给日期 同日', '2026-12-07T10:00:00+08:00', '2026-12-07', None),
            ('当前只给日期 次日', '2026-12-07T10:00:00+08:00', '2026-12-08', True),
            ('当前只给日期 前一日', '2026-12-07T10:00:00+08:00', '2026-12-06', False),
        ]
        for name, due, now, expected in cases:
            with self.subTest(name):
                self.assertIs(chk.overdue(m(due), m(now)), expected)

    def test_default_gap_and_before(self):
        m = chk.parse_moment
        self.assertIs(chk.default_gap(m('2026-12-07T09:40:00+08:00'), m('2026-12-08T09:40:00+08:00')), True)
        self.assertIs(chk.default_gap(m('2026-12-07T09:40:00+08:00'), m('2026-12-08T10:00:00+08:00')), False)
        self.assertIs(chk.default_gap(m('2026-12-07'), m('2026-12-08')), True)
        self.assertIsNone(chk.default_gap(m('2026-12-07'), m('2026-12-08T09:40:00+08:00')))
        self.assertIs(chk.before(m('2026-12-06T09:00:00+08:00'), m('2026-12-07T09:00:00+08:00')), True)
        self.assertIs(chk.before(m('2026-12-07'), m('2026-12-07T09:00:00+08:00')), False)

    def test_parse_now(self):
        self.assertFalse(chk.parse_now('2026-12-07').has_time)
        self.assertTrue(chk.parse_now('2026-12-07T10:00:00+08:00').has_time)
        self.assertTrue(chk.parse_now(None).has_time)
        for bad in ('今天', '2026-12-07 随便', '2026-12-32'):
            with self.assertRaises(ValueError):
                chk.parse_now(bad)


if __name__ == '__main__':
    unittest.main()
