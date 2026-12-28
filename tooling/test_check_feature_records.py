#!/usr/bin/env python3
'''check_feature_records.py 的样例：应通过的退出码为 0，应拦截的由对应规则报失败，歧义项输出缺席。

用法：python3 tooling/test_check_feature_records.py [-v]
每个样例在临时目录里生成一个小项目，不改仓库文件。每条规则的函数既经命令行跑，也直接调用。
'''

import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

if __package__:
    from . import check_feature_records as cfr
    from .record_io import current_tier, entry_refs, load_locale, locate_entry, parse_record, ref_items, tier_prefix
else:
    import check_feature_records as cfr
    from record_io import current_tier, entry_refs, load_locale, locate_entry, parse_record, ref_items, tier_prefix

SCRIPT = Path(__file__).with_name('check_feature_records.py')
KIT = SCRIPT.parents[1]
TODAY = '2026-12-07'
FIXTURES = SCRIPT.parent / 'fixtures' / SCRIPT.stem
H = 'piton/'
STA, TASK, D = H + 'status.md', H + 'tasks/1.md', H + 'tasks/1/'
CONF, VER, REQ, OUT = D + 'confirmations/1.md', D + 'verification.md', D + 'reviews/1-request.md', D + 'reviews/1-outcome.md'
SPEC, SCEN, PRD = D + 'specification.md', D + 'scenarios.md', D + 'prd.md'

STATUS = '''| 任务编号 | 当前档位 | 当前状态 | 任务记录链接 |
| --- | --- | --- | --- |
| 1 | 新功能 | 已交付 | [分期提醒](tasks/1.md) |
'''

TASK_TEXT = '''任务编号 = 1
当前状态 = 已交付
待决定项 = 无
档位与理由 = 新功能。需要新增分期列并按期提醒，影响读表、筛选和发信
主线目标与当前小目标
- 主线目标 = R1，见[需求文档](1/prd.md#R1)
- 当前小目标 = 生成提醒文本。验证：python -m pytest tests/test_reminder.py
- 已完成 生成提醒文本
  验证证据 = [提醒文本验证](1/verification.md#已验证)
确认记录
- [新功能实现前确认](1/confirmations/1.md)
送审请求
- [初版送审](1/reviews/1-request.md)
评审结论
- [最终评审结论](1/reviews/1-outcome.md)
做了什么 = 读客户表并生成提醒文本
验证结果 = [验证记录](1/verification.md)
例外登记 = 无
待办
- 无
'''

VERIFICATION = '''已验证
- 实现者验证（abc123）
  命令 = python -m pytest tests/test_reminder.py
  输出 = 4 passed
未验证
- 无
已知问题
- 无
交付检查记录
- 当前档位 = 新功能
交付记录
- 交付版本标识 = abc123
  最终评审结论 = [最终评审结论](reviews/1-outcome.md)
'''

CONFIRMATION = '''当前关口 = 新功能实现前确认
关口状态 = 已确认
材料版本
- [规格增量](../specification.md)，s1
- [行为场景](../scenarios.md)，c1
所问事项
- Q1 分期尾款是否按首期、末期各提醒一次？
  确认人 = 小林（项目负责人）
  来源类型 = 人工答复
  答复链接 = [确认按两期提醒](q1-reply.md)，对应 s1、c1
  获确认的范围 = 两期分别提醒
'''

REQUEST = '''任务目标 = 到期前一天生成提醒文本
实际交付范围 = 读客户表并生成提醒文本
已确认的规格或项目决策 = [规格增量](../specification.md)及[确认答复](../confirmations/q1-reply.md)
材料版本
- [规格增量](../specification.md)，s1
- [行为场景](../scenarios.md)，c1
改动版本标识 = abc123
验证证据 = [验证记录](../verification.md)
'''

OUTCOME = '''当前状态 = 已交付
评审结论 = 可交付，无阻塞问题
改动版本标识 = abc123
问题
- [问题一](../verification.md#已验证) 空格邮箱未跳过
  处置状态 = 已复核
  处理决定 = 先去空格再判断
  复核证据 = [修正版复核运行记录](../verification.md#已验证)
'''


def base():
    return {
        STA: STATUS, TASK: TASK_TEXT, VER: VERIFICATION, CONF: CONFIRMATION, REQ: REQUEST, OUT: OUTCOME,
        D + 'confirmations/q1-reply.md': '小林答复：按两期提醒\n',
        SPEC: '材料版本 = s1\n本次行为变化 = 客户表新增分期列\n规格变更 = 增量\n',
        SCEN: '材料版本 = c1\n完成标准 = 下列提醒场景\n上游编号 = R1\n',
        PRD: '材料版本 = p1\n需求\n- R1 到期前一天提醒未付款客户\n',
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


def pending():
    return edit(
        (TASK, '当前状态 = 已交付', '当前状态 = 待确认'),
        (TASK, '待决定项 = 无', '待决定项 = [提醒是否同时发小林一份](1/confirmations/1.md#Q2)'),
        (STA, '已交付', '待确认'),
        (CONF, '关口状态 = 已确认', '关口状态 = 待确认'),
        (CONF, '  获确认的范围 = 两期分别提醒\n',
         '  获确认的范围 = 两期分别提醒\n- Q2 提醒是否同时发小林一份？\n  来源类型 = 系统回执\n'),
    )


def early():
    '''只有任务记录，还在进行中：未走到的确认、送审、结论不要求。'''
    files = {STA: STATUS.replace('已交付', '进行中'), TASK: '''任务编号 = 1
当前状态 = 进行中
待决定项 = 无
档位与理由 = 新功能。需要新增分期列并按期提醒，影响读表、筛选和发信
做了什么 = 刚开始整理规格
验证结果 = 无
例外登记 = 无
待办
- 无
'''}
    return files


def reassessed():
    return edit((TASK, '档位与理由 = 新功能。', '''档位与理由 = 小改动。初查只看到换一个文案。
重判记录
- 发现时点 = 2026-11-16 10:20，只读核对发信函数时
  原档位 = 小改动
  触发证据 = [发信函数真实投递邮件的位置](1/prd.md#R1)
  类别 = 不可逆操作
  关联范围 = 提醒邮件的发送，所有收件客户
  当前档位 = 新功能
  剩余步骤 = 补齐发送失败的场景，向小林确认后实现、验证并送审。
新功能。'''))


def project():
    status = '''| 任务编号 | 当前档位 | 当前状态 | 任务记录链接 |
| --- | --- | --- | --- |
| 1 | 新项目 | 已交付 | [尾款提醒项目](tasks/1.md) |
'''
    task = '''任务编号 = 1
当前状态 = 已交付
待决定项 = 无
档位与理由 = 新项目。全新的独立小工具
档位确认 = [小林的档位答复](1/confirmations/1.md#Q1)
主线目标与当前小目标
- 主线目标 = R1，见[需求文档](1/prd.md#R1)
- 当前小目标 = 生成提醒文本
确认记录
- [档位](1/confirmations/1.md)
- [意图与边界](1/confirmations/2.md)
- [关键技术决策](1/confirmations/3.md)
送审请求
- [项目送审](1/reviews/1-request.md)
评审结论
- [最终评审结论](1/reviews/1-outcome.md)
做了什么 = 做出首版
验证结果 = [验证记录](1/verification.md)
例外登记 = 无
待办
- 无
'''
    def gate(name, material):
        return f'''当前关口 = {name}
关口状态 = 已确认
材料版本
- {material}
所问事项
- Q1 是否同意？
  来源类型 = 人工答复
  答复链接 = [小林的答复](q1-reply.md)
'''
    files = base()
    files.update({
        STA: status, TASK: task,
        CONF: gate('档位', '[档位与理由](../../1.md)'),
        D + 'confirmations/2.md': gate('意图与边界', '[意图与边界](../intent.md)，i1'),
        D + 'confirmations/3.md': gate('关键技术决策', '[决策记录](../decision.md)'),
        D + 'intent.md': '材料版本 = i1\n目标使用者 = 小林\n',
        D + 'decision.md': '决定 = 用定时脚本\n',
        REQ: REQUEST.replace('[规格增量](../specification.md)及', '[意图与边界](../intent.md)及').replace(
            '- [规格增量](../specification.md)，s1\n- [行为场景](../scenarios.md)，c1\n', '- [意图与边界](../intent.md)，i1\n'),
        VER: VERIFICATION.replace('当前档位 = 新功能', '当前档位 = 新项目'),
    })
    for name in (SPEC, SCEN):
        files.pop(name)
    return files


def with_feature(link=True):
    files = project()
    files[STA] += '| 2 | 新功能 | 进行中 | [生成提醒文本](tasks/2.md) |\n'
    files[H + 'tasks/2.md'] = '''任务编号 = 2
当前状态 = 进行中
待决定项 = 无
档位与理由 = 新功能。生成提醒文本
''' + ('项目确认 = [项目意图与边界确认](1/confirmations/2.md)\n' if link else '') + '''做了什么 = 初步
验证结果 = 无
例外登记 = 无
待办
- 无
'''
    return files


def change_entry(extra=''):
    return edit((CONF, '  获确认的范围 = 两期分别提醒\n', '''  获确认的范围 = 两期分别提醒
变更条目
- 提醒对象扩大到客户和小林
  原确认链接 = [原确认](1.md#Q1)
  适用答复链接 = [适用答复](1.md#Q1)
''' + extra))


def prd_only(version='p1', path='../prd.md'):
    '''确认文件仅引用 PRD，复现缺规格增量。'''
    return edit((CONF, '- [规格增量](../specification.md)，s1\n- [行为场景](../scenarios.md)，c1\n', f'- [需求文档]({path})，{version}\n'))


def with_supplement(extra):
    return edit((TASK, '待办\n- 无\n', '待办\n- 无\n' + extra))


PASS = [
    ('基准：新功能已交付', base),
    ('待确认：等待项指向未答条目', pending),
    ('刚开始：未走到的确认和评审不要求', early),
    ('重判为新功能，总览和交付检查记录一致', reassessed),
    ('新项目三个关口齐备', project),
    ('功能任务引用项目确认', with_feature),
    ('补记有时间和缺失说明', lambda: with_supplement('补记时间 = 2026-12-07 10:00\n缺失的证据 = 改前输出\n')),
    ('基线问题有单列证据，失败尝试有处理状态', lambda: edit(
        (VER, '未验证\n', '- 基线：套件里 test_label_tail 失败\n  命令 = python -m pytest tests/test_label.py\n  输出 = 1 failed，改前改后相同\n未验证\n'),
        (VER, '已知问题\n- 无\n', '已知问题\n- 基线：test_label_tail 改前改后都失败\n- 第一次改法让折叠失效\n  处理状态 = 已撤回\n'))),
    ('F7 同时引用规格增量与任务级 PRD', lambda: edit((CONF, '- [行为场景](../scenarios.md)，c1', '- [需求文档](../prd.md)，p1'))),
    ('F7 引用项目级 PRD', lambda: dict(edit((CONF, '- [行为场景](../scenarios.md)，c1', '- [需求文档](../../../prd.md)，p1')),
                                    **{H + 'prd.md': '材料版本 = p1\n需求\n- R1 到期前一天提醒\n'})),
    ('F7 PRD 与规格增量、行为场景混用且版本都一致', lambda: edit((CONF, '材料版本\n- ', '材料版本\n- [需求文档](../prd.md)，p1\n- '))),
    ('规格变更写方向变更', lambda: edit((SPEC, '规格变更 = 增量', '规格变更 = 方向变更，提醒对象扩大'))),
    ('评审问题已确认并附答复链接', lambda: edit((OUT, '处置状态 = 已复核', '处置状态 = 已确认\n  答复链接 = [小林裁决](../confirmations/q1-reply.md)'))),
]

ABSENT = [
    ('F14', '变更条目只查入口，版本比较缺席', lambda: change_entry(), '获批版本、现行文字版本与答复所指版本'),
    ('F14', '变更条目写了获批和现行版本仍不比较', lambda: change_entry(
        '  获批版本 = [规格增量](../specification.md)，s1\n  现行文字版本 = [规格增量](../specification.md)，s2\n'), '比较对象有歧义'),
    ('F21', '无 PRD，主线目标链接规格增量', lambda: edit((TASK, '- 主线目标 = R1，见[需求文档](1/prd.md#R1)', '- 主线目标 = 见[规格增量](1/specification.md)')), '「含需求编号」有歧义'),
    ('F8', '新项目下的功能任务没有写项目确认', lambda: with_feature(link=False), '无法由记录判定'),
    ('F12', '答复是外部链接，不联网核对', lambda: edit((CONF, '[确认按两期提醒](q1-reply.md)', '[确认按两期提醒](https://chat.example.com/m/1)')), '外部链接，本脚本不联网核对'),
    ('F15', '版本标识一致不证明覆盖', base, '字面一致，不证明评审覆盖实际交付版本'),
]

BLOCK = [
    ('F9', '总览里同编号两行', lambda: edit((STA, '\n', '\n| 1 | 新功能 | 已交付 | [重复](tasks/1.md) |\n')), '应唯一'),
    ('F9', '缺必填栏目', lambda: edit((TASK, '例外登记 = 无\n', '')), '缺必填栏目「例外登记」'),
    ('F9', '模板占位没填', lambda: edit((TASK, '读客户表并生成提醒文本', '<实际改动>')), '占位'),
    ('F9', '总览链接指向另一任务的记录', lambda: edit((STA, 'tasks/1.md', 'tasks/2.md')), '应指向 piton/tasks/1.md'),
    ('F9', '没有 status.md', lambda: {k: v for k, v in base().items() if k != STA}, 'status.md 不存在'),
    ('F10', '总览状态与记录不一致', lambda: edit((STA, '| 新功能 | 已交付 |', '| 新功能 | 进行中 |')), '总览状态'),
    ('F10', '状态不在状态表内', lambda: edit((TASK, '当前状态 = 已交付', '当前状态 = 差不多了')), '不在状态表内'),
    ('F10', '补记没有时间', lambda: with_supplement('缺失的证据 = 改前输出\n'), '缺「补记时间」'),
    ('F10', '补记时间不是真实日期', lambda: with_supplement('补记时间 = 2026-13-45\n缺失的证据 = 改前输出\n'), '应写成 YYYY-MM-DD'),
    ('F10', '补记没有来源也没有缺失说明', lambda: with_supplement('补记时间 = 2026-12-07\n'), '补记没有可打开的'),
    ('F11', '已验证缺命令', lambda: edit((VER, '  命令 = python -m pytest tests/test_reminder.py\n', '')), '缺「命令」'),
    ('F11', '完整输出链接打不开', lambda: edit((VER, '  输出 = 4 passed\n', '  输出 = 4 passed\n  完整输出 = [日志](none.txt)\n')), '打不开'),
    ('F11', '失败尝试没有处理状态', lambda: edit((VER, '已知问题\n- 无\n', '已知问题\n- 第一次改法让折叠失效\n')), '处理状态'),
    ('F11', '已交付但已验证没有条目', lambda: edit((VER, '- 实现者验证（abc123）\n  命令 = python -m pytest tests/test_reminder.py\n  输出 = 4 passed\n', '- 无\n')), '没有条目'),
    ('F11', '登记基线问题但没有单列证据', lambda: edit((VER, '已知问题\n- 无\n', '已知问题\n- 基线：test_x 改前改后都失败\n')), '没有单列'),
    ('F1', '新项目缺档位确认', lambda: edit((TASK, '档位确认 = [小林的档位答复](1/confirmations/1.md#Q1)\n', ''), build=project), '缺「档位确认」'),
    ('F1', '档位确认链接打不开', lambda: edit((TASK, '1/confirmations/1.md#Q1', '1/confirmations/9.md#Q1'), build=project), '打不开'),
    ('F1', '档位确认指到别的关口', lambda: edit((TASK, '档位确认 = [小林的档位答复](1/confirmations/1.md#Q1)', '档位确认 = [小林的答复](1/confirmations/2.md)'), build=project), '应是「档位」'),
    ('F1', '重判为新项目但重判条目没有档位确认', lambda: edit((TASK, '  当前档位 = 新功能', '  当前档位 = 新项目'), build=reassessed), '重判记录第 1 条定为新项目'),
    ('F3', '重判缺触发证据', lambda: edit((TASK, '  触发证据 = [发信函数真实投递邮件的位置](1/prd.md#R1)\n', ''), build=reassessed), '缺「触发证据」'),
    ('F3', '重判的档位不是档位名', lambda: edit((TASK, '  原档位 = 小改动', '  原档位 = 中改动'), build=reassessed), '须以'),
    ('F10', '重判后总览仍是旧档位', lambda: edit((STA, '| 新功能 |', '| 小改动 |'), build=reassessed), '与当前档位「新功能」不一致'),
    ('F3', '交付检查记录的档位不是当前档位', lambda: edit((VER, '当前档位 = 新功能', '当前档位 = 小改动'), build=reassessed), '交付检查记录'),
    ('F3', '交付检查记录缺当前档位', lambda: edit((VER, '- 当前档位 = 新功能\n', '- 无档位\n  备注 = 无\n')), '交付检查记录第 1 条缺'),
    ('F7', '所列材料版本与目标不一致', lambda: edit((CONF, '，s1\n- [行为场景]', '，s0\n- [行为场景]')), '不一致'),
    ('F7', '没有链接行为场景', lambda: edit((CONF, '- [行为场景](../scenarios.md)，c1\n', '')), '没有链接到本次行为场景'),
    ('F7', '规格链接打不开', lambda: edit((CONF, '../specification.md', '../none.md')), '打不开'),
    ('F7', '规格不在本任务目录', lambda: dict(edit((CONF, '../specification.md', '../../2/specification.md')),
                                              **{H + 'tasks/2/specification.md': '材料版本 = s1\n规格变更 = 增量\n'}), '不在 piton/tasks/1/ 下'),
    ('F7', '已交付但没有新功能确认记录', lambda: edit((CONF, '当前关口 = 新功能实现前确认', '当前关口 = 其他确认')), '没有当前关口为'),
    ('F7', '目标缺材料版本', lambda: edit((SCEN, '材料版本 = c1\n', '')), '缺「材料版本」'),
    ('F7', '只引用带版本的 PRD 仍缺规格增量', prd_only, '没有链接到本次规格增量'),
    ('F7', '链接片段找不到条目', lambda: edit((CONF, '../scenarios.md)', '../scenarios.md#场景九)')), '找不到条目'),
    ('F7', '只引用 PRD 但所列版本与目标不一致', lambda: prd_only('p0'), 'p0 与目标「材料版本」p1 不一致'),
    ('F7', '只引用 PRD 但没有写版本', lambda: prd_only(''), '没有写版本'),
    ('F7', '只引用的 PRD 缺材料版本', lambda: edit((PRD, '材料版本 = p1\n', ''), build=prd_only), '缺「材料版本」'),
    ('F7', '引用的 PRD 不在本任务目录也不是项目级', lambda: dict(prd_only(path='../../2/prd.md'), **{D + '../2/prd.md': '材料版本 = p1\n'}), '没有链接到本次规格增量'),
    ('F7', 'PRD 与规格混用时规格版本不一致', lambda: edit((CONF, '材料版本\n- ', '材料版本\n- [需求文档](../prd.md)，p1\n- ', ), (CONF, '，s1\n', '，s0\n')), 's0 与目标「材料版本」s1 不一致'),
    ('F7', 'PRD 与规格混用时 PRD 版本不一致', lambda: edit((CONF, '材料版本\n- ', '材料版本\n- [需求文档](../prd.md)，p0\n- ')), 'p0 与目标「材料版本」p1 不一致'),
    ('C12', '规格缺规格变更', lambda: edit((SPEC, '规格变更 = 增量\n', '')), '缺失'),
    ('C12', '规格变更取值不对', lambda: edit((SPEC, '规格变更 = 增量', '规格变更 = 整理')), '须以'),
    ('F8', '新项目已交付但缺关口', lambda: edit((TASK, '- [关键技术决策](1/confirmations/3.md)\n', ''), build=project), '缺当前关口为「关键技术决策」'),
    ('F8', '项目确认文件的关口名不对', lambda: edit((D + 'confirmations/2.md', '当前关口 = 意图与边界', '当前关口 = 随便'), build=project), '须是'),
    ('F8', '项目关口没有所问事项', lambda: edit((D + 'confirmations/3.md', '所问事项\n- Q1 是否同意？\n  来源类型 = 人工答复\n  答复链接 = [小林的答复](q1-reply.md)\n', ''), build=project), '缺答复入口'),
    ('F8', '项目关口材料链接打不开', lambda: edit((D + 'confirmations/3.md', '../decision.md', '../none.md'), build=project), '打不开'),
    ('F8', '项目关口意图材料版本与目标不一致', lambda: edit((D + 'confirmations/2.md', '，i1', '，i0'), build=project), '不一致'),
    ('F8', '功能任务的项目确认指到非项目关口', lambda: edit((H + 'tasks/2.md', '1/confirmations/2.md', '1/verification.md'), build=with_feature), '应指向'),
    ('F12', '待确认但没有等待项', lambda: edit((TASK, '待决定项 = [提醒是否同时发小林一份](1/confirmations/1.md#Q2)', '待决定项 = 无'), build=pending), '没有等待项'),
    ('F12', '有等待项但状态不是待确认', lambda: edit((TASK, '待决定项 = 无', '待决定项 = [提醒是否同时发小林一份](1/confirmations/1.md#Q2)')), '应是待确认'),
    ('F12', '等待项指向已答复的事项', lambda: edit((TASK, '1/confirmations/1.md#Q2', '1/confirmations/1.md#Q1'), build=pending), '已有人工答复'),
    ('F12', '等待项没有指到事项', lambda: edit((TASK, '1/confirmations/1.md#Q2', '1/confirmations/1.md'), build=pending), '须用 #Q<n>'),
    ('F12', '待确认但所有关口都已确认', lambda: edit((CONF, '关口状态 = 待确认', '关口状态 = 已确认'), build=pending), '都已'),
    ('F12', '已确认的关口只有系统回执', lambda: edit((CONF, '来源类型 = 人工答复', '来源类型 = 系统回执')), '没有「来源类型 = 人工答复」'),
    ('F12', '人工答复没有答复链接', lambda: edit((CONF, '  答复链接 = [确认按两期提醒](q1-reply.md)，对应 s1、c1\n', '')), '没有「答复链接」'),
    ('F12', '答复链接打不开', lambda: edit((CONF, 'q1-reply.md', 'none.md')), '打不开'),
    ('F12', '关口状态取值不对', lambda: edit((CONF, '关口状态 = 已确认', '关口状态 = 差不多')), '须是'),
    ('F12', '来源类型取值不对', lambda: edit((CONF, '来源类型 = 人工答复', '来源类型 = 口头')), '须是'),
    ('F12', '确认记录链接打不开', lambda: edit((TASK, '1/confirmations/1.md)', '1/confirmations/9.md)')), '打不开'),
    ('F14', '变更条目缺适用答复链接', lambda: edit((CONF, '  适用答复链接 = [适用答复](1.md#Q1)\n', ''), build=change_entry), '缺「适用答复链接」'),
    ('F14', '原确认链接打不开', lambda: edit((CONF, '[原确认](1.md#Q1)', '[原确认](9.md#Q1)'), build=change_entry), '打不开'),
    ('F14', '只写获批版本没写现行文字版本', lambda: change_entry('  获批版本 = [规格增量](../specification.md)，s1\n'), '同时写'),
    ('F14', '获批版本没有逐份写版本', lambda: change_entry('  获批版本 = [规格增量](../specification.md)\n  现行文字版本 = [规格增量](../specification.md)，s2\n'), '没有写版本'),
    ('F14', '变更条目写成一行字段', lambda: edit((CONF, '  获确认的范围 = 两期分别提醒\n', '  获确认的范围 = 两期分别提醒\n变更条目 = 提醒对象扩大到小林\n')), '须写成小节下的条目'),
    ('F15', '送审缺改动版本标识', lambda: edit((REQ, '改动版本标识 = abc123\n', '')), '缺「改动版本标识」'),
    ('F15', '送审的验证证据没有链接', lambda: edit((REQ, '验证证据 = [验证记录](../verification.md)', '验证证据 = 见上')), '「验证证据」没有链接'),
    ('F15', '送审的材料版本没写版本', lambda: edit((REQ, '../specification.md)，s1\n- [行为', '../specification.md)\n- [行为')), '没有写版本'),
    ('F15', '结论的版本与交付版本不一致', lambda: edit((OUT, '改动版本标识 = abc123', '改动版本标识 = def456')), '不一致'),
    ('F15', '已交付但没有送审请求', lambda: edit((TASK, '送审请求\n- [初版送审](1/reviews/1-request.md)\n', '')), '没有「送审请求」'),
    ('F15', '已交付但没有交付记录', lambda: edit((VER, '交付记录\n- 交付版本标识 = abc123\n  最终评审结论 = [最终评审结论](reviews/1-outcome.md)\n', '')), '须有「交付版本标识」'),
    ('F15', '最终结论缺改动版本标识', lambda: edit((OUT, '改动版本标识 = abc123\n', '')), '缺「改动版本标识」'),
    ('F16', '问题缺处置状态', lambda: edit((OUT, '  处置状态 = 已复核\n', '')), '缺「处置状态」'),
    ('F16', '已复核缺复核证据', lambda: edit((OUT, '  复核证据 = [修正版复核运行记录](../verification.md#已验证)\n', '')), '缺「复核证据」'),
    ('F16', '已确认缺答复链接', lambda: edit((OUT, '处置状态 = 已复核', '处置状态 = 已确认')), '缺「答复链接」'),
    ('F16', '已复核的复核证据打不开', lambda: edit((OUT, '../verification.md#已验证)\n', '../none.md)\n')), '打不开'),
    ('F16', '已交付但没有评审结论链接', lambda: edit((TASK, '评审结论\n- [最终评审结论](1/reviews/1-outcome.md)\n', '')), '没有「评审结论」'),
    ('F16', '问题写成一行字段', lambda: edit((OUT, '\n问题\n', '\n问题 = 空格邮箱未跳过\n')), '须写成小节下的条目'),
    ('F16', '问题没有指向原评审条目的链接', lambda: edit((OUT, '- [问题一](../verification.md#已验证) 空格邮箱未跳过', '- 空格邮箱未跳过')), '没有指向原评审条目'),
    ('F16', '结论文件缺评审结论', lambda: edit((OUT, '评审结论 = 可交付，无阻塞问题\n', '')), '缺「评审结论」'),
    ('F21', '缺主线目标', lambda: edit((TASK, '- 主线目标 = R1，见[需求文档](1/prd.md#R1)\n', '')), '缺「主线目标」'),
    ('F21', '缺当前小目标', lambda: edit((TASK, '- 当前小目标 = 生成提醒文本。验证：python -m pytest tests/test_reminder.py\n', '')), '缺「当前小目标」'),
    ('F21', '主线目标链接 PRD 但没写需求编号', lambda: edit((TASK, '- 主线目标 = R1，见[需求文档](1/prd.md#R1)', '- 主线目标 = 见[需求文档](1/prd.md)')), '须含需求编号'),
    ('F21', '主线目标没有链接', lambda: edit((TASK, '- 主线目标 = R1，见[需求文档](1/prd.md#R1)', '- 主线目标 = R1')), '没有指向 PRD 或规格增量的链接'),
    ('F21', '已完成小闭环缺验证证据', lambda: edit((TASK, '  验证证据 = [提醒文本验证](1/verification.md#已验证)\n', '')), '缺「验证证据」'),
    ('F21', '已完成小闭环的验证证据找不到条目', lambda: edit((TASK, '1/verification.md#已验证', '1/verification.md#没有这条')), '找不到条目'),
    ('F21', '已交付但没有写主线目标入口', lambda: edit((TASK, '主线目标与当前小目标\n- 主线目标 = R1，见[需求文档](1/prd.md#R1)\n- 当前小目标 = 生成提醒文本。验证：python -m pytest tests/test_reminder.py\n- 已完成 生成提醒文本\n  验证证据 = [提醒文本验证](1/verification.md#已验证)\n', '')), '缺「主线目标」'),
]

FUNCTIONS = {
    'F9': cfr.check_index, 'F10': cfr.check_status_sync, 'F11': cfr.check_verification, 'F1': cfr.check_project_confirmations,
    'F3': cfr.check_reassessment, 'F7': cfr.check_feature_confirmation, 'C12': cfr.check_feature_confirmation,
    'F8': cfr.check_project_confirmations, 'F12': cfr.check_gate, 'F14': cfr.check_confirmation_change,
    'F15': cfr.check_review_input_and_version, 'F16': cfr.check_disposition, 'F21': cfr.check_small_loops,
}


def write(tmp, files):
    for name, text in files.items():
        path = Path(tmp) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')


def run(files, today=TODAY, *, locale=None):
    with tempfile.TemporaryDirectory() as tmp:
        write(tmp, files)
        args = [sys.executable, '-B', str(SCRIPT), tmp, '--today', today]
        if locale is not None:
            args.extend(['--locale', str(Path(tmp) / locale)])
        result = subprocess.run(args, capture_output=True, text=True, encoding='utf-8')
    failed = set(re.findall(r'^失败｜([FC][0-9]+)', result.stdout, re.M))
    return result.returncode, failed, result.stdout


def section(out, rule):
    '''取某条规则在输出里的那一段，让期望文字只在对应规则下查找。'''
    lines, hit = [], False
    for line in out.splitlines():
        if line.startswith(f'失败｜{rule} '):
            hit = True
            lines.append(line)
        elif hit and line.startswith('  - '):
            lines.append(line)
        else:
            hit = False
    return '\n'.join(lines)


def call(root, loc, only=None):
    ctx = cfr.Context(root, loc, None)
    for function in cfr.CHECKS if only is None else (only,):
        function(ctx)
    return ctx


def function_result(files, function=None):
    with tempfile.TemporaryDirectory() as tmp:
        write(tmp, files)
        _, loc = load_locale(Path(tmp), None)
        ctx = call(Path(tmp).resolve(), loc, function)
        return {rule: list(messages) for rule, messages in ctx.errs.items() if messages}, list(ctx.absent), dict(ctx.counts)


class FeatureRecordChecks(unittest.TestCase):
    maxDiff = None

    def test_f12_blocks_partially_answered_feature_gate(self):
        for suffix, state in (
            ('delivered', '已交付'), ('pending-review', '待评审'), ('unfinished', '未收尾'),
        ):
            with self.subTest(state=state):
                case = FIXTURES / f'bad-f12-partial-feature-{suffix}'
                output = io.StringIO()
                with redirect_stdout(output):
                    code = cfr.main([str(case), '--today', TODAY])
                self.assertEqual(code, 1, output.getvalue())
                self.assertIn(f'任务 1 状态是「{state}」，仍有待确认的关口：piton/tasks/1/confirmations/1.md',
                              section(output.getvalue(), 'F12'))

    def test_f12_accepts_answered_multi_question_feature_gate(self):
        for suffix in ('all-confirmed', 'all-pending'):
            with self.subTest(suffix=suffix):
                case = FIXTURES / f'ok-f12-multi-question-{suffix}'
                output = io.StringIO()
                with redirect_stdout(output):
                    code = cfr.main([str(case), '--today', TODAY])
                self.assertEqual(code, 0, output.getvalue())
                self.assertIn('通过｜F12', output.getvalue())

        mixed = FIXTURES / 'ok-f12-multi-question-receipt-confirmed'
        output = io.StringIO()
        with redirect_stdout(output):
            code = cfr.main([str(mixed), '--today', TODAY])
        self.assertEqual(code, 1, output.getvalue())
        self.assertIn('仍有未获「来源类型 = 人工答复」的所问事项（1/2）', section(output.getvalue(), 'F12'))

    def test_f15_rejects_mutable_version_labels_and_avoids_misleading_pass(self):
        delivered = FIXTURES / 'ok-feature-delivered'
        output = io.StringIO()
        with redirect_stdout(output):
            code = cfr.main([str(delivered), '--today', TODAY])
        self.assertEqual(code, 0, output.getvalue())
        self.assertNotIn('通过｜F15', output.getvalue())
        self.assertIn('缺席｜F15', output.getvalue())

        for label in ('latest', 'HEAD', '最新版'):
            with self.subTest(label=label):
                files = edit(
                    (VER, '交付版本标识 = abc123', f'交付版本标识 = {label}'),
                    (REQ, '改动版本标识 = abc123', f'改动版本标识 = {label}'),
                    (OUT, '改动版本标识 = abc123', f'改动版本标识 = {label}'),
                )
                code, _, out = run(files)
                self.assertEqual(code, 1, out)
                self.assertIn('不得使用可变指代', section(out, 'F15'))

    def test_f21_rejects_prd_fragment_with_hyphen_suffix(self):
        case = FIXTURES / 'bad-f21-prd-fragment-hyphen-suffix'
        output = io.StringIO()
        with redirect_stdout(output):
            code = cfr.main([str(case), '--today', TODAY])
        self.assertEqual(code, 1, output.getvalue())
        self.assertIn('找不到条目「R1」', section(output.getvalue(), 'F21'))

    def test_b1_reassessment_shares_overview_tier_check_without_duplicate(self):
        files = edit((STA, '| 新功能 |', '| 小改动 |'), build=reassessed)
        expected = '任务 1 总览档位「小改动」与当前档位「新功能」不一致'
        direct, _, _ = function_result(files, cfr.check_reassessment)
        self.assertEqual(direct, {'F10': [expected]})
        code, failed, out = run(files)
        self.assertEqual((code, failed), (1, {'F10'}), out)
        self.assertEqual(out.count(expected), 1, out)

    def test_b3_prd_only_lacks_specification_and_still_checks_c12(self):
        files = edit((SPEC, '规格变更 = 增量\n', ''), build=prd_only)
        code, failed, out = run(files)
        self.assertEqual((code, failed), (1, {'F7', 'C12'}), out)
        self.assertIn('没有链接到本次规格增量', section(out, 'F7'))
        self.assertIn('specification.md 的「规格变更」缺失', section(out, 'C12'))

    def test_b3_prd_with_specification_only_leaves_independent_scenarios_absent(self):
        files = edit((CONF, '- [行为场景](../scenarios.md)，c1', '- [需求文档](../prd.md)，p1'))
        code, failed, out = run(files)
        self.assertEqual((code, failed), (0, set()), out)
        self.assertIn('通过｜C12', out)
        self.assertRegex(out, r'缺席｜F7 .*独立行为场景')

    def test_b4_project_gate_requires_locatable_reply_before_review(self):
        for gate_number in (1, 2, 3):
            path = D + f'confirmations/{gate_number}.md'
            for edit_case, expected in (
                (('关口状态 = 已确认', '关口状态 = 待确认'), '须已确认'),
                (('  答复链接 = [小林的答复](q1-reply.md)\n', ''), '缺人工答复链接'),
                (('q1-reply.md)', 'missing-reply.md)'), 'missing-reply.md 打不开'),
            ):
                with self.subTest(gate_number=gate_number, edit_case=edit_case):
                    errs, _, _ = function_result(edit((path, *edit_case), build=project), cfr.check_project_confirmations)
                    self.assertIn(expected, '\n'.join(errs.get('F8', [])))

    def test_b4_delivered_feature_with_open_gate_is_blocked(self):
        files = edit((CONF, '关口状态 = 已确认', '关口状态 = 待确认'),
                     (CONF, '  来源类型 = 人工答复\n  答复链接 = [确认按两期提醒](q1-reply.md)，对应 s1、c1\n', ''))
        code, failed, out = run(files)
        self.assertEqual((code, failed), (1, {'F12'}), out)
        self.assertIn('仍有待确认的关口', section(out, 'F12'))

    def test_b4_project_pending_gate_before_review_can_lack_reply(self):
        files = edit((TASK, '当前状态 = 已交付', '当前状态 = 进行中'),
                     (CONF, '关口状态 = 已确认', '关口状态 = 待确认'),
                     (CONF, '  来源类型 = 人工答复\n  答复链接 = [小林的答复](q1-reply.md)\n', ''), build=project)
        errs, _, _ = function_result(files, cfr.check_project_confirmations)
        self.assertEqual(errs, {})

    def test_b4_project_external_reply_is_absent(self):
        errs, absent, _ = function_result(edit((CONF, 'q1-reply.md)', 'https://example.org/reply)'), build=project),
                                          cfr.check_project_confirmations)
        self.assertEqual(errs, {})
        self.assertTrue(any(line.startswith('F8 ') and '外部链接' in line for line in absent), absent)

    def test_b5_main_goal_uses_linked_record_directory(self):
        files = base()
        task = files[TASK]
        start, end = task.index('主线目标与当前小目标\n'), task.index('确认记录\n')
        files[TASK] = task[:start] + '主线目标与当前小目标 = [闭环](1/small-loop.md)\n' + task[end:]
        files[D + 'small-loop.md'] = task[start:end].replace('](1/', '](')
        code, failed, out = run(files)
        self.assertEqual((code, failed), (0, set()), out)
        self.assertIn('通过｜F21', out)

    def test_b7_verification_result_reports_broken_link_even_with_valid_evidence(self):
        files = edit((TASK, '[验证记录](1/verification.md)',
                      '[验证记录](1/verification.md) 和[辅助记录](1/missing.md)'))
        code, failed, out = run(files)
        self.assertEqual((code, failed), (1, {'F11'}), out)
        message = 'piton/tasks/1.md 的「验证结果」：链接 1/missing.md 打不开'
        self.assertEqual(section(out, 'F11').count(message), 1, out)

    def test_b7_small_loop_reports_the_broken_entry_link(self):
        files = edit((TASK, '主线目标与当前小目标\n', '主线目标与当前小目标 = [闭环](1/missing.md)\n'))
        code, failed, out = run(files)
        self.assertEqual((code, failed), (1, {'F21'}), out)
        self.assertIn('piton/tasks/1.md 的「主线目标与当前小目标」：链接 1/missing.md 打不开', section(out, 'F21'))

    def test_a1_single_line_delivery_check_reports_absence(self):
        for value in ('收尾节\n- 交付检查记录：当前档位 = 小改动\n',
                      '交付检查记录: 当前档位 = 小改动\n'):
            with self.subTest(value=value):
                files = edit((VER, '交付检查记录\n- 当前档位 = 新功能\n', value))
                code, failed, out = run(files)
                self.assertEqual((code, failed), (0, set()), out)
                self.assertRegex(out, r'缺席｜F3 .*交付检查记录.*单行')

    def test_pass(self):
        for name, build in PASS:
            with self.subTest(name):
                code, failed, out = run(build())
                self.assertEqual((code, failed), (0, set()), out)
                self.assertNotIn('Traceback', out)

    def test_block(self):
        for rule, name, build, needle in BLOCK:
            with self.subTest(f'{rule} {name}'):
                code, failed, out = run(build())
                self.assertEqual(code, 1, out)
                self.assertIn(rule, failed, out)
                self.assertIn(needle, section(out, rule))
                self.assertNotIn('Traceback', out)

    def test_absent(self):
        for rule, name, build, needle in ABSENT:
            with self.subTest(f'{rule} {name}'):
                code, failed, out = run(build())
                self.assertEqual((code, failed), (0, set()), out)
                lines = [line for line in out.splitlines() if line.startswith(f'缺席｜{rule} ')]
                self.assertTrue(any(needle in line for line in lines), out)

    def test_each_rule_has_pass_block_cases(self):
        self.assertEqual({rule for rule, *_ in BLOCK}, set(FUNCTIONS))

    def test_each_function_passes_and_fails_directly(self):
        for rule, function in FUNCTIONS.items():
            with self.subTest(f'{rule} {function.__name__} 通过'):
                errs, _, counts = function_result(base() if rule != 'F8' and rule != 'F1' else project(), function)
                self.assertEqual(errs, {}, errs)
        for rule, name, build, needle in BLOCK:
            with self.subTest(f'{rule} {name}'):
                errs, _, _ = function_result(build(), FUNCTIONS[rule])
                self.assertTrue(any(needle in message for message in errs.get(rule, [])), errs)

    def test_absent_branches_directly(self):
        calls = {'F14': cfr.check_confirmation_change, 'F21': cfr.check_small_loops, 'F8': cfr.check_project_confirmations,
                 'F12': cfr.check_gate, 'F15': cfr.check_review_input_and_version}
        for rule, name, build, needle in ABSENT:
            with self.subTest(f'{rule} {name}'):
                errs, absent, _ = function_result(build(), calls[rule])
                self.assertEqual(errs, {}, errs)
                self.assertTrue(any(line.startswith(rule + ' ') and needle in line for line in absent), absent)

    def test_untouched_rules_report_skip_not_pass(self):
        code, _, out = run(early())
        self.assertEqual(code, 0, out)
        self.assertIn('跳过｜F7 ', out)
        self.assertNotIn('通过｜F14 ', out)
        self.assertIn('通过｜F9 ', out)

    def test_waiting_state_requires_pending_gate(self):
        code, failed, out = run(pending())
        self.assertEqual((code, failed), (0, set()), out)
        self.assertIn('通过｜F12 ', out)

    def test_missing_input_is_readable_not_traceback(self):
        for name, files in {
            '空任务目录': {STA: STATUS, H + 'tasks/.keep': ''},
            '任务文件是二进制': {STA: STATUS, TASK: ''},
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

    def test_today_is_accepted_and_validated(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, base())
            ok = subprocess.run([sys.executable, '-B', str(SCRIPT), tmp, '--today', '2026-12-07'], capture_output=True, text=True, encoding='utf-8')
            bad = subprocess.run([sys.executable, '-B', str(SCRIPT), tmp, '--today', '12/07'], capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(ok.returncode, 0, ok.stdout)
        self.assertEqual(bad.returncode, 2)

    def test_old_project_locale_is_filled(self):
        locale = json.loads((KIT / 'locales' / 'zh.json').read_text(encoding='utf-8'))
        for key in ('confirmation_record', 'current_gate', 'delivery_record'):
            del locale['field'][key]
        del locale['gate']
        files = base()
        files['piton/locales/zh.json'] = json.dumps(locale, ensure_ascii=False)
        code, failed, out = run(files)
        self.assertEqual((code, failed), (0, set()), out)
        self.assertTrue(out.startswith('提示｜项目 locale '), out)
        self.assertIn('field.confirmation_record', out.splitlines()[0])

    def test_invalid_project_locale(self):
        for content in ('{"field":', '[]', '{"gate": "坏值"}'):
            with self.subTest(content):
                files = base()
                files['locales/zh.json'] = content
                code, _, out = run(files)
                self.assertEqual(code, 2, out)
                self.assertIn('失败｜locale ', out)
                self.assertNotIn('Traceback', out)

    def test_project_locale_overrides_gate_name(self):
        locale = json.loads((KIT / 'locales' / 'zh.json').read_text(encoding='utf-8'))
        locale['gate'] = {**locale['gate'], 'feature': '新功能动手前确认'}
        files = edit((CONF, '新功能实现前确认', '新功能动手前确认'))
        files['custom.json'] = json.dumps(locale, ensure_ascii=False)
        code, failed, out = run(files, locale='custom.json')
        self.assertEqual((code, failed), (0, set()), out)
        code, failed, out = run(edit((CONF, '新功能实现前确认', '新功能动手前确认')))
        self.assertEqual((code, failed), (1, {'F7'}), out)

    def test_v050_thin_pointer_canonical_spec_satisfies_f7_c12_f15_f21(self):
        openspec = 'openspec/changes/add-installment/spec.md'
        files = base()
        files[openspec] = '# Add Installment\n\n## Scenarios\n\n- Given unpaid installment, remind client.\n'
        files[SPEC] = (
            '材料版本 = s1\n'
            '规格变更 = 增量\n'
            f'权威规格 = [OpenSpec 规格](../../../{openspec})\n'
            f'验收场景 = [OpenSpec 场景](../../../{openspec}#scenarios)\n'
        )
        files.pop(SCEN)
        files[CONF] = files[CONF].replace('- [行为场景](../scenarios.md)，c1\n', '')
        files[REQ] = files[REQ].replace('- [行为场景](../scenarios.md)，c1\n', '')
        files[TASK] = files[TASK].replace(
            '- 主线目标 = R1，见[需求文档](1/prd.md#R1)',
            f'- 主线目标 = 分期提醒增量，见[OpenSpec 规格](../../{openspec}#scenarios)',
        )
        code, failed, out = run(files)
        self.assertEqual((code, failed), (0, set()), out)
        self.assertIn('通过｜F7', out)
        self.assertIn('通过｜C12', out)
        self.assertIn('通过｜F21 主线目标与小闭环（检查 1 项；轻量增量规格，已跳过独立 PRD 需求编号检查）', out)
        self.assertNotIn('缺席｜F21', out)

        # Empty canonical spec file fails F7 loudly
        empty_files = dict(files)
        empty_files[openspec] = '   \n'
        code_e, failed_e, out_e = run(empty_files)
        self.assertEqual(code_e, 1, out_e)
        self.assertIn('F7', failed_e)
        self.assertIn('是空文件', section(out_e, 'F7'))

        # Broken canonical spec link fails F7 loudly
        broken_files = dict(files)
        broken_files.pop(openspec)
        code_b, failed_b, out_b = run(broken_files)
        self.assertEqual(code_b, 1, out_b)
        self.assertIn('F7', failed_b)
        self.assertIn('打不开', section(out_b, 'F7'))

    def test_v050_f21_lightweight_delta_spec_no_prd_noise(self):
        # Explicit "无独立 PRD" with valid spec link passes F21 cleanly without absent warning
        files = edit((
            TASK,
            '- 主线目标 = R1，见[需求文档](1/prd.md#R1)',
            '- 主线目标 = 无独立 PRD，按轻量规格增量推进，见[规格增量](1/specification.md)',
        ))
        code, failed, out = run(files)
        self.assertEqual((code, failed), (0, set()), out)
        self.assertIn('轻量增量规格，已跳过独立 PRD 需求编号检查', out)
        self.assertNotIn('缺席｜F21', out)

        # Declaring "无独立 PRD" WITHOUT a real link still fails F21 loudly
        missing_link = edit((
            TASK,
            '- 主线目标 = R1，见[需求文档](1/prd.md#R1)',
            '- 主线目标 = 无独立 PRD，直接推进',
        ))
        code_m, failed_m, out_m = run(missing_link)
        self.assertEqual((code_m, failed_m), (1, {'F21'}), out_m)

    def test_v050_post_hoc_waiver_passes_honestly_and_blocks_abuse(self):
        waiver_conf = '''当前关口 = 新功能实现前确认
关口状态 = 已事后豁免
材料版本
- [规格增量](../specification.md)，s1
- [行为场景](../scenarios.md)，c1
事后补录与风险豁免
- 缺失的前置关口 = 新功能实现前确认（实现先于确认，本记录不倒填）
  豁免日期 = 2026-12-07
  确认人 = 小林（项目负责人）
  来源类型 = 人工答复
  答复链接 = [负责人事后豁免答复](q1-reply.md)
  原消息 = 已知悉先实现后补审，同意豁免前置确认关口，按独立评审结果收尾。
  豁免范围 = 本次分期提醒实现前确认缺失
  残余风险 = 范围未经事前冻结，已通过补录规格与独立评审收敛
  未倒填声明 = 本记录如实保留前置关口缺失与事后豁免日期，未倒填任何事前批准
'''
        files = base()
        files[CONF] = waiver_conf
        code, failed, out = run(files)
        self.assertEqual((code, failed), (0, set()), out)
        self.assertIn('通过｜F12 等待项与关口状态（检查 1 项；含负责人事后豁免，未倒填）', out)

        # Reject AI self-waiver
        ai_self = dict(files)
        ai_self[CONF] = waiver_conf.replace('小林（项目负责人）', 'AI')
        code_ai, failed_ai, out_ai = run(ai_self)
        self.assertEqual((code_ai, failed_ai), (1, {'F12'}), out_ai)
        self.assertIn('不得为 AI 或静默自豁免', section(out_ai, 'F12'))

        # Reject system receipt in waiver
        receipt = dict(files)
        receipt[CONF] = waiver_conf.replace('来源类型 = 人工答复', '来源类型 = 系统回执')
        code_r, failed_r, out_r = run(receipt)
        self.assertEqual((code_r, failed_r), (1, {'F12'}), out_r)
        self.assertIn('须为「人工答复」', section(out_r, 'F12'))

        # Reject invalid waiver date and missing non-backdating guarantee
        bad_date = dict(files)
        bad_date[CONF] = waiver_conf.replace('豁免日期 = 2026-12-07', '豁免日期 = 昨天').replace(
            '  未倒填声明 = 本记录如实保留前置关口缺失与事后豁免日期，未倒填任何事前批准\n', '',
        )
        code_d, failed_d, out_d = run(bad_date)
        self.assertEqual((code_d, failed_d), (1, {'F12'}), out_d)
        self.assertIn('未倒填声明', section(out_d, 'F12'))
        self.assertIn('YYYY-MM-DD', section(out_d, 'F12'))

        # Backward compatibility: v0.4.0-era project locale missing all v0.5.0 keys still validates waived F12
        v040_locale = json.loads((KIT / 'locales' / 'zh.json').read_text(encoding='utf-8'))
        for key in ('canonical_spec', 'post_hoc_waiver', 'missing_gate', 'waiver_date',
                    'waived_scope', 'residual_risk', 'no_backdate_statement'):
            del v040_locale['field'][key]
        del v040_locale['gate_status']['waived_post_hoc']
        legacy_files = dict(files)
        legacy_files['piton/locales/zh.json'] = json.dumps(v040_locale, ensure_ascii=False)
        code_l, failed_l, out_l = run(legacy_files)
        self.assertEqual((code_l, failed_l), (0, set()), out_l)
        self.assertIn('含负责人事后豁免，未倒填', out_l)

    def test_v050_evidence_sanity_hint_catches_n3_mismatch_with_zero_false_positives(self):
        # N3 mismatch: claims headless Chrome WebGL verification, command runs only check-privacy.mjs
        bad = edit((
            VER,
            '- 实现者验证（abc123）\n  命令 = python -m pytest tests/test_reminder.py\n  输出 = 4 passed',
            '- 改后：无头浏览器 Chrome WebGL 渲染验证\n  命令 = node scripts/check-privacy.mjs\n  输出 = headless Chrome WebGL canvas rendered, screenshot verified via qa-webgl.mjs',
        ))
        code, failed, out = run(bad)
        self.assertEqual((code, failed), (0, set()), out)
        self.assertIn('提醒｜F11 验证证据一致性提示', out)
        self.assertIn('check-privacy.mjs', out)

        # Normal privacy check passes with zero warnings
        privacy_ok = edit((
            VER,
            '- 实现者验证（abc123）\n  命令 = python -m pytest tests/test_reminder.py\n  输出 = 4 passed',
            '- 改后：隐私合规静态扫描\n  命令 = node scripts/check-privacy.mjs\n  输出 = PRIVACY_HITS=0',
        ))
        code_p, failed_p, out_p = run(privacy_ok)
        self.assertEqual((code_p, failed_p), (0, set()), out_p)
        self.assertNotIn('验证证据一致性提示', out_p)

        # Real browser QA script passes with zero warnings
        browser_ok = edit((
            VER,
            '- 实现者验证（abc123）\n  命令 = python -m pytest tests/test_reminder.py\n  输出 = 4 passed',
            '- 改后：无头浏览器 Chrome WebGL 渲染验证\n  命令 = node scripts/qa-webgl.mjs\n  输出 = headless Chrome WebGL canvas rendered, screenshot verified',
        ))
        code_b, failed_b, out_b = run(browser_ok)
        self.assertEqual((code_b, failed_b), (0, set()), out_b)
        self.assertNotIn('验证证据一致性提示', out_b)

        # P2-3: non-QA .mjs build/config files in lint entry must NOT false-positive
        for mjs_name in ('scripts/build-site.mjs', 'audit-harness.mjs', 'check-host-types.mjs', 'postcss.config.mjs', 'next.config.mjs'):
            with self.subTest(mjs=mjs_name):
                lint_ok = edit((
                    VER,
                    '- 实现者验证（abc123）\n  命令 = python -m pytest tests/test_reminder.py\n  输出 = 4 passed',
                    f'- 改后：对 {mjs_name} 与 src/ 运行 ESLint 检查\n  命令 = npm run lint\n  输出 = {mjs_name}: 0 warnings',
                ))
                code_l, failed_l, out_l = run(lint_ok)
                self.assertEqual((code_l, failed_l), (0, set()), out_l)
                self.assertNotIn('验证证据一致性提示', out_l)

    def test_p1_3_post_hoc_waiver_hardening(self):
        waiver_conf = '''当前关口 = 新功能实现前确认
关口状态 = 已事后豁免
材料版本
- [规格增量](../specification.md)，s1
- [行为场景](../scenarios.md)，c1
事后补录与风险豁免
- 缺失的前置关口 = 新功能实现前确认（实现先于确认，本记录不倒填）
  豁免日期 = 2026-12-07
  确认人 = 小林（项目负责人）
  来源类型 = 人工答复
  答复链接 = [负责人事后豁免答复](q1-reply.md)
  原消息 = 已知悉先实现后补审，同意豁免前置确认关口，按独立评审结果收尾。
  豁免范围 = 本次分期提醒实现前确认缺失
  残余风险 = 范围未经事前冻结，已通过补录规格与独立评审收敛
  未倒填声明 = 本记录如实保留前置关口缺失与事后豁免日期，未倒填任何事前批准
'''
        # Compound AI/model/system confirmers must all be rejected
        for bad_confirmer in ('AI Agent', 'AI自批', 'AI 助手', '系统自动', 'Claude', 'Codex', 'Gemini', 'ChatGPT', 'LLM'):
            with self.subTest(bad_confirmer=bad_confirmer):
                files = base()
                files[CONF] = waiver_conf.replace('小林（项目负责人）', bad_confirmer)
                code, failed, out = run(files)
                self.assertEqual((code, failed), (1, {'F12'}), out)
                self.assertIn('不得为 AI 或静默自豁免', section(out, 'F12'))

        # Normal human names containing ASCII 'ai' inside a word must NOT false-positive
        for good_confirmer in ('Claire (owner)', 'Maintainer Bai', 'Kaitlyn'):
            with self.subTest(good_confirmer=good_confirmer):
                files = base()
                files[CONF] = waiver_conf.replace('小林（项目负责人）', good_confirmer)
                code, failed, out = run(files)
                self.assertEqual((code, failed), (0, set()), out)

        # Mixing Confirmed + post-hoc waiver must fail F12
        mixed_confirmed = base()
        mixed_confirmed[CONF] = CONFIRMATION + '\n' + waiver_conf.split('事后补录与风险豁免\n', 1)[1].replace('- 缺失的前置关口', '事后补录与风险豁免\n- 缺失的前置关口', 1)
        code_mc, failed_mc, out_mc = run(mixed_confirmed)
        self.assertEqual((code_mc, failed_mc), (1, {'F12'}), out_mc)

        # Mixing Waived post-hoc + pre-impl Questions must fail F12
        mixed_waived = base()
        mixed_waived[CONF] = waiver_conf + '\n所问事项\n- Q1 事前问题？\n  来源类型 = 系统回执\n'
        code_mw, failed_mw, out_mw = run(mixed_waived)
        self.assertEqual((code_mw, failed_mw), (1, {'F12'}), out_mw)

        # Future waiver date (> --today) must fail F12
        future = base()
        future[CONF] = waiver_conf.replace('豁免日期 = 2026-12-07', '豁免日期 = 2099-12-31')
        code_f, failed_f, out_f = run(future, today='2026-12-07')
        self.assertEqual((code_f, failed_f), (1, {'F12'}), out_f)
        self.assertIn('未来日期', section(out_f, 'F12'))

        # supplement_time < waiver_date must fail F12
        bad_chrono = base()
        bad_chrono[CONF] = waiver_conf
        bad_chrono[TASK] = bad_chrono[TASK] + '补记时间 = 2026-12-01\n缺失的证据 = 事前记录\n'
        code_c, failed_c, out_c = run(bad_chrono, today='2026-12-07')
        self.assertEqual((code_c, failed_c), (1, {'F12'}), out_c)
        self.assertIn('时间顺序矛盾', section(out_c, 'F12'))

        # Self-referential reply link must fail F12
        self_link = base()
        self_link[CONF] = waiver_conf.replace('q1-reply.md', '1.md')
        code_s, failed_s, out_s = run(self_link)
        self.assertEqual((code_s, failed_s), (1, {'F12'}), out_s)
        self.assertIn('确认记录自身', section(out_s, 'F12'))

        # Empty/whitespace-only reply file must fail F12
        empty_reply = base()
        empty_reply[CONF] = waiver_conf
        empty_reply[D + 'confirmations/q1-reply.md'] = '   \n\t\n'
        code_er, failed_er, out_er = run(empty_reply)
        self.assertEqual((code_er, failed_er), (1, {'F12'}), out_er)
        self.assertIn('是空文件', section(out_er, 'F12'))

    def test_p2_1_thin_pointer_rejects_self_loop_and_broken_f21_canonical(self):
        # Self-pointer specification.md -> specification.md must fail F7 and F21
        files = base()
        files[SPEC] = (
            '材料版本 = s1\n'
            '规格变更 = 增量\n'
            '权威规格 = [自指](specification.md)\n'
            '验收场景 = [自指](specification.md)\n'
        )
        files.pop(SCEN)
        files[CONF] = files[CONF].replace('- [行为场景](../scenarios.md)，c1\n', '')
        files[REQ] = files[REQ].replace('- [行为场景](../scenarios.md)，c1\n', '')
        files[TASK] = files[TASK].replace(
            '- 主线目标 = R1，见[需求文档](1/prd.md#R1)',
            '- 主线目标 = 见[规格增量](1/specification.md)',
        )
        code, failed, out = run(files)
        self.assertEqual(code, 1, out)
        self.assertIn('F7', failed)
        self.assertIn('F21', failed)

        # Broken canonical_spec target in specification.md must fail F21 (not false delta pass)
        broken = base()
        broken[SPEC] = (
            '材料版本 = s1\n'
            '规格变更 = 增量\n'
            '权威规格 = [缺失](../../../openspec/changes/missing/spec.md)\n'
        )
        broken[TASK] = broken[TASK].replace(
            '- 主线目标 = R1，见[需求文档](1/prd.md#R1)',
            '- 主线目标 = 见[规格增量](1/specification.md)',
        )
        code_b, failed_b, out_b = run(broken)
        self.assertEqual(code_b, 1, out_b)
        self.assertIn('F21', failed_b)
        self.assertNotIn('通过｜F21', out_b)

    def test_n2_thin_pointer_blocks_two_hop_cycle(self):
        files = base()
        files[SPEC] = (
            '材料版本 = s1\n'
            '规格变更 = 增量\n'
            '权威规格 = [Stub B](stub-b.md)\n'
            '验收场景 = [Stub B](stub-b.md)\n'
        )
        files[D + 'stub-b.md'] = '权威规格 = [Back to A](specification.md)\n'
        files.pop(SCEN)
        files[CONF] = files[CONF].replace('- [行为场景](../scenarios.md)，c1\n', '')
        files[REQ] = files[REQ].replace('- [行为场景](../scenarios.md)，c1\n', '')
        files[TASK] = files[TASK].replace(
            '- 主线目标 = R1，见[需求文档](1/prd.md#R1)',
            '- 主线目标 = 见[规格增量](1/specification.md)',
        )
        code, failed, out = run(files)
        self.assertEqual(code, 1, out)
        self.assertIn('F7', failed)
        self.assertIn('F21', failed)
        self.assertIn('仍是薄指针', section(out, 'F7'))
        self.assertIn('仍是薄指针', section(out, 'F21'))


class RecordIoAdditions(unittest.TestCase):
    def setUp(self):
        _, self.loc = load_locale(Path('.'), str(KIT / 'locales' / 'zh.json'))
        self.names = set(self.loc['field'].values())

    def parse(self, text):
        return parse_record(text, self.names, {'命令', '输出'})

    def test_entry_refs_reads_each_link_with_its_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / 'a.md').write_text('x\n', encoding='utf-8')
            refs = entry_refs('- [规格](a.md#Q1)，v1；[场景](b.md)，v2\n[外部](https://x.example/y)', root, root)
            self.assertEqual([r['label'] for r in refs], ['规格', '场景', '外部'])
            self.assertEqual([r['tail'] for r in refs], ['v1', 'v2', ''])
            self.assertEqual(refs[0]['fragment'], 'Q1')
            self.assertEqual(refs[0]['problem'], '')
            self.assertIn('打不开', refs[1]['problem'])
            self.assertEqual(refs[2]['kind'], 'external')
            outside = entry_refs('[上级](../x.md)', root, root)
            self.assertIn('项目目录之外', outside[0]['problem'])
            self.assertEqual(entry_refs('[坏](%00.md)', root, root)[0]['kind'], 'local')

    def test_locate_entry_finds_heads_sections_and_fields(self):
        rec = self.parse('已验证\n- 改后：通过\n需求\n- R1 提醒\n- R10 另一条\n材料版本 = v1\n')
        self.assertTrue(locate_entry(rec, ''))
        self.assertTrue(locate_entry(rec, '已验证'))
        self.assertTrue(locate_entry(rec, 'R1'))
        self.assertTrue(locate_entry(rec, '改后'))
        self.assertTrue(locate_entry(rec, '材料版本'))
        self.assertFalse(locate_entry(rec, 'R2'))
        self.assertFalse(locate_entry(self.parse('需求\n- R10 另一条\n'), 'R1'))

    def test_locate_entry_fragment_boundary_in_item_heads_and_fields(self):
        for suffix, expected in (
            ('-draft', False), ('.1', False), ('-_draft', False), ('._draft', False),
            ('. 说明', True), ('-说明', True), ('：说明', True), (' 说明', True),
            ('', True), ('-', True), ('.', True), ('-：说明', True), ('.说明', True),
        ):
            for template in ('需求\n- R1{}\n', 'R1{} = 说明\n'):
                with self.subTest(suffix=suffix, template=template):
                    self.assertEqual(locate_entry(self.parse(template.format(suffix)), 'R1'), expected)

    def test_current_tier_takes_latest_reassessment(self):
        rec = self.parse('档位与理由 = 小改动。先看\n')
        self.assertEqual(current_tier(rec, self.loc), '小改动')
        rec = self.parse('档位与理由 = 小改动。先看\n重判记录\n- 无\n')
        self.assertEqual(current_tier(rec, self.loc), '小改动')
        rec = self.parse('档位与理由 = 小改动。先看\n重判记录\n- 发现时点 = 2026-11-16\n  当前档位 = 新功能\n- 发现时点 = 2026-11-20\n  当前档位 = 新项目\n')
        self.assertEqual(current_tier(rec, self.loc), '新项目')
        self.assertIsNone(current_tier(self.parse('档位与理由 = 随便\n'), self.loc))
        self.assertEqual(tier_prefix('新功能。理由', self.loc['tier']), '新功能')

    def test_ref_items_reads_sections_and_multiline_fields(self):
        rec = self.parse('确认记录\n- [一](a.md)\n- [二](b.md)\n项目确认 = [三](c.md)\n')
        self.assertEqual(ref_items(rec, '确认记录'), ['[一](a.md)', '[二](b.md)'])
        self.assertEqual(ref_items(rec, '项目确认'), ['[三](c.md)'])
        self.assertEqual(ref_items(rec, '没有'), [])


if __name__ == '__main__':
    unittest.main()
