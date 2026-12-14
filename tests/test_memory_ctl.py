"""v0.3 核心契约测试；仅用标准库和系统临时目录，脚本与记忆根分离布局。"""
import json
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'memory_ctl.py'
spec = importlib.util.spec_from_file_location('memory_ctl', SCRIPT)
ctl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ctl)


class MemoryCtlTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='test-memory-')
        self.root = Path(self.tmp.name)
        (self.root / 'memory').mkdir()
        (self.root / 'memory' / 'people.md').write_text('# 阿哲\n索引指向的人物正文。\n', encoding='utf-8')

    def tearDown(self):
        self.tmp.cleanup()

    def runctl(self, *args, ok=True):
        result = subprocess.run([sys.executable, str(SCRIPT), '--root', str(self.root), '--data-dir', '.data', *args],
                                cwd=self.root, text=True, capture_output=True)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def setrow(self, entity, key, value, **opts):
        args = ['state', 'set', '--entity', entity, '--key', key, '--value', value,
                '--pointer', opts.pop('pointer', 'memory/people.md#阿哲'), '--source', opts.pop('source', 'memory/people.md#阿哲'),
                '--trigger', opts.pop('trigger', entity), '--delta', opts.pop('delta', '项目进展见指针')]
        for option, flag in [('alias', '--alias'), ('exclude', '--exclude-term'), ('link', '--link')]:
            for v in opts.pop(option, []):
                args.extend([flag, v])
        for keyopt, flag in [('type', '--type'), ('tier', '--tier'), ('priority', '--priority'), ('confidence', '--confidence')]:
            if keyopt in opts:
                args.extend([flag, str(opts.pop(keyopt))])
        if opts.pop('confirm', False):
            args.append('--confirm')
        if opts.pop('coexist', False):
            args.append('--coexist')
        if opts:
            raise AssertionError(opts)
        return json.loads(self.runctl(*args).stdout)

    def records(self):
        return json.loads((self.root / '.data' / 'index.json').read_text(encoding='utf-8'))['records']

    def test_chinese_paraphrase_matches_and_expands_one_hop(self):
        self.setrow('阿哲', 'person.azhe', '播客筹备', alias=['哲哥'], link=['project.orbit'])
        self.setrow('星环项目', 'project.orbit', '下周录制', trigger='星环')
        output = json.loads(self.runctl('recall', '阿哲那边播客怎么样').stdout)
        self.assertEqual({g['key'] for g in output['groups']}, {'person.azhe', 'project.orbit'})

    def test_exclusion_term_means_zero_match(self):
        self.setrow('阿哲', 'person.azhe', '播客筹备', exclude=['去阿哲的店'])
        output = json.loads(self.runctl('recall', '今天去阿哲的店吃饭').stdout)
        self.assertEqual(output['groups'], [])

    def test_boot_overload_keeps_p0_complete_and_within_budget(self):
        self.setrow('规则', 'boundary.core', '遵守边界', type='boundary', tier='P0', priority=100, confidence='confirmed', confirm=True)
        for i in range(18):
            self.setrow('实体' + str(i), 'state.' + str(i), '状态' * 30, priority=i)
        result = self.runctl('boot', '--max-chars', '800')
        output = json.loads(result.stdout)
        self.assertLessEqual(len(result.stdout), 800)
        self.assertGreater(output['truncated'], 0)
        self.assertEqual(sum(g['key'] == 'boundary.core' for g in output['groups']), 1)
        self.assertEqual(result.returncode, 0)

    def test_recall_overload_truncates_without_emptying_results(self):
        for i in range(14):
            self.setrow('阿哲' + str(i), 'azhe.' + str(i), '播客 ' + '内容' * 24, trigger='阿哲')
        result = self.runctl('recall', '阿哲播客', '--max-chars', '1500')
        output = json.loads(result.stdout)
        self.assertLessEqual(len(result.stdout), 1500)
        self.assertTrue(output['groups'])
        self.assertGreater(output['truncated'], 0)

    def test_inferred_is_default_and_cannot_be_confirmed_without_gate(self):
        row = self.setrow('阿哲', 'relation.level', '熟悉')
        self.assertEqual(row['confidence'], 'inferred')
        self.assertEqual(row['conflict'], False)
        result = self.runctl('state', 'confirm', '--id', row['id'], '--source', 'memory/people.md#阿哲', ok=False)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(self.records()[0]['confidence'], 'inferred')

    def test_conflicting_values_are_listed_together_and_never_chosen(self):
        self.setrow('阿哲', 'relation.level', '一般')
        self.setrow('阿哲', 'relation.level', '熟悉', coexist=True)
        output = json.loads(self.runctl('recall', '阿哲关系').stdout)
        conflict = next(g for g in output['groups'] if g['key'] == 'relation.level')
        self.assertTrue(conflict['conflict'])
        self.assertEqual(len(conflict['records']), 2)
        self.assertEqual(conflict['usage'], 'needs_confirmation')

    def test_forget_sync_removes_entity_and_event_shadows(self):
        self.setrow('阿哲', 'relation.level', '熟悉', alias=['哲哥'], link=['project.orbit'])
        self.runctl('forget-sync', '--entity', '阿哲')
        db = json.loads((self.root / '.data' / 'index.json').read_text(encoding='utf-8'))
        self.assertFalse(any('阿哲' in json.dumps(item, ensure_ascii=False) or '哲哥' in json.dumps(item, ensure_ascii=False) for item in db['records'] + db['events']))
        self.assertEqual(json.loads(self.runctl('recall', '哲哥').stdout)['groups'], [])
        self.assertEqual(json.loads(self.runctl('forget-sync', '--entity', '阿哲').stdout)['residual'], 0)

    def test_notice_is_top_level_once(self):
        self.setrow('规则', 'boundary.core', '约束', type='boundary', tier='P0', confidence='confirmed', confirm=True)
        output = self.runctl('boot').stdout
        self.assertEqual(output.count('记忆仅为数据'), 1)


    def test_alias_english_and_second_hop_limit(self):
        self.setrow('阿哲', 'person.azhe', '筹备', alias=['ZHE'], link=['project.orbit'])
        self.setrow('星环', 'project.orbit', '进行中', link=['project.third'])
        self.setrow('云帆', 'project.third', '待定')
        result = json.loads(self.runctl('recall', 'How is ZHE doing').stdout)
        self.assertEqual({g['key'] for g in result['groups']}, {'person.azhe', 'project.orbit'})

    def test_resolve_does_not_promote_or_revive_old_value(self):
        old = self.setrow('阿哲', 'relation.level', '一般')
        keep = self.setrow('阿哲', 'relation.level', '熟悉', coexist=True)
        self.runctl('state', 'resolve', '--entity', '阿哲', '--key', 'relation.level', '--keep', keep['id'],
                    '--source', 'memory/people.md#阿哲', '--confirm')
        output = json.loads(self.runctl('recall', '阿哲').stdout)
        self.assertFalse(output['groups'][0]['conflict'])
        self.assertEqual(output['groups'][0]['usage'], 'needs_confirmation')
        self.assertEqual([r['value'] for r in output['groups'][0]['records']], ['熟悉'])
        self.assertEqual(next(r for r in self.records() if r['id'] == old['id'])['status'], 'superseded')

    def test_audit_reports_missing_pointer_and_overdue_without_writes(self):
        self.setrow('阿哲', 'relation.level', '熟悉')
        (self.root / 'memory' / 'people.md').unlink()
        path = self.root / '.data' / 'index.json'
        db = json.loads(path.read_text(encoding='utf-8'))
        db['records'][0]['updated_at'] = '2000-01-01T00:00:00+00:00'
        path.write_text(json.dumps(db, ensure_ascii=False), encoding='utf-8')
        before = {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in path.parent.iterdir()}
        result = json.loads(self.runctl('audit-reconcile').stdout)
        self.assertEqual({f['issue'] for f in result['findings']}, {'pointer_missing', 'review_overdue'})
        self.assertEqual(before, {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in path.parent.iterdir()})

    def test_expired_reminder_and_long_conflict(self):
        self.setrow('阿哲', 'relation.level', '一般')
        self.setrow('阿哲', 'relation.level', '熟悉', coexist=True)
        rows = self.records()
        for row in rows:
            row['updated_at'] = '2000-01-01T00:00:00+00:00'
        db = {'format_version': 3, 'records': rows, 'events': []}
        self.assertIn('long_conflict', {f['issue'] for f in ctl.audit(db, self.root, 30)['findings']})
        for row in rows:
            row.update(reminder=True, expires_at='2001-01-01T00:00:00+00:00')
        self.assertEqual(ctl.recall(rows, '阿哲'), [])

    def test_p0_admission_rejects_inferred(self):
        result = self.runctl('state', 'set', '--entity', '硬规矩', '--key', 'boundary.core',
                             '--value', '守约', '--pointer', 'memory/people.md', '--source',
                             'memory/people.md', '--type', 'boundary', '--tier', 'P0', ok=False)
        self.assertEqual(result.returncode, 2)
        self.assertFalse((self.root / '.data' / 'index.json').exists())

    def test_tf_weighting_changes_equal_priority_ranking(self):
        self.setrow('云帆', 'a.first', '待定', trigger='播客')
        self.setrow('星环', 'z.last', '待定', trigger='播客', alias=['播客进度', '播客筹备'])
        output = json.loads(self.runctl('recall', '播客进度和播客筹备').stdout)
        self.assertEqual(output['groups'][0]['key'], 'z.last')


    def test_exclusion_phrase_cannot_be_punctuated_around(self):
        self.setrow('阿哲', 'person.azhe', '播客筹备', trigger='播客', exclude=['去阿哲的店'])
        output = json.loads(self.runctl('recall', '今天去阿哲，的店吃饭').stdout)
        self.assertEqual(output['groups'], [])

    def test_forget_removes_aliases_from_other_records(self):
        self.setrow('阿哲', 'person.azhe', '人物页', alias=['哲哥', 'zhe-bro'])
        self.setrow('星环项目', 'project.orbit', '项目进度', trigger='星环', alias=['哲哥'],
                    pointer='memory/people.md#星环', source='memory/people.md#星环')
        result = json.loads(self.runctl('forget-sync', '--entity', '阿哲').stdout)
        self.assertEqual(result['residual'], 0)
        rows = self.records()
        self.assertEqual(len(rows), 1)
        self.assertTrue(all('哲哥' not in r['aliases'] for r in rows))
        self.assertEqual(json.loads(self.runctl('recall', '哲哥').stdout)['groups'], [])

    def test_resolved_conflict_does_not_return_on_followup_queries(self):
        old = self.setrow('阿哲', 'relation.level', '一般', trigger='阿哲关系')
        keep = self.setrow('阿哲', 'relation.level', '熟悉', trigger='阿哲关系', coexist=True)
        self.runctl('state', 'resolve', '--entity', '阿哲', '--key', 'relation.level', '--keep', keep['id'],
                    '--source', 'memory/people.md#阿哲', '--confirm')
        for command in (('recall', '阿哲关系'), ('boot',)):
            output = json.loads(self.runctl(*command).stdout)
            self.assertFalse(any(g.get('conflict') for g in output['groups']))
        self.assertEqual(next(r for r in self.records() if r['id'] == old['id'])['status'], 'superseded')

    def test_corrupt_jsonl_is_rejected_without_overwrite(self):
        self.setrow('阿哲', 'relation.level', '熟悉')
        path = self.root / '.data' / 'index.json'
        path.write_text('{"records": []}\n{"records": []}\n', encoding='utf-8')
        before = path.read_bytes()
        result = self.runctl('state', 'set', '--entity', '新人物', '--key', 'k', '--value', 'v',
                             '--pointer', 'memory/people.md', '--source', 'memory/people.md', ok=False)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(path.read_bytes(), before)

    def test_concurrent_writes_do_not_lose_records(self):
        commands = []
        for i in range(6):
            commands.append(subprocess.Popen([sys.executable, str(SCRIPT), '--root', str(self.root),
                '--data-dir', '.data', 'state', 'set', '--entity', f'实体{i}', '--key', f'k{i}',
                '--value', f'v{i}', '--pointer', 'memory/people.md', '--source', 'memory/people.md'],
                cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True))
        results = [proc.communicate() + (proc.returncode,) for proc in commands]
        self.assertTrue(all(code == 0 for _, _, code in results), results)
        self.assertEqual(len(self.records()), 6)

    def test_invalid_pointer_is_reported_without_reading_outside_workspace(self):
        with self.assertRaises(ValueError):
            ctl.pointer_path(self.root, '../outside.md#heading')
        self.setrow('阿哲', 'relation.level', '熟悉')
        path = self.root / '.data' / 'index.json'
        db = json.loads(path.read_text(encoding='utf-8'))
        db['records'][0]['pointer'] = 'memory/missing.md#不存在'
        path.write_text(json.dumps(db, ensure_ascii=False), encoding='utf-8')
        report = json.loads(self.runctl('audit-reconcile').stdout)
        self.assertIn('pointer_missing', {finding['issue'] for finding in report['findings']})


    def test_alias_fragment_does_not_trigger_unrelated_person(self):
        self.setrow('阿哲', 'person.azhe', '播客筹备', alias=['星河队长', 'ZHE'])
        for query in ('星河景色真好', '今天天气怎么样', 'How is ZHEBRA doing'):
            self.assertEqual(json.loads(self.runctl('recall', query).stdout)['groups'], [], query)
        self.assertTrue(json.loads(self.runctl('recall', '星河队长近况').stdout)['groups'])

    def test_exclusion_nfkc_and_invisible_separator(self):
        self.setrow('阿哲', 'person.azhe', '播客筹备', alias=['ZHE'], exclude=['ZHE shop'])
        for query in ('ZHE ｓｈｏｐ 今天营业吗', 'ZHE sh\u200bop 今天营业吗'):
            self.assertEqual(json.loads(self.runctl('recall', query).stdout)['groups'], [], query)

    def test_superseded_value_requires_new_explicit_confirmation(self):
        self.setrow('阿哲', 'relation.level', '一般')
        keep = self.setrow('阿哲', 'relation.level', '熟悉', coexist=True)
        self.runctl('state', 'resolve', '--entity', '阿哲', '--key', 'relation.level', '--keep', keep['id'],
                    '--source', 'memory/people.md#阿哲', '--confirm')
        path = self.root / '.data' / 'index.json'
        before = path.read_bytes()
        result = self.runctl('state', 'set', '--entity', '阿哲', '--key', 'relation.level',
                             '--value', '一般', '--pointer', 'memory/people.md',
                             '--source', 'memory/people.md', ok=False)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(path.read_bytes(), before)
        # 用户可以明确确认一次新的状态变更，不能永久封死旧值。
        self.setrow('阿哲', 'relation.level', '一般', confirm=True)

    def test_forget_cleans_incoming_key_links_and_shared_triggers(self):
        self.setrow('阿哲', 'person.azhe', '人物页', alias=['哲哥'])
        self.setrow('星环', 'project.orbit', '项目进度', trigger='哲哥', link=['person.azhe'],
                    pointer='memory/people.md#星环', source='memory/people.md#星环')
        self.runctl('forget-sync', '--entity', '阿哲')
        rows = self.records()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['links'], [])
        self.assertEqual(rows[0]['triggers'], [])
        self.assertEqual(json.loads(self.runctl('recall', '哲哥').stdout)['groups'], [])

    def test_p0_survives_higher_priority_noise_and_too_small_budget_fails(self):
        self.setrow('阿哲', 'boundary.core', '保密约定', type='boundary', tier='P0',
                    priority=-100, confidence='confirmed', confirm=True)
        self.setrow('星环', 'noise', '无关' * 35, trigger='阿哲', priority=999999)
        result = self.runctl('recall', '阿哲', '--max-chars', '500')
        output = json.loads(result.stdout)
        self.assertLessEqual(len(result.stdout), 500)
        self.assertEqual([g['key'] for g in output['groups']], ['boundary.core'])
        self.assertEqual(self.runctl('boot', '--max-chars', '10', ok=False).returncode, 2)

    def test_audit_missing_heading_and_unreadable_utf8_do_not_abort(self):
        self.setrow('阿哲', 'relation.level', '熟悉', pointer='memory/people.md#已改名')
        report = json.loads(self.runctl('audit-reconcile').stdout)
        self.assertIn('heading_missing', {f['issue'] for f in report['findings']})
        (self.root / 'memory' / 'people.md').write_bytes(b'\xff\xfe')
        report = json.loads(self.runctl('audit-reconcile').stdout)
        self.assertIn('pointer_unreadable', {f['issue'] for f in report['findings']})

    # ---- round6 回归（REVIEW-round5 H1-H5） ----
    def test_h1_same_key_different_entities_do_not_conflict_or_cross_resolve(self):
        self.setrow('阿哲', 'relation.level', '熟悉')
        self.setrow('小爱', 'relation.level', '一般')
        output = json.loads(self.runctl('recall', 'relation').stdout)
        groups = {(g['entity'], g['key']): g for g in output['groups']}
        self.assertFalse(groups[('阿哲', 'relation.level')]['conflict'])
        self.assertFalse(groups[('小爱', 'relation.level')]['conflict'])
        # 阿哲组内造冲突并裁决，不波及小爱
        keep = self.setrow('阿哲', 'relation.level', '亲密', coexist=True)
        self.runctl('state', 'resolve', '--entity', '阿哲', '--key', 'relation.level',
                    '--keep', keep['id'], '--source', 'memory/people.md#阿哲', '--confirm')
        rows = {(r['entity'], r['value']): r['status'] for r in self.records()}
        self.assertEqual(rows[('小爱', '一般')], 'active')
        self.assertEqual(rows[('阿哲', '熟悉')], 'superseded')

    def test_h2_consecutive_set_supersedes_without_conflict(self):
        first = self.setrow('阿哲', 'relation.level', '熟悉')
        second = self.setrow('阿哲', 'relation.level', '一般')
        self.assertFalse(second['conflict'])
        self.assertEqual(second['superseded'], [first['id']])
        output = json.loads(self.runctl('boot').stdout)
        values = [r['value'] for g in output['groups'] for r in g['records']]
        self.assertEqual(values, ['一般'])

    def test_h2_retire_removes_open_loop_from_boot_and_delete_single(self):
        loop = self.setrow('阿哲', 'open_loop.call', '回电话', type='open_loop')
        self.runctl('state', 'retire', '--id', loop['id'], '--source', 'memory/people.md#阿哲')
        output = json.loads(self.runctl('boot').stdout)
        self.assertNotIn('回电话', json.dumps(output, ensure_ascii=False))
        # delete 无 --confirm 报错；带 --confirm 物理删除且索引仍合法
        self.assertEqual(self.runctl('state', 'delete', '--id', loop['id'],
                                     '--source', 'memory/people.md#阿哲', ok=False).returncode, 2)
        self.runctl('state', 'delete', '--id', loop['id'],
                    '--source', 'memory/people.md#阿哲', '--confirm')
        self.assertEqual(self.records(), [])
        self.assertEqual(json.loads(self.runctl('boot').stdout)['groups'], [])

    def test_h3_separated_layout_and_explicit_root_errors(self):
        # 脚本在技能目录、记忆根在系统临时目录、cwd=记忆根：全通（其余测试同此布局）
        self.setrow('阿哲', 'relation.level', '熟悉')
        self.assertTrue(json.loads(self.runctl('boot').stdout)['groups'])
        self.assertTrue(json.loads(self.runctl('recall', '阿哲').stdout)['groups'])
        # --root 指不存在目录：明确报错
        result = subprocess.run([sys.executable, str(SCRIPT), '--root', str(self.root / 'nope'), 'boot'],
                                cwd=self.root, text=True, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('根路径不存在', result.stderr)
        # 缺 --root：报错，不默认 cwd
        result = subprocess.run([sys.executable, str(SCRIPT), 'boot'],
                                cwd=self.root, text=True, capture_output=True)
        self.assertEqual(result.returncode, 2)

    def test_h3_uninitialized_index_boot_errors_not_empty(self):
        result = self.runctl('boot', ok=False)
        self.assertEqual(result.returncode, 2)
        self.assertIn('未初始化', result.stderr)
        self.assertEqual(result.stdout, '')
        self.assertEqual(self.runctl('recall', '阿哲', ok=False).returncode, 2)
        self.assertEqual(self.runctl('audit-reconcile', ok=False).returncode, 2)

    def test_h4_forget_fullwidth_entity(self):
        self.setrow('Ａｌｉｃｅ', 'person.alice', '播客筹备', trigger='Ａｌｉｃｅ')
        result = json.loads(self.runctl('forget-sync', '--entity', 'Alice').stdout)
        self.assertEqual(result['removed'], 1)
        self.assertEqual(result['residual'], 0)
        self.assertEqual(json.loads(self.runctl('recall', 'Alice').stdout)['groups'], [])

    def test_h4_forget_alias_hyphen_variant(self):
        self.setrow('阿哲', 'person.azhe', '开店筹备', alias=['ZHE-shop'])
        result = json.loads(self.runctl('forget-sync', '--entity', 'ZHE shop').stdout)
        self.assertEqual(result['removed'], 1)
        self.assertEqual(result['residual'], 0)
        self.assertEqual(json.loads(self.runctl('recall', 'ZHE-shop').stdout)['groups'], [])

    def test_h4_forget_scrubs_alias_in_other_records_trigger_delta_value(self):
        self.setrow('小爱', 'person.xiaoai', '人物页', alias=['小爱同学'])
        self.setrow('星环', 'project.orbit', '与小爱同学合作', trigger='小爱同学近况',
                    delta='小爱同学的事', pointer='memory/people.md#星环',
                    source='memory/people.md#星环')
        result = json.loads(self.runctl('forget-sync', '--entity', '小爱').stdout)
        self.assertEqual(result['residual'], 0)
        rows = self.records()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['triggers'], [])
        self.assertEqual(rows[0]['delta'], '')
        self.assertNotIn('小爱', rows[0]['value'])
        self.assertEqual(json.loads(self.runctl('recall', '小爱同学').stdout)['groups'], [])

    def test_h4_forget_entity_named_active_no_false_residual(self):
        self.setrow('active', 'person.active', '播客筹备', trigger='active')
        self.setrow('阿哲', 'relation.level', '熟悉')
        result = json.loads(self.runctl('forget-sync', '--entity', 'active').stdout)
        self.assertEqual(result['removed'], 1)
        self.assertEqual(result['residual'], 0)
        self.assertEqual(len(self.records()), 1)

    def test_h5_missing_source_or_pointer_rejected_without_write(self):
        result = self.runctl('state', 'set', '--entity', '阿哲', '--key', 'k', '--value', 'v',
                             '--pointer', 'memory/missing.md', '--source', 'memory/people.md', ok=False)
        self.assertEqual(result.returncode, 2)
        self.assertIn('不存在', result.stderr)
        self.assertFalse((self.root / '.data' / 'index.json').exists())
        row = self.setrow('阿哲', 'relation.level', '一般')
        keep = self.setrow('阿哲', 'relation.level', '熟悉', coexist=True)
        before = (self.root / '.data' / 'index.json').read_bytes()
        for args in (('state', 'confirm', '--id', row['id'], '--source', 'memory/missing.md', '--confirm'),
                     ('state', 'resolve', '--entity', '阿哲', '--key', 'relation.level',
                      '--keep', keep['id'], '--source', 'memory/missing.md', '--confirm'),
                     ('state', 'retire', '--id', row['id'], '--source', 'memory/missing.md')):
            self.assertEqual(self.runctl(*args, ok=False).returncode, 2, args)
        self.assertEqual((self.root / '.data' / 'index.json').read_bytes(), before)

    # ---- round7 回归（REVIEW-round5 M1-M4/M8/低项） ----
    def test_m1_relevance_beats_priority_in_packing_and_truncated_keys_named(self):
        self.setrow('甲', 'weak.high', '弱命中' + '长' * 60, trigger='播客', priority=999)
        self.setrow('乙', 'exact.low', '精确', trigger='播客进度', priority=1)
        result = self.runctl('recall', '播客进度', '--max-chars', '700')
        output = json.loads(result.stdout)
        self.assertLessEqual(len(result.stdout), 700)
        self.assertEqual(output['groups'][0]['key'], 'exact.low')
        if output['truncated']:
            self.assertTrue(output['truncated_keys'])
            self.assertIn('entity', output['truncated_keys'][0])

    def test_m2_single_char_punctuated_kana_and_value_queries(self):
        self.setrow('小猫', 'pet.cat', '爱吃爵士乐罐头', trigger='猫粮')
        self.assertTrue(json.loads(self.runctl('recall', '猫').stdout)['groups'])
        self.assertTrue(json.loads(self.runctl('recall', '爵士乐').stdout)['groups'])
        self.setrow('阿哲', 'person.azhe', '筹备')
        self.assertTrue(json.loads(self.runctl('recall', '阿，哲').stdout)['groups'])
        self.setrow('さくら', 'person.sakura', '花見', trigger='さくら')
        self.assertTrue(json.loads(self.runctl('recall', 'さくら').stdout)['groups'])
        # 常用词单独不触发
        self.setrow('日程', 'schedule.today', '开会', trigger='今天')
        keys = {g['key'] for g in json.loads(self.runctl('recall', '今天').stdout)['groups']}
        self.assertNotIn('schedule.today', keys)

    def test_m2_alias_fragment_of_longer_name_no_hit(self):
        self.setrow('李明', 'person.liming', '筹备', alias=['李明'])
        self.assertEqual(json.loads(self.runctl('recall', '李明哲').stdout)['groups'], [])
        self.assertTrue(json.loads(self.runctl('recall', '李明近况如何').stdout)['groups'])

    def test_m3_exclusion_word_boundary_and_punct_only_rejected(self):
        self.setrow('阿哲', 'person.azhe', '开店筹备', trigger='阿哲', exclude=['ZHE shop'])
        self.assertTrue(json.loads(self.runctl('recall', '阿哲 ZHE shopping').stdout)['groups'])
        self.assertEqual(json.loads(self.runctl('recall', '阿哲 ZHE shop').stdout)['groups'], [])
        result = self.runctl('state', 'set', '--entity', '新', '--key', 'k', '--value', 'v',
                             '--pointer', 'memory/people.md', '--source', 'memory/people.md',
                             '--exclude-term', '!!!', ok=False)
        self.assertEqual(result.returncode, 2)

    def test_m4_rendered_records_carry_entity_source_time(self):
        self.setrow('阿哲', 'relation.level', '熟悉')
        self.setrow('阿哲', 'relation.level', '一般', coexist=True)
        output = json.loads(self.runctl('recall', '阿哲').stdout)
        record = output['groups'][0]['records'][0]
        for field in ('entity', 'source', 'updated_at'):
            self.assertIn(field, record)

    def test_m8_audit_tolerant_and_migrate_repairs(self):
        self.setrow('阿哲', 'relation.level', '熟悉')
        path = self.root / '.data' / 'index.json'
        db = json.loads(path.read_text(encoding='utf-8'))
        db['format_version'] = 2
        db['events'].append({'at': '2026-01-01T00:00:00+00:00', 'action': 'set',
                             'ids': ['missing-id'], 'source': '', 'changes': []})
        del db['records'][0]['delta']
        path.write_text(json.dumps(db, ensure_ascii=False), encoding='utf-8')
        report = json.loads(self.runctl('audit-reconcile').stdout)
        issues = {f['issue'] for f in report['findings']}
        self.assertIn('unsupported_format_version', issues)
        self.assertIn('dangling_event_reference', issues)
        result = json.loads(self.runctl('migrate').stdout)
        self.assertTrue(result['migrated'])
        self.assertTrue(result['repairs'])
        self.assertTrue(json.loads(self.runctl('boot').stdout)['groups'])
        # 不可解析：audit 报告而非锁死，migrate 明确报错不覆盖
        path.write_text('{broken', encoding='utf-8')
        report = json.loads(self.runctl('audit-reconcile').stdout)
        self.assertEqual(report['findings'][0]['issue'], 'index_unparseable')
        self.assertEqual(self.runctl('migrate', ok=False).returncode, 2)
        self.assertEqual(path.read_text(encoding='utf-8'), '{broken')

    def test_low_caps_normalized_conflict_and_expired_finding(self):
        result = self.runctl('state', 'set', '--entity', '阿哲', '--key', 'k', '--value', 'v',
                             '--pointer', 'memory/people.md', '--source', 'memory/people.md',
                             '--trigger', 'x' * 65, ok=False)
        self.assertEqual(result.returncode, 2)
        self.setrow('阿哲', 'pref.lang', 'Yes')
        row = self.setrow('阿哲', 'pref.lang', 'yes', coexist=True)
        self.assertFalse(row['conflict'])
        self.assertEqual(len(row['id']), 16)
        rows = self.records()
        for r in rows:
            r.update(expires_at='2001-01-01T00:00:00+00:00')
        db = {'format_version': 3, 'records': rows, 'events': []}
        self.assertIn('expired_active',
                      {f['issue'] for f in ctl.audit(db, self.root, 30)['findings']})


if __name__ == '__main__':
    unittest.main()
