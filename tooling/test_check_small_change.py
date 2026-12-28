#!/usr/bin/env python3
'''批量跑 check_small_change.py 的样例：应通过的退出码为 0，应拦截的由对应规则报失败。

用法：python3 tooling/test_check_small_change.py [-v]
每个样例在临时目录里生成一个小项目，不改仓库文件。
'''

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name('check_small_change.py')

STATUS = '''| 任务编号 | 当前档位 | 当前状态 | 任务记录链接 |
| --- | --- | --- | --- |
| 1 | 小改动 | 已交付 | [侧栏换图标](tasks/1.md) |
'''

RECORD = '''任务编号 = 1
当前状态 = 已交付
档位与理由 = 小改动。使用现有图标资源，仅修改订单页侧栏的图标引用
完成标准 = 订单页侧栏显示新图标；图标文件缺失时显示占位图标
做了什么 = 把侧栏图标引用改为 icons/order-v2.svg，其他页面未改
验证结果
已验证
- 改前：侧栏仍显示旧图标
  最小复现 = 是
  命令 = python3 -m pytest tests/test_sidebar.py
  输出 = 1 failed，断言图标路径为 order-v2.svg
- 改后：侧栏显示新图标
  最小复现 = 是
  命令 = python3 -m pytest tests/test_sidebar.py
  输出 = 1 passed
  完整输出 = [改后完整输出](../logs/1.txt)
未验证
- 无
已知问题
- 无
例外登记 = 无
待办
- 无
'''


def base():
    return {
        'piton/status.md': STATUS,
        'piton/tasks/1.md': RECORD,
        'piton/logs/1.txt': 'ok\n',
    }


def sub(files, path, old, new):
    assert old in files[path], f'样例文本里找不到：{old}'
    files[path] = files[path].replace(old, new, 1)
    return files


REC = 'piton/tasks/1.md'
STA = 'piton/status.md'


def c_f1_empty():
    return sub(base(), REC, '小改动。使用现有图标资源，仅修改订单页侧栏的图标引用', '')


def c_f1_tier_only():
    return sub(base(), REC, '小改动。使用现有图标资源，仅修改订单页侧栏的图标引用', '小改动。')


def c_f4_no_record():
    files = base()
    del files[REC]
    return files


def c_f4_after_only():
    files = base()
    text = files[REC]
    start, end = text.index('- 改前'), text.index('- 改后')
    files[REC] = text[:start] + text[end:]
    return files


def c_f4_no_criteria():
    return sub(base(), REC, '完成标准 = 订单页侧栏显示新图标；图标文件缺失时显示占位图标\n', '')


def dup_row():
    files = base()
    files[STA] += '| 1 | 小改动 | 已交付 | [重复行](tasks/1.md) |\n'
    return files


def c_f9_wrong_link():
    files = base()
    files[STA] += '| 2 | 小改动 | 进行中 | [另一任务](tasks/1.md) |\n'
    files['piton/tasks/2.md'] = RECORD.replace('任务编号 = 1', '任务编号 = 2').replace('当前状态 = 已交付', '当前状态 = 进行中')
    return files


def c_f9_dead_link():
    return sub(base(), STA, 'tasks/1.md', 'tasks/9.md')


def c_f9_missing_section():
    return sub(base(), REC, '例外登记 = 无\n', '')


def c_f9_placeholder():
    return sub(base(), REC, '把侧栏图标引用改为 icons/order-v2.svg，其他页面未改', '<实际改动>')


def c_f9_empty_log_placeholders():
    return sub(base(), REC, '  命令 = python3 -m pytest tests/test_sidebar.py\n  输出 = 1 passed',
               '  命令 = <可重跑的命令>\n  输出 = <能判定结果的关键输出>')


def c_f10_status_mismatch():
    return sub(base(), STA, '| 小改动 | 已交付 |', '| 小改动 | 进行中 |')


def c_f10_tier_mismatch():
    return sub(base(), STA, '| 小改动 | 已交付 |', '| 新功能 | 已交付 |')


def c_f10_bad_status():
    files = sub(base(), REC, '当前状态 = 已交付', '当前状态 = 差不多了')
    return sub(files, STA, '已交付', '差不多了')


def c_f10_backfill_no_source():
    return sub(base(), REC, '待办\n- 无\n', '待办\n- 无\n补记时间 = 2026-12-07 10:00\n')


def p_f10_backfill_missing_note():
    return sub(base(), REC, '待办\n- 无\n', '待办\n- 无\n补记时间 = 2026-12-07 10:00\n缺失的证据 = 改前的完整输出\n')


def c_f11_no_command():
    return sub(base(), REC, '  命令 = python3 -m pytest tests/test_sidebar.py\n  输出 = 1 passed', '  输出 = 1 passed')


def c_f11_dead_full_output():
    return sub(base(), REC, '../logs/1.txt', '../logs/none.txt')


def c_f11_baseline_no_evidence():
    return sub(base(), REC, '已知问题\n- 无\n', '已知问题\n- 基线：test_label_tail 改前改后都失败\n')


def c_f11_attempt_no_status():
    return sub(base(), REC, '已知问题\n- 无\n', '已知问题\n- 第一次改法让侧栏折叠失效\n')


def p_f11_baseline_with_evidence():
    files = sub(base(), REC, '已知问题\n- 无\n', '已知问题\n- 基线：test_label_tail 改前改后都失败\n')
    return sub(files, REC, '未验证\n', '- 基线：套件里 test_label_tail 失败\n  命令 = python3 -m pytest tests/test_label.py\n  输出 = 1 failed，改前改后相同\n未验证\n')


def p_f11_attempt_with_status():
    return sub(base(), REC, '已知问题\n- 无\n', '已知问题\n- 第一次改法让侧栏折叠失效\n  处理状态 = 已撤回\n')


def c_f1_section_form():
    files = sub(base(), REC, '档位与理由 = 小改动。使用现有图标资源，仅修改订单页侧栏的图标引用\n', '档位与理由\n- 小改动。使用现有图标资源\n')
    return sub(files, REC, '完成标准 = 订单页侧栏显示新图标；图标文件缺失时显示占位图标\n', '')


def c_f9_link_not_task():
    return sub(base(), STA, 'tasks/1.md', 'logs/1.txt')


def c_f10_bad_stamp():
    return sub(base(), REC, '待办\n- 无\n', '待办\n- 无\n补记时间 = 2026-13-45 99:99\n缺失的证据 = 改前的完整输出\n')


def c_f10_source_none():
    return sub(base(), REC, '待办\n- 无\n', '待办\n- 无\n补记时间 = 2026-12-07\n可核对的来源 = 无\n')


def c_f11_nul_link():
    return sub(base(), REC, '../logs/1.txt', '../logs/%00.txt')


def p_output_with_angle_brackets():
    return sub(base(), REC, '  输出 = 1 passed\n', '  输出 = 1 passed <Response [404]> 已记录\n')


def p_trailing_period_none():
    files = sub(base(), REC, '例外登记 = 无\n', '例外登记 = 无。\n')
    return sub(files, REC, '已知问题\n- 无\n', '已知问题\n- 无。\n')


def p_bom():
    files = base()
    for name in (REC, STA):
        files[name] = '﻿' + files[name]
    return files


def p_non_task_file():
    files = base()
    files['piton/tasks/notes.md'] = '随手记\n'
    return files


def p_heading_form():
    return sub(base(), REC, '验证结果\n已验证', '## 验证结果\n### 已验证')


def section(out, rule):
    '''取某条规则在输出里的那一段，让期望文字只在对应规则下查找。'''
    kind = '报警' if rule.endswith('报警') else '失败'
    name = rule.removesuffix('报警')
    lines, hit = [], False
    for line in out.splitlines():
        if line.startswith(f'{kind}｜{name} '):
            hit = True
            lines.append(line)
        elif hit and line.startswith('  - '):
            lines.append(line)
        else:
            hit = False
    return '\n'.join(lines)


TODAY = '2026-12-07'
EXC = '''例外登记
- 哪条规则 = C6
  为什么 = 首版把读表和生成提醒放在一个文件，共 380 行
  影响范围 = reminder.py 的文件长度检查
  到期日 = 2026-12-10
  谁批准 = 小林
  答复链接 = [批准临时例外的答复](../logs/reply.txt)
  状态 = 有效
'''
ACTIVE = '  状态 = 有效\n'
DEFER = '  状态 = 已延期\n  新到期日 = 2026-12-20\n  延期批准人 = 小林\n'


def exc(old=None, new=''):
    files = sub(base(), REC, '例外登记 = 无\n', EXC)
    files['piton/logs/reply.txt'] = 'approved\n'
    return sub(files, REC, old, new) if old else files


LINKED_EVIDENCE = '''已验证
- 改后：侧栏显示新图标
  命令 = python3 -m pytest tests/test_sidebar.py
  输出 = 1 passed
  完整输出 = [改后完整输出](../../logs/1.txt)
未验证
- 无
已知问题
- 无
'''

LINKED_EXCEPTION = '''例外登记
- 哪条规则 = C6
  为什么 = 首版文件 380 行，拆分要改测试导入
  影响范围 = reminder.py 的文件长度检查
  到期日 = 2026-12-10
  谁批准 = 小林
  答复链接 = [批准答复](../../logs/1.txt)
  状态 = 有效
'''


def linked_verification(evidence=LINKED_EVIDENCE):
    files = base()
    start, end = RECORD.index('验证结果\n'), RECORD.index('例外登记 = 无')
    files[REC] = RECORD[:start] + '验证结果 = [验证记录](../evidence/1/verification.md)\n' + RECORD[end:]
    files['piton/evidence/1/verification.md'] = evidence
    return files


def linked_exception():
    files = sub(base(), REC, '例外登记 = 无', '例外登记 = [例外登记](../exceptions/1/register.md)')
    files['piton/exceptions/1/register.md'] = LINKED_EXCEPTION
    return files


def p_f4_after_only_unregistered():
    files = c_f4_after_only()
    files[REC] = files[REC].replace('  最小复现 = 是\n', '')
    return files


def c_f11_linked_no_command():
    return linked_verification(LINKED_EVIDENCE.replace('  命令 = python3 -m pytest tests/test_sidebar.py\n', ''))


def c_f11_linked_bad_output():
    return linked_verification(LINKED_EVIDENCE.replace('../../logs/1.txt', '../../logs/none.txt'))


def c_f11_linked_dead():
    return sub(linked_verification(), REC, '../evidence/1/verification.md', '../evidence/9/verification.md')


def add_task(files, record, tier='小改动'):
    files['piton/tasks/2.md'] = record.replace('任务编号 = 1', '任务编号 = 2', 1)
    files[STA] += f'| 2 | {tier} | 已交付 | [另一任务](tasks/2.md) |\n'
    return files


def shared_entry(build, path):
    files = sub(build(), REC, path, path + '#first')
    return add_task(files, files[REC].replace('#first', '#second'))


def c_f9_feature_missing_columns():
    files = linked_verification(LINKED_EVIDENCE.replace('已知问题\n- 无\n', ''))
    sub(files, REC, '档位与理由 = 小改动。', '档位与理由 = 新功能。')
    return sub(files, STA, '| 小改动 |', '| 新功能 |')


def c_f4_repro_counts():
    files = sub(base(), REC, '- 改后', '- 改前：另一场景\n  最小复现 = 是\n  命令 = pytest\n  输出 = 1 failed\n- 改后')
    return sub(files, REC, '最小复现 = 是\n', '最小复现 = 是。\n')


def p_m5_rule_from_basis():
    files = linked_exception()
    path = 'piton/exceptions/1/register.md'
    sub(files, path, '- 哪条规则 = C6\n  为什么', '- 为什么')
    files[path] += files[path].split('\n', 1)[1] + '\n依据\n哪条规则 = C6\n'
    return files


def p_f9_chinese_log():
    files = linked_verification()
    path = 'piton/evidence/1/verification.md'
    sub(files, path, '  输出 = 1 passed', '  输出 = 1 passed\n    <错误> != <正确>')
    return sub(files, path, '  命令 = python3', '  命令 = <参数> python3')


def p_f11_equal_in_output():
    return sub(base(), REC, '  输出 = 1 passed', '  输出 =\n    expected = 1')


def p_f4_criteria_list():
    return sub(base(), REC, '完成标准 = 订单页侧栏显示新图标；图标文件缺失时显示占位图标',
               '完成标准 =\n- 订单页侧栏显示新图标\n- 图标文件缺失时显示占位图标')


PASS = [
    ('基准样例', base),
    ('补记写明缺失的证据', p_f10_backfill_missing_note),
    ('基线问题有单列证据', p_f11_baseline_with_evidence),
    ('失败尝试有处理状态', p_f11_attempt_with_status),
    ('M5 到期前一天', exc, '2026-12-09'),
    ('M5 到期当天仍不报警', exc, '2026-12-10'),
    ('M5 到期后但已处理', lambda: exc(ACTIVE, '  状态 = 已处理\n'), '2026-12-11'),
    ('M5 延期后未到新到期日', lambda: exc(ACTIVE, DEFER), '2026-12-11'),
    ('M5 延期当天仍不报警', lambda: exc(ACTIVE, DEFER), '2026-12-20'),
    ('输出里有 <Response [404]> 不算占位', p_output_with_angle_brackets),
    ('「无。」不当成条目', p_trailing_period_none),
    ('带 BOM 的记录与总览', p_bom),
    ('tasks 下非数字文件名不参与', p_non_task_file),
    ('栏目用 Markdown 标题写法', p_heading_form),
    ('只写改后、没登记最小复现', p_f4_after_only_unregistered),
    ('验证结果写成链接，证据在所指文件', linked_verification),
    ('例外登记写成链接，未到期', linked_exception, '2026-12-09'),
    ('最小复现的是允许带中文句号和空白', lambda: sub(base(), REC, '最小复现 = 是\n', '最小复现 =  是。 \n')),
    ('最小复现的是允许带英文句号和空白', lambda: sub(base(), REC, '最小复现 = 是\n', '最小复现 = 是 .\n')),
    ('例外条目共用依据段规则编号', p_m5_rule_from_basis),
    ('链接文件的命令和输出续行含中文尖括号', p_f9_chinese_log),
    ('任务文件的输出含中文尖括号',
     lambda: sub(base(), REC, '  输出 = 1 passed', '  输出 = <错误> != <正确>')),
    ('输出含单个中文尖括号和日志续行',
     lambda: sub(base(), REC, '  输出 = 1 passed', '  输出 = <错误>\n    日志：expected = 1')),
    ('缩进的未知等号行是输出续行', p_f11_equal_in_output),
    ('完成标准以空值起头后接列表', p_f4_criteria_list),
    ('完成标准写成小节和列表', lambda: sub(p_f4_criteria_list(), REC, '完成标准 =\n', '完成标准\n')),
    ('完整输出为空', lambda: sub(base(), REC, ' = [改后完整输出](../logs/1.txt)', ' =')),
    ('完整输出写无', lambda: sub(base(), REC, ' = [改后完整输出](../logs/1.txt)', ' = 无')),
]

BLOCK = [
    ('F1', '理由栏为空', c_f1_empty, '为空'),
    ('F1', '只有档位没有理由', c_f1_tier_only, '没有理由'),
    ('F4', '场景 17：总览有小改动但没建记录', c_f4_no_record, '没有任务记录'),
    ('F4', '场景 14：只有改后结果', c_f4_after_only, '须成对'),
    ('F4', '没有完成标准', c_f4_no_criteria, '完成标准'),
    ('F9', '同编号两行', dup_row, '应唯一'),
    ('F9', '链接指向另一任务的记录', c_f9_wrong_link, '指向任务 1'),
    ('F9', '链接打不开', c_f9_dead_link, '打不开'),
    ('F9', '缺必填栏目', c_f9_missing_section, '例外登记'),
    ('F9', '模板占位没填', c_f9_placeholder, '占位'),
    ('F9', '改后命令和输出的模板占位没填', c_f9_empty_log_placeholders, '<可重跑的命令> 等 2 处'),
    ('F10', '记录已交付、总览仍进行中', c_f10_status_mismatch, '总览状态'),
    ('F10', '总览档位与记录不一致', c_f10_tier_mismatch, '总览档位'),
    ('F10', '状态不在状态表内', c_f10_bad_status, '不在状态表'),
    ('F10', '补记没有来源也没有缺失说明', c_f10_backfill_no_source, '补记没有'),
    ('F11', '验证条目缺命令', c_f11_no_command, '缺「命令」'),
    ('F11', '完整输出链接打不开', c_f11_dead_full_output, '打不开'),
    ('F11', '场景 19：登记基线失败但没有单列证据', c_f11_baseline_no_evidence, '没有单列'),
    ('F11', '失败尝试没有处理状态', c_f11_attempt_no_status, '处理状态'),
    ('M5报警', '到期次日仍为有效', exc, '已于 2026-12-10 到期', '2026-12-11'),
    ('M5报警', '延期后又过了新到期日', lambda: exc(ACTIVE, DEFER), '延期后仍已于 2026-12-20', '2026-12-21'),
    ('M5', '已延期但没写新到期日', lambda: exc(ACTIVE, '  状态 = 已延期\n'), '已延期，须有', '2026-12-09'),
    ('M5', '新到期日不晚于原到期日', lambda: exc(ACTIVE, DEFER.replace('2026-12-20', '2026-12-10')), '须晚于', '2026-12-09'),
    ('M5', '缺谁批准', lambda: exc('  谁批准 = 小林\n', ''), '缺「谁批准」', '2026-12-09'),
    ('M5', '场景 14：用「有空再补」代替到期日', lambda: exc('到期日 = 2026-12-10', '到期日 = 有空再补'), '应写成 YYYY-MM-DD', '2026-12-09'),
    ('M5', '答复链接打不开', lambda: exc('../logs/reply.txt', '../logs/none.txt'), '打不开', '2026-12-09'),
    ('M5', '状态不在取值表内', lambda: exc(ACTIVE, '  状态 = 搁置\n'), '须是', '2026-12-09'),
    ('F1', '档位写成小节，绕过其余检查', c_f1_section_form, '须写成单行'),
    ('F9', '总览链接指到非任务记录的文件', c_f9_link_not_task, '应指向 piton/tasks/1.md'),
    ('F10', '补记时间不是真实日期', c_f10_bad_stamp, '应写成'),
    ('F10', '来源写「无」又没有缺失说明', c_f10_source_none, '补记没有'),
    ('F11', '链接含 %00 不崩溃', c_f11_nul_link, '无法解析'),
    ('F11', '所指文件里的验证条目缺命令', c_f11_linked_no_command, '缺「命令」'),
    ('F11', '所指文件里的完整输出链接按所指文件解析', c_f11_linked_bad_output, '打不开'),
    ('F11', '验证结果的链接打不开', c_f11_linked_dead, '打不开'),
    ('M5报警', '所指文件里的例外已过期', linked_exception, '已于 2026-12-10 到期', '2026-12-11'),
    ('F9', '不同锚点共享验证入口',
     lambda: shared_entry(linked_verification, '../evidence/1/verification.md'), '任务 1、2'),
    ('M5', '不同锚点共享例外入口',
     lambda: shared_entry(linked_exception, '../exceptions/1/register.md'), '任务 1、2'),
    ('M5', '例外入口只有标题',
     lambda: sub(linked_exception(), 'piton/exceptions/1/register.md', LINKED_EXCEPTION, '例外登记\n'),
     '确无例外请写成「例外登记 = 无」'),
    ('M5', '例外入口只链接到自身且无条目',
     lambda: sub(base(), REC, '例外登记 = 无', '例外登记 = [登记](1.md#例外登记)'),
     '确无例外请写成「例外登记 = 无」'),
    ('M5', '例外入口缺标题',
     lambda: sub(linked_exception(), 'piton/exceptions/1/register.md', LINKED_EXCEPTION, '无\n'),
     '缺「例外登记」'),
    ('M5', '缺条目规则编号时不能读取引用方文件的依据',
     lambda: sub(sub(linked_exception(), REC, '待办\n', '依据\n哪条规则 = C6\n待办\n'),
                 'piton/exceptions/1/register.md', '- 哪条规则 = C6\n  为什么', '- 为什么'),
     '缺「哪条规则」'),
    ('F9', '非小改动的验证入口缺三栏之一', c_f9_feature_missing_columns, '缺验证结果栏「已知问题」'),
    ('F4', '最小复现改前与改后数量不等', c_f4_repro_counts, '改前 2 条、改后 1 条'),
    ('F4', '最小复现写在顶层',
     lambda: sub(base(), REC, '验证结果\n', '最小复现 = 是\n验证结果\n'), '只能写在'),
    ('F4', '最小复现写在未验证条目',
     lambda: sub(base(), REC, '未验证\n- 无', '未验证\n- 尚未检查\n  最小复现 = 是'), '只能写在'),
    ('F4', '最小复现写在已知问题条目',
     lambda: sub(base(), REC, '已知问题\n- 无', '已知问题\n- 待处理\n  处理状态 = 待处理\n  最小复现 = 是'),
     '只能写在'),
    ('F4', '最小复现写在验证入口顶层',
     lambda: linked_verification('最小复现 = 是\n' + LINKED_EVIDENCE), '只能写在'),
    ('F4', '最小复现写在已验证的基线条目',
     lambda: sub(base(), REC, '- 改前：', '- 基线：'), '只能写在'),
    ('F10', '只填写补记来源',
     lambda: sub(base(), REC, '待办\n', '可核对的来源 = [输出](../logs/1.txt)\n待办\n'), '缺「补记时间」'),
    ('F10', '只填写缺失的补记证据',
     lambda: sub(base(), REC, '待办\n', '缺失的证据 = 改前输出\n待办\n'), '缺「补记时间」'),
]


def run(files, today=TODAY, *, locale=None):
    with tempfile.TemporaryDirectory() as tmp:
        for name, text in files.items():
            path = Path(tmp) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding='utf-8')
        args = [sys.executable, '-B', str(SCRIPT), tmp, '--today', today]
        if locale is not None:
            args.extend(['--locale', str(Path(tmp) / locale)])
        result = subprocess.run(args, capture_output=True, text=True, encoding='utf-8')
    # 「失败」是格式或一致性问题，「报警」是到期未处理；后者在规则名后加「报警」以便区分。
    found = re.findall(r'^(失败|报警)｜([FM][0-9]+)', result.stdout, re.M)
    return result.returncode, {rule + ('报警' if kind == '报警' else '') for kind, rule in found}, result.stdout


class SmallChangeChecks(unittest.TestCase):
    def test_pass(self):
        for name, build, *when in PASS:
            with self.subTest(name):
                code, failed, out = run(build(), *when)
                self.assertEqual((code, failed), (0, set()), out)

    def test_block(self):
        for rule, name, build, needle, *when in BLOCK:
            with self.subTest(f'{rule} {name}'):
                code, failed, out = run(build(), *when)
                self.assertEqual(code, 1, out)
                self.assertIn(rule, failed, out)
                self.assertIn(needle, section(out, rule))

    def test_each_rule_has_a_block_case(self):
        self.assertEqual({rule for rule, *_ in BLOCK}, {'F1', 'F4', 'F9', 'F10', 'F11', 'M5', 'M5报警'})

    def test_new_project_is_reported_absent_not_passed(self):
        files = sub(base(), REC, '档位与理由 = 小改动。', '档位与理由 = 新项目。')
        files = sub(files, STA, '| 小改动 |', '| 新项目 |')
        code, failed, out = run(files)
        self.assertEqual((code, failed), (0, set()), out)
        self.assertIn('缺席｜F1 任务 1 是新项目', out)
        self.assertNotIn('通过｜F1 ', out)

    def test_mixed_tiers_report_unchecked_project_links(self):
        record = RECORD.replace('档位与理由 = 小改动。', '档位与理由 = 新项目。', 1)
        code, failed, out = run(add_task(base(), record, '新项目'))
        self.assertEqual((code, failed), (0, set()), out)
        self.assertIn('通过｜F1 档位与理由（检查 1 项，另有 1 个新项目任务的档位确认链接未检查）', out)
        self.assertIn('缺席｜F1 任务 2 是新项目', out)

    def test_project_locale_is_used(self):
        files = base()
        files['piton/locales/zh.json'] = '{"field": {}}'
        code, failed, out = run(files)
        self.assertEqual((code, failed), (0, set()), out)
        self.assertTrue(out.startswith('提示｜项目 locale '), out)
        self.assertTrue(out.splitlines()[0].endswith(' 等'), out)

        sub(files, REC, '档位与理由 = 小改动。使用现有图标资源，仅修改订单页侧栏的图标引用', '档位与理由 = 小改动。')
        code, failed, out = run(files)
        self.assertEqual((code, failed), (1, {'F1'}), out)
        self.assertTrue(out.startswith('提示｜项目 locale '), out)

    def test_project_locale_overrides_tier(self):
        files = base()
        locale = 'custom-locale.json'
        files[locale] = '{"tier": {"small_change": "小修"}}'
        sub(files, STA, '| 小改动 |', '| 小修 |')
        sub(files, REC, '档位与理由 = 小改动。', '档位与理由 = 小修。')
        code, failed, out = run(files, locale=locale)
        self.assertEqual((code, failed), (0, set()), out)
        self.assertTrue(out.startswith('提示｜项目 locale '), out)
        self.assertNotIn('失败｜', out)

        sub(files, REC, '档位与理由 = 小修。', '档位与理由 = 小改动。')
        code, failed, out = run(files, locale=locale)
        self.assertEqual((code, failed), (1, {'F1'}), out)

    def test_invalid_project_locale(self):
        for content in ('{"field":', '[]', '{"tier": "坏值"}', '{"field": null}', '{"status": []}'):
            with self.subTest(content):
                files = base()
                files['locales/zh.json'] = content
                code, _, out = run(files)
                self.assertEqual(code, 2, out)
                self.assertTrue(out.startswith('失败｜locale '), out)
                self.assertIn('无法读取', out)

    def test_old_project_locale_fills_repro_and_yes(self):
        locale = json.loads((SCRIPT.parents[1] / 'locales' / 'zh.json').read_text(encoding='utf-8'))
        del locale['field']['repro']
        del locale['yes']
        files = base()
        files['piton/locales/zh.json'] = json.dumps(locale)
        code, failed, out = run(files)
        self.assertEqual((code, failed), (0, set()), out)
        self.assertTrue(out.startswith('提示｜项目 locale '), out)
        self.assertIn('缺少 2 个键，已用套件自带的值补上：field.repro、yes', out.splitlines()[0])

    def test_f2_blocks_small_change_with_recorded_risk_category(self):
        files = base()
        sub(files, REC, '档位与理由 = 小改动。', '类别 = 权限与认证\n档位与理由 = 小改动。')
        code, failed, out = run(files)
        self.assertEqual((code, failed), (1, {'F2'}), out)
        self.assertIn('权限与认证', out)

        files_ok = base()
        sub(files_ok, REC, '档位与理由 = 小改动。', '类别 = 无\n档位与理由 = 小改动。')
        code_ok, failed_ok, out_ok = run(files_ok)
        self.assertEqual((code_ok, failed_ok), (0, set()), out_ok)

    def test_explicit_todo_placeholder_in_output_is_rejected_and_fences_stay_clean(self):
        files = base()
        sub(files, REC, '输出 = 1 passed', '输出 = 1 passed\n    <TODO: paste full output>')
        code, failed, out = run(files)
        self.assertEqual((code, failed), (1, {'F9'}), out)
        self.assertIn('<TODO: paste full output>', out)

        fenced = base()
        sub(fenced, REC, '做了什么 = 把侧栏图标引用改为 icons/order-v2.svg，其他页面未改',
            '做了什么 = 把侧栏图标引用改为 icons/order-v2.svg，其他页面未改\n```diff\n- old_icon\n+ new_icon\n```')
        code_f, failed_f, out_f = run(fenced)
        self.assertEqual((code_f, failed_f), (0, set()), out_f)

    def test_v050_evidence_sanity_hint_in_small_change(self):
        mismatch = base()
        sub(mismatch, REC,
            '- 改后：侧栏显示新图标\n  最小复现 = 是\n  命令 = python3 -m pytest tests/test_sidebar.py\n  输出 = 1 passed',
            '- 改后：Playwright 截图验证侧栏图标\n  最小复现 = 是\n  命令 = npx eslint src/\n  输出 = Playwright screenshot ok')
        code, failed, out = run(mismatch)
        self.assertEqual((code, failed), (0, set()), out)
        self.assertIn('提醒｜F11 验证证据一致性提示', out)
        self.assertIn('npx eslint src/', out)

        clean = base()
        sub(clean, REC,
            '  命令 = python3 -m pytest tests/test_sidebar.py\n  输出 = 1 passed',
            '  命令 = node scripts/check-privacy.mjs\n  输出 = PRIVACY_HITS=0')
        code_ok, failed_ok, out_ok = run(clean)
        self.assertEqual((code_ok, failed_ok), (0, set()), out_ok)
        self.assertNotIn('验证证据一致性提示', out_ok)


if __name__ == '__main__':
    unittest.main()
