#!/usr/bin/env python3
'''逐项验证需求前半与决策记录的检查。'''

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import check_discovery_records as cdr
    from . import record_io
else:
    import check_discovery_records as cdr
    import record_io

PROJECT = 'piton/project.md'
FIXTURES = Path(__file__).with_name('fixtures') / 'check_discovery_records'
EXPERIENCE = """产品经验 = 一般
开发经验 = 缺乏
判断依据 = 用户自述，见[首次沟通](conversation.md)
用户更正 = 无
"""


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.loc = record_io.read_locale(record_io.KIT_ROOT / 'locales' / 'zh.json')

    def put(self, path, value):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(value, encoding='utf-8')

    def context(self):
        return cdr.Context(self.root, self.loc, cdr.parse_today('2026-12-07'))

    def check_rule(self, rule, function, *args, error=None, absent=None, count=1):
        ctx = self.context()
        function(ctx, *args)
        if error:
            self.assertIn(error, '\n'.join(ctx.errs[rule]))
        else:
            self.assertEqual(ctx.errs[rule], [])
            self.assertEqual(ctx.counts[rule], count)
        if absent:
            self.assertIn(f'{rule} {absent}', '\n'.join(ctx.absent))
        else:
            self.assertEqual(ctx.absent, [])
        return ctx

    def test_experience_before_any_task(self):
        self.put(PROJECT, EXPERIENCE)
        self.put('piton/conversation.md', '用户说从没部署过服务。\n')
        self.check_rule('F17', cdr.check_experience)

    def test_experience_rejects_bad_value_source_and_correction(self):
        self.put(PROJECT, EXPERIENCE.replace('一般', '新手').replace('用户更正 = 无\n', ''))
        ctx = self.check_rule('F17', cdr.check_experience, error='产品经验')
        self.assertIn('打不开', '\n'.join(ctx.errs['F17']))
        self.assertIn('用户更正', '\n'.join(ctx.errs['F17']))

    def test_experience_external_source_is_absent(self):
        self.put(PROJECT, EXPERIENCE.replace('conversation.md', 'https://example.org/chat'))
        self.check_rule('F17', cdr.check_experience, absent='判断依据的链接', count=1)

    def test_experience_marks_unclear_position_after_workflow_entry_absent(self):
        self.put(PROJECT, '档位与理由 = 新项目\n' + EXPERIENCE)
        self.put('piton/conversation.md', '用户说从没部署过服务。\n')
        self.check_rule('F17', cdr.check_experience, absent='经验栏位于档位或需求入口之后')

    def put_prd(self, content=None):
        self.put(PROJECT, EXPERIENCE + '需求文档 = [提醒](prd.md)\n')
        self.put('piton/prd.md', PRD if content is None else content)
        self.put('piton/confirmation.md', CONFIRMATION)

    def test_prd_checks_pending_request_without_reply(self):
        self.put_prd()
        self.check_rule('F18', cdr.check_prd)

    def test_prd_rejects_unknown_problem_missing_scene_boundary_and_request(self):
        self.put_prd(PRD.replace('上游编号 = P1', '上游编号 = P9')
                     .replace('- 排除项 = 在线支付\n', '')
                     .replace('- R1 [发信失败](scenarios.md#S1)\n', '')
                     .replace('confirmation.md#Q1', 'confirmation.md#Q3'))
        ctx = self.check_rule('F18', cdr.check_prd, error='已登记的问题编号')
        for message in ('排除项', '验收场景', '找不到条目'):
            self.assertIn(message, '\n'.join(ctx.errs['F18']))

    def test_prd_external_request_is_absent(self):
        self.put_prd(PRD.replace('confirmation.md#Q1', 'https://example.org/request'))
        self.check_rule('F18', cdr.check_prd, absent='piton/prd.md 的「确认记录」')

    def put_overview(self, fragment='Q1', *, with_prd=True):
        if with_prd:
            self.put_prd()
        else:
            self.put(PROJECT, EXPERIENCE)
            self.put('piton/confirmation.md', CONFIRMATION)
        self.put('piton/tasks/1.md', '档位与理由 = 新项目。\n'
                 '待决定项 = [选邮箱](../confirmation.md#Q1)\n')
        goal_link = '，见[需求文档](prd.md)' if with_prd else ''
        self.put('piton/overview.md', f'我要什么 = 自动提醒{goal_link}\n'
                 '我缺什么\n'
                 f'- 待决定项 = [确定邮箱](confirmation.md#{fragment})\n'
                 '怎么办 = 先生成清单\n')

    def test_project_overview_compares_resolved_question_locations(self):
        self.put_overview()
        self.check_rule('F19', cdr.check_project_overview)

    def test_project_overview_reads_heading_paragraphs_and_keeps_following_section(self):
        self.put_overview()
        self.put('piton/overview.md', '## 我要什么\n自动提醒。\n\n'
                 '见[需求文档](prd.md)。\n'
                 '我缺什么\n- 待决定项 = [确定邮箱](confirmation.md#Q1)\n'
                 '## 怎么办\n先生成清单。\n')
        ctx = self.check_rule('F19', cdr.check_project_overview)
        doc = ctx.doc(self.root / 'piton/overview.md')
        self.assertEqual(doc['fields']['我要什么'], '自动提醒。\n见[需求文档](prd.md)。')

    def test_project_overview_rejects_different_questions_in_same_file(self):
        self.put_overview('Q2')
        self.check_rule('F19', cdr.check_project_overview, error='同一确认问题')

    def test_project_overview_includes_feature_task_linked_via_main_goal(self):
        self.put_prd()
        self.put('piton/tasks/1.md', '档位与理由 = 小改动。\n待决定项 = 无\n')
        self.put('piton/tasks/2/confirmations/feature.md', CONFIRMATION)
        self.put(
            'piton/tasks/2.md',
            '档位与理由 = 新功能。\n'
            '待决定项 = [确认规格](2/confirmations/feature.md#Q1)\n'
            '## 主线目标与当前小目标\n'
            '- 主线目标 = 完成首版，见[需求文档](../prd.md#R1)\n',
        )
        self.put(
            'piton/overview.md',
            '我要什么 = 自动提醒，见[需求文档](prd.md)\n'
            '## 我缺什么\n'
            '- 待决定项 = [确认规格](tasks/2/confirmations/feature.md#Q1)\n'
            '怎么办 = 确认后实现\n',
        )
        self.check_rule('F19', cdr.check_project_overview)

    def test_project_overview_rejects_missing_feature_task_pending_decision(self):
        self.put_prd()
        self.put('piton/tasks/1.md', '档位与理由 = 小改动。\n待决定项 = 无\n')
        self.put('piton/tasks/2/confirmations/feature.md', CONFIRMATION)
        self.put(
            'piton/tasks/2.md',
            '档位与理由 = 新功能。\n'
            '待决定项 = [确认规格](2/confirmations/feature.md#Q1)\n'
            '## 主线目标与当前小目标\n'
            '- 主线目标 = 完成首版，见[需求文档](../prd.md#R1)\n',
        )
        self.put(
            'piton/overview.md',
            '我要什么 = 自动提醒，见[需求文档](prd.md)\n'
            '## 我缺什么\n'
            '- 待决定项 = 无\n'
            '怎么办 = 确认后实现\n',
        )
        self.check_rule('F19', cdr.check_project_overview, error='同一确认问题')

    def test_project_overview_without_prd_is_absent(self):
        self.put_overview(with_prd=False)
        self.check_rule('F19', cdr.check_project_overview, absent='没有 PRD')

    def test_selection_checks_only_records_selected_by_caller(self):
        self.put('piton/tasks/1.md', '决策记录 = [清单顺序](1/decisions/2.md)\n')
        self.put('piton/tasks/1/decisions/2.md', '决定 = 先列最近到期\n')
        self.put('piton/decision.md', '体量 = 首版二十个客户\n'
                 '维护成本 = 每月本机备份\n用户技能 = 用户能运行脚本\n'
                 '不做 / 用现有 = 比较手工清单\n')
        self.check_rule('F20', cdr.check_selection, ['piton/decision.md'])

    def test_selection_requires_all_four_fields(self):
        self.put('piton/decision.md', '决定 = 留在本机\n体量 = 二十个客户\n')
        self.check_rule('F20', cdr.check_selection, ['piton/decision.md'], error='维护成本')

    def test_decision_link_checks_caller_objects(self):
        self.put('piton/decision.md', '决定 = 复用已有导出接口\n')
        self.check_rule('C1', cdr.check_decision_link, [('适配器', '[取舍](piton/decision.md)')])

    def test_decision_link_rejects_unreadable_target_and_empty_decision(self):
        self.put('piton/decision.md', '决定 = 无\n')
        ctx = self.check_rule('C1', cdr.check_decision_link,
                              [('适配器', 'piton/decision.md'), ('公共接口', 'piton/missing.md')],
                              error='缺「决定」')
        self.assertIn('打不开', '\n'.join(ctx.errs['C1']))

    def test_decision_link_reads_heading_paragraph_before_a_field(self):
        self.put('piton/decision.md', '## 决定\n复用已有导出接口。\n体量 = 二十个客户\n')
        self.check_rule('C1', cdr.check_decision_link, [('适配器', 'piton/decision.md')])

    def test_record_parser_keeps_tables_and_fenced_blocks_out_of_heading_prose(self):
        text = ('## 做了什么\n更新提醒清单。\n\n'
                '| 产物编号 | 上游编号 |\n| --- | --- |\n| S1 | R1 |\n'
                '## 决定\n```text\n这里只是示例。\n```\n')
        parsed = record_io.parse_record(text, set(self.loc['field'].values()), set())
        self.assertEqual(parsed['fields'], {'做了什么': '更新提醒清单。'})
        self.assertEqual(record_io.parse_table(text)[1], [{'产物编号': 'S1', '上游编号': 'R1'}])

    def test_record_parser_preserves_sections_with_html_anchors(self):
        text = ('<a id="tier"></a>\n档位与理由 = 新项目\n'
                '## 问题与证据\n<a id="P1"></a>\n- P1 漏发提醒\n'
                '## 需求\n  <a name=\'R1\'> </a>\n- R1 生成提醒清单\n'
                '## 所问事项\n<a id="Q1"></a>\n- Q1 确认提醒时间\n')
        parsed = record_io.parse_record(text, set(self.loc['field'].values()), set())
        self.assertEqual(parsed['fields'], {'档位与理由': '新项目'})
        self.assertEqual(parsed['anchors'], {'tier', 'P1', 'R1', 'Q1'})
        for section, head in (
            ('问题与证据', 'P1 漏发提醒'),
            ('需求', 'R1 生成提醒清单'),
            ('所问事项', 'Q1 确认提醒时间'),
        ):
            with self.subTest(section=section):
                self.assertEqual(parsed['sections'][section], [{'head': head, 'fields': {}}])
        for fragment in ('tier', 'P1', 'R1', 'Q1'):
            with self.subTest(fragment=fragment):
                self.assertTrue(record_io.locate_entry(parsed, fragment))

    def put_trace(self, upstream='P1', orphan='孤儿项 = 无\n'):
        self.put_prd()
        self.put('piton/traceability.md', '编号追溯矩阵\n\n'
                 '| 产物编号 | 上游编号 | 下游位置 | 上游位置 |\n'
                 '| --- | --- | --- | --- |\n'
                 f'| R1 | {upstream} | [需求](prd.md#R1) | [问题](prd.md#P1) |\n\n'
                 + orphan)

    def test_trace_links_checks_both_ends_and_orphan_disposition(self):
        self.put_trace(orphan='孤儿项\n- TS9 测试缺来源\n  处理决定 = 移除 TS9\n')
        self.check_rule('C2', cdr.check_trace_links)
        self.put_trace()
        self.check_rule('C2', cdr.check_trace_links)

    def test_project_traceability_template_passes_c2(self):
        template = record_io.KIT_ROOT / 'templates/zh/project/traceability.md'
        text = template.read_text(encoding='utf-8')
        for before, after in (
            ('<行为场景说明>', '逾期订单出现在提醒清单中'),
            ('<实现入口说明>', '生成提醒清单'),
            ('<测试入口说明>', '验证清单收录逾期订单'),
            ('[实现文件](<相对路径>)', '[实现文件](../src/reminders.ts)'),
            ('[测试文件](<相对路径>)', '[测试文件](../tests/reminders.test.ts)'),
        ):
            self.assertIn(before, text)
            text = text.replace(before, after)
        self.put('piton/traceability.md', text)
        self.put('piton/prd.md', '## 问题与证据\n\n- P1 尾款逾期需要手工催办\n\n'
                 '## 需求\n\n- R1 汇总逾期尾款\n  上游编号 = P1\n')
        self.put('piton/tasks/2/scenarios.md', '## 行为场景\n\n- S1 清单收录逾期订单\n')
        self.put('src/reminders.ts', 'export const isOverdue = (days: number) => days > 0;\n')
        self.put('tests/reminders.test.ts', 'import { isOverdue } from "../src/reminders";\n'
                 'if (!isOverdue(1)) throw new Error("Expected an overdue order");\n')
        self.check_rule('C2', cdr.check_trace_links)

    def test_trace_links_rejects_mismatched_id_and_undisposed_orphan(self):
        self.put_trace(upstream='P2', orphan='孤儿项\n- TS9 测试缺来源\n')
        ctx = self.check_rule('C2', cdr.check_trace_links, error='与所指条目 P1 不一致')
        self.assertIn('缺处置记录', '\n'.join(ctx.errs['C2']))

    def test_trace_links_cross_checks_declared_downstream_upstream(self):
        self.put_trace()
        self.put_prd(PRD.replace('  上游编号 = P1', '  上游编号 = P2'))
        self.check_rule('C2', cdr.check_trace_links, error='与下游记录自行登记的')

    def test_trace_links_rejects_prd_fragment_with_hyphen_suffix(self):
        output = io.StringIO()
        with redirect_stdout(output):
            code = cdr.main([str(FIXTURES / 'bad-c2-prd-fragment-hyphen-suffix'), '--today', '2026-12-07'])
        self.assertEqual(code, 1, output.getvalue())
        self.assertIn('失败｜C2', output.getvalue())
        self.assertIn('在 piton/prd.md 里找不到条目「P1」', output.getvalue())

    def test_trace_links_reports_missing_matrix_after_requirements_are_registered(self):
        self.put_prd()
        self.check_rule('C2', cdr.check_trace_links, error='piton/traceability.md 不存在')

    def test_trace_links_rejects_empty_matrix_without_requirements(self):
        self.put('piton/traceability.md', '编号追溯矩阵\n\n'
                 '| 产物编号 | 上游编号 | 下游位置 | 上游位置 |\n'
                 '| --- | --- | --- | --- |\n\n'
                 '孤儿项 = 无\n')
        self.check_rule('C2', cdr.check_trace_links, error='「编号追溯矩阵」没有数据行')

    def test_trace_links_keeps_prose_before_nonempty_matrix_header_error(self):
        self.put_trace()
        path = 'piton/traceability.md'
        text = (self.root / path).read_text(encoding='utf-8')
        # 导语合法，保留非空矩阵只报表头错误的断言，用重复列触发错误。
        self.put(path, text.replace('编号追溯矩阵\n', '编号追溯矩阵\n记录需求来自哪个问题。\n')
                 .replace('| 产物编号 |', '| 产物编号 | 产物编号 |')
                 .replace('| --- | --- | --- | --- |', '| --- | --- | --- | --- | --- |')
                 .replace('| R1 | P1 |', '| R1 | R1 | P1 |'))
        ctx = self.check_rule('C2', cdr.check_trace_links, error='缺少或重复表头')
        self.assertEqual(len(ctx.errs['C2']), 1, ctx.errs['C2'])

    def test_trace_links_accepts_prose_before_four_column_matrix(self):
        for case in ('good-c2-trace-intro', 'good-c2-trace-multiline-intro'):
            with self.subTest(case=case):
                output = io.StringIO()
                with redirect_stdout(output):
                    code = cdr.main([str(FIXTURES / case), '--today', '2026-12-07'])
                self.assertEqual(code, 0, output.getvalue())
                self.assertIn('通过｜C2', output.getvalue())

    def test_trace_links_reports_header_and_data_errors_after_prose(self):
        for suffix, header_error, empty_error in (
            ('missing-column', True, False), ('duplicate-column', True, False),
            ('no-table', True, True), ('empty-table', False, True),
        ):
            with self.subTest(suffix=suffix):
                case = FIXTURES / f'bad-c2-trace-intro-{suffix}'
                output = io.StringIO()
                with redirect_stdout(output):
                    code = cdr.main([str(case), '--today', '2026-12-07'])
                text = output.getvalue()
                self.assertEqual(code, 1, text)
                self.assertIn('失败｜C2', text)
                self.assertEqual('缺少或重复表头' in text, header_error, text)
                self.assertEqual('没有数据行' in text, empty_error, text)

    def test_trace_links_marks_inline_orphan_absent_without_a_pass(self):
        self.put_trace(orphan='孤儿项 = TS9 测试缺来源\n')
        ctx = self.check_rule('C2', cdr.check_trace_links, absent='piton/traceability.md')
        output = io.StringIO()
        with redirect_stdout(output):
            cdr.print_results(ctx)
        self.assertIn('缺席｜C2', output.getvalue())
        self.assertIn('缺分条的「处理决定」', output.getvalue())
        self.assertNotIn('通过｜C2', output.getvalue())

    def test_trace_links_checks_inline_and_structured_orphans_independently(self):
        for case, code, absent, failed in (
            ('absent-c2-mixed-inline-orphan', 0, True, False),
            ('bad-c2-mixed-undisposed-orphan', 1, True, True),
            ('bad-c2-structured-undisposed-orphan', 1, False, True),
            ('good-c2-mixed-same-orphan', 0, False, False),
        ):
            with self.subTest(case=case):
                output = io.StringIO()
                with redirect_stdout(output):
                    result = cdr.main([str(FIXTURES / case), '--today', '2026-12-07'])
                text = output.getvalue()
                self.assertEqual(result, code, text)
                self.assertEqual('缺席｜C2' in text, absent, text)
                self.assertEqual('失败｜C2' in text, failed, text)
                self.assertEqual('通过｜C2' in text, not (absent or failed), text)
                if absent:
                    self.assertIn('TS9 未处置', text)
                if failed:
                    self.assertIn('条目缺处置记录：TS11', text)

    def test_trace_links_marks_external_orphan_confirmation_absent(self):
        self.put_trace(orphan='孤儿项 = 已补来源，见[确认](https://example.org/confirmation)\n')
        self.check_rule('C2', cdr.check_trace_links, absent='孤儿项的链接')

    def test_acceptance_links_checks_scene_specific_upstream(self):
        self.put_prd()
        self.put('piton/scenarios.md', '完成标准\n- S1 发信失败时记录\n  上游编号 = R1\n')
        self.check_rule('C3', cdr.check_acceptance_links)

    def test_acceptance_links_rejects_other_requirements_scene_in_same_file(self):
        self.put_prd()
        self.put('piton/scenarios.md', '完成标准\n- S1 发信失败时记录\n  上游编号 = R2\n'
                 '- S2 逾期清单收录尾款\n  上游编号 = R1\n')
        self.check_rule('C3', cdr.check_acceptance_links, error='未对应 R1')

    def test_id_prefix_treats_hyphens_and_dots_as_part_of_ids(self):
        pattern = cdr.id_prefix('S1')
        self.assertIsNotNone(pattern.match('S1 读取失败'))
        for fragment in ('S1-1', 'S1.1'):
            with self.subTest(fragment=fragment):
                self.assertIsNone(pattern.match(fragment))

    def test_acceptance_links_supports_scene_table_with_stable_row_ids(self):
        self.put_prd()
        self.put('piton/scenarios.md', '| 场景 | 上游编号 | 输入条件 | 适用角色 | 可观察结果 |\n'
                 '| --- | --- | --- | --- | --- |\n'
                 '| S1 | R1 | 读取失败 | 订单负责人 | 显示错误 |\n')
        self.check_rule('C3', cdr.check_acceptance_links)

    def test_acceptance_links_supports_numbered_requirements_without_prd(self):
        self.put('piton/tasks/1.md', '档位与理由 = 小改动\n需求\n- PAY-8 汇总尾款\n'
                 '验收场景 = PAY-8：[发信失败](../scenarios.md#S1)\n')
        self.put('piton/scenarios.md', '完成标准\n- S1 发信失败时记录\n  上游编号 = PAY-8\n')
        self.check_rule('C3', cdr.check_acceptance_links)

    def test_acceptance_links_without_independent_small_change_requirements_is_absent(self):
        self.put('piton/tasks/1.md', '档位与理由 = 小改动\n完成标准 = 到期清单可打开\n')
        self.check_rule('C3', cdr.check_acceptance_links, absent='piton/tasks/1.md 小改动', count=0)

    def put_important_decision(self, value):
        self.put('piton/tasks/1.md', '决策记录 = [选择](../decision.md)\n')
        self.put('piton/decision.md', value)

    def test_important_decision_requires_the_four_fields_only_when_marked_yes(self):
        self.put_important_decision(IMPORTANT)
        self.check_rule('C13', cdr.check_important_decision)
        self.put_important_decision('重要决策 = 否。日常维护\n')
        self.check_rule('C13', cdr.check_important_decision, count=0)

    def test_important_decision_rejects_placeholders_and_malformed_markers(self):
        self.put_important_decision(IMPORTANT.replace('逾期天数下降', '<待填写>'))
        self.check_rule('C13', cdr.check_important_decision, error='预期效果')
        self.put_important_decision('重要决策 = 是否待定\n')
        self.check_rule('C13', cdr.check_important_decision, error='须标')

    def put_delivery(self, note, verification=''):
        self.put('piton/tasks/1.md', '档位与理由 = 小改动\n当前状态 = 已交付\n' + note
                 + ('验证结果 = [验证](../verification.md)\n' if verification else ''))
        if verification:
            self.put('piton/verification.md', verification)

    def test_delivery_note_uses_f11_for_inline_and_referenced_evidence(self):
        self.put_delivery('交付说明 = 本次交付检查见下方\n' + VERIFIED)
        self.check_rule('C4', cdr.check_delivery_note)
        self.put_delivery('交付说明 = 本次结果见[验证](../verification.md#V1)\n', VERIFIED)
        self.check_rule('C4', cdr.check_delivery_note)

    def test_small_change_template_supports_c4_with_inline_evidence(self):
        template = record_io.KIT_ROOT / 'templates/zh/small-change/task-record.md'
        text = template.read_text(encoding='utf-8')
        for before, after in (
            ('当前状态 = 进行中', '当前状态 = 已交付'),
            ('<简述本次改动与验证结论，可引用下方已验证条目>', '更新提醒清单，验证通过'),
            ('<可重跑的命令>', 'python3 -m unittest'),
            ('<能判定结果的关键输出>', 'OK'),
            ('<有日志时写 [说明](相对路径)，无日志时整行可省略或写「完整输出 = 无」>', '无'),
        ):
            text = text.replace(before, after)
        self.put('piton/tasks/1.md', text)
        self.check_rule('C4', cdr.check_delivery_note)

    def test_delivery_note_ignores_metadata_but_still_checks_evidence(self):
        note = ('## 交付说明\n'
                '- 交付版本标识 = v2\n'
                '- 最终评审结论 = 可交付\n')
        self.put_delivery(note + VERIFIED)
        self.check_rule('C4', cdr.check_delivery_note)
        self.put_delivery(note)
        self.check_rule('C4', cdr.check_delivery_note, error='缺「命令」和「输出」')
        self.put_delivery(note + '- 完整输出 = 无\n' + VERIFIED)
        ctx = self.check_rule('C4', cdr.check_delivery_note, error='缺「命令」')
        self.assertIn('缺「输出」', '\n'.join(ctx.errs['C4']))

    def test_delivery_note_rejects_missing_inline_output_even_with_other_evidence(self):
        self.put_delivery('交付说明 = 本次交付检查见下方\n'
                          + VERIFIED.replace('  输出 = ok\n', ''), VERIFIED)
        self.check_rule('C4', cdr.check_delivery_note, error='缺「输出」')

    def test_delivery_note_rejects_whole_field_placeholders_and_none(self):
        cases = (('命令', 'python3 -m unittest', '无'), ('输出', 'ok', '<待填写输出>'))
        for field, original, value in cases:
            with self.subTest(field=field, value=value):
                verified = VERIFIED.replace(f'  {field} = {original}', f'  {field} = {value}')
                self.put_delivery('交付说明 = 本次交付检查见下方\n' + verified)
                self.check_rule('C4', cdr.check_delivery_note, error=f'缺「{field}」')

    def test_delivery_note_allows_angle_brackets_within_commands(self):
        for command in ('cmd --in <file>', 'cmd --in <文件>'):
            with self.subTest(command=command):
                self.put_delivery('交付说明 = 本次交付检查见下方\n'
                                  + VERIFIED.replace('python3 -m unittest', command))
                self.check_rule('C4', cdr.check_delivery_note)

    def test_delivery_note_marks_external_verification_linked_only_by_known_issues_absent(self):
        self.put_delivery('交付说明 = 已交付清单，见[已知问题](../verification.md#已知问题)\n')
        self.put('piton/verification.md', VERIFIED + '## 已知问题\n- 无\n')
        code, output = self.run_cli()
        self.assertEqual(code, 0, output)
        self.assertIn('缺席｜C4 任务 1 验证外置', output)
        self.assertNotIn('通过｜C4', output)

    def test_unreferenced_external_verification_is_absent(self):
        self.put_delivery('交付说明 = 已交付清单\n', VERIFIED)
        self.check_rule('C4', cdr.check_delivery_note, absent='任务 1 验证外置')

    def test_delivery_note_marks_remote_evidence_and_multiple_notes_absent(self):
        self.put_delivery('交付说明 = [本次验证](https://example.org/run)\n')
        self.check_rule('C4', cdr.check_delivery_note, absent='任务 1 的「交付说明」的链接')
        self.put_delivery('交付说明 = 本次已交付\n', '交付说明 = 相关版本已交付\n' + VERIFIED)
        self.check_rule('C4', cdr.check_delivery_note, absent='任务 1 有多份交付说明')

    def test_delivery_note_skips_future_delivery(self):
        self.put('piton/tasks/1.md', '当前状态 = 待评审\n')
        self.check_rule('C4', cdr.check_delivery_note, count=0)

    def test_delivery_note_does_not_borrow_earlier_inline_verification(self):
        self.put_delivery(VERIFIED + '交付说明 = 本次已经交付\n')
        self.check_rule('C4', cdr.check_delivery_note, error='缺「命令」和「输出」')

    def run_cli(self, *args):
        output = io.StringIO()
        with redirect_stdout(output):
            code = cdr.main([str(self.root), '--today', '2026-12-07', *args])
        return code, output.getvalue()

    def test_cli_merges_an_old_locale_and_marks_absence_without_a_pass(self):
        self.put('locales/zh.json', '{"lang": "zh"}\n')
        self.put('piton/tasks/1.md', '档位与理由 = 小改动\n完成标准 = 到期清单可打开\n')
        code, output = self.run_cli()
        self.assertEqual(code, 0, output)
        self.assertIn('缺少', output)
        self.assertIn('缺席｜C3', output)
        self.assertNotIn('通过｜C3', output)

    def test_cli_discovers_only_locale_and_prefers_chinese_in_either_directory(self):
        self.put('piton/.piton-manifest.json', '{"lang": "zh"}')
        self.put('piton/locales/custom.json', json.dumps({
            'lang': 'custom', 'field': {'product_experience': 'Product experience'},
        }))
        self.put(PROJECT, EXPERIENCE.replace('产品经验', 'Product experience'))
        self.put('piton/conversation.md', '用户描述了现有流程。\n')
        code, output = self.run_cli()
        self.assertEqual(code, 0, output)
        self.assertIn('custom.json 缺少', output)
        self.assertIn('通过｜F17', output)

        self.put('locales/zh.json', '{"lang": "zh"}')
        code, output = self.run_cli()
        self.assertEqual(code, 1, output)
        self.assertIn('locales/zh.json 缺少', output)
        self.assertIn('失败｜F17', output)

    def test_locale_auto_and_explicit_use_matching_kit_defaults(self):
        self.put('kit/locales/zh.json', '{"field": {"decision": "决定"}}')
        self.put('kit/locales/en.json', '{"field": {"decision": "Decision"}}')
        self.put('locales/en.json', '{"lang": "en"}')
        english = self.root / 'locales/en.json'
        with patch.object(record_io, 'KIT_ROOT', self.root / 'kit'), redirect_stdout(io.StringIO()):
            for requested in (None, english):
                with self.subTest(requested=requested):
                    path, locale = record_io.load_locale(self.root, requested)
                    self.assertEqual(path, english)
                    self.assertEqual(locale['field']['decision'], 'Decision')
            self.put('locales/fr.json', '{"lang": "fr"}')
            path, locale = record_io.load_locale(self.root, None)
            self.assertEqual(path, self.root / 'kit/locales/zh.json')
            self.assertEqual(locale['field']['decision'], '决定')
            (self.root / 'kit/locales/zh.json').unlink()
            path, locale = record_io.load_locale(self.root, None)
            self.assertEqual(path, english)
            self.assertEqual(locale['field']['decision'], 'Decision')

    def test_cli_reports_missing_and_unreadable_input(self):
        code, output = self.run_cli()
        self.assertEqual(code, 1, output)
        self.assertIn('没有项目、任务、总览或追溯记录', output)
        self.put(PROJECT, EXPERIENCE)
        (self.root / PROJECT).write_bytes(b'\xff')
        code, output = self.run_cli()
        self.assertEqual(code, 1, output)
        self.assertIn('读取失败', output)
        self.assertNotIn('Traceback', output)


PRD = """材料版本 = p1
问题与证据
- P1 尾款逾期需要手工催办
意图与边界
- 目标使用者 = 订单负责人
- 首版工作 = 汇总尾款
- 排除项 = 在线支付
- 首条用户路径 = 打开提醒清单
成功标准 = 逾期清单每日更新
需求
- R1 汇总逾期尾款
  上游编号 = P1
验收场景
- R1 [发信失败](scenarios.md#S1)
未决问题 = 发信用哪个邮箱
确认记录 = 待确认，见[确认请求](confirmation.md#Q1)
"""

CONFIRMATION = """关口状态 = 待确认
所问事项
- Q1 用哪个邮箱？
- Q2 何时发信？
"""

IMPORTANT = """重要决策 = 是。涉及客户沟通
要解决的真实问题，以及它是真问题的证据 = 上月有四单尾款逾期
预期效果 = 逾期天数下降
验证方法 = 比较每月结清日期
判错条件 = 一个月后逾期天数没有下降
"""

VERIFIED = """已验证
- V1 清单冒烟
  命令 = python3 -m unittest
  输出 = ok
"""
