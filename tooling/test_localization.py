"""Exercise the English edition and the compatibility of its Chinese source."""

import ast
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from string import Formatter
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
TOOLING = ROOT / 'tooling'
FIXTURES = TOOLING / 'fixtures'
LANGUAGES = {lang: json.loads((ROOT / f'locales/{lang}.json').read_text()) for lang in ('en', 'zh')}


def markdown_paths(path):
    return {item.relative_to(path) for item in path.rglob('*.md')}


def run(script, *args):
    return subprocess.run([sys.executable, '-B', str(script), *map(str, args)], capture_output=True, text=True)


def schema(value):
    return {key: schema(item) for key, item in value.items()} if isinstance(value, dict) else type(value)


class LocalizationTests(unittest.TestCase):
    def test_parallel_files_and_schema(self):
        for prefix in (ROOT, ROOT / 'templates'):
            self.assertEqual(markdown_paths(prefix / 'en'), markdown_paths(prefix / 'zh'), prefix)
        self.assertEqual(schema(LANGUAGES['en']), schema(LANGUAGES['zh']))
        self.assertEqual(LANGUAGES['en']['path'], LANGUAGES['zh']['path'])
        self.assertEqual(LANGUAGES['en']['lang'], 'en')
        content = re.compile(r'^\*\*([MCF]\d+) ', re.M)
        constitution = ROOT / 'zh/constitution/constitution.md'
        for source in [*sorted((ROOT / 'zh/flow').glob('*.md')), constitution]:
            translated = ROOT / 'en' / source.relative_to(ROOT / 'zh')
            self.assertEqual(content.findall(source.read_text()), content.findall(translated.read_text()), translated)
        for source in (ROOT / 'zh/paradigms').glob('*.md'):
            translated = ROOT / 'en/paradigms' / source.name
            self.assertEqual(re.findall(r'（场景 (\d+)）', source.read_text()),
                             re.findall(r'\(Scenario (\d+)\)', translated.read_text()), translated)
        version = re.search(r'^版本 (\d+\.\d+\.\d+)$', constitution.read_text(), re.M)[1]
        self.assertIn(f'Version {version}\n', (ROOT / 'en/constitution/constitution.md').read_text())

    def test_profiles_keep_official_links_and_checked_dates(self):
        for source in (ROOT / 'zh/profiles').glob('*.md'):
            if source.name == 'README.md':
                continue
            with self.subTest(profile=source.name):
                original = source.read_text()
                translated = (ROOT / 'en/profiles' / source.name).read_text()
                date = re.search(r'^最后核对：(\d{4}-\d{2}-\d{2})$', original, re.M)[1]
                self.assertIn(f'Last checked: {date}\n', translated)
                self.assertEqual(re.findall(r'^- https://.*$', original, re.M),
                                 re.findall(r'^- https://.*$', translated, re.M))
                self.assertLessEqual(len(translated.splitlines()), 30)
                self.assertEqual(len(re.findall(r'^\w[^=\n]* = ', translated, re.M)), 7)
                self.assertIn(f']({source.name})', (ROOT / 'en/profiles/README.md').read_text())

    def test_project_templates_use_the_translated_record_fields(self):
        chinese = ROOT / 'templates/zh'
        fields = LANGUAGES['zh']['field']
        english = LANGUAGES['en']['field']
        pattern = re.compile(r'^(?:#+ |[ \t-]*)([^\n=]+?)(?:\s*=|$)', re.M)
        for relative in sorted(markdown_paths(chinese) - {Path('AGENTS.md'), Path('README.md')}):
            original = set(pattern.findall((chinese / relative).read_text()))
            translated = set(pattern.findall((ROOT / 'templates/en' / relative).read_text()))
            expected = {english[key] for key, value in fields.items() if value in original}
            with self.subTest(template=relative):
                self.assertTrue(expected.issubset(translated), expected - translated)

    def test_english_references_and_skill_metadata(self):
        skill = ROOT / 'skills/piton'
        skill_doc = (skill / 'SKILL.md').read_text()
        self.assertIn(f'\nname: {skill.name}\n', skill_doc)
        description = re.search(r'description: >-\n((?:  .*\n)+)', skill_doc)[1]
        self.assertLessEqual(len(' '.join(description.split())), 1024)
        self.assertLess(len(skill_doc.splitlines()), 200)
        self.assertEqual(
            set((skill / 'assets/locales').glob('*.json')),
            {skill / 'assets/locales/en.json', skill / 'assets/locales/zh.json'},
        )
        roots = (ROOT / 'en', skill / 'references/en', ROOT / 'docs')
        pages = [skill / 'SKILL.md', skill / 'references/coverage.md', ROOT / 'README.md', ROOT / 'CONTRIBUTING.md']
        pages.extend(page for root in roots for page in root.rglob('*.md'))
        for page in pages:
            with self.subTest(page=page.relative_to(ROOT)):
                body = re.sub(r'(?ms)^```.*?^```[^\n]*', '', page.read_text())
                if page.is_relative_to(skill / 'references/en') or page == skill / 'references/coverage.md':
                    self.assertNotRegex(body, r'[\u4e00-\u9fff]')
                body = re.sub(r'`[^`\n]+`', '', body)
                for link in re.findall(r'\]\(([^()\s]+)\)', body):
                    url = urlsplit(link)
                    if url.scheme:
                        continue
                    local = (page.parent / unquote(url.path)).resolve() if url.path else page
                    self.assertTrue(local.exists(), (page, link))
                    if url.fragment and local.suffix == '.md':
                        headings = re.findall(r'^#+ (.*)$', local.read_text(), re.M)
                        slugs = {re.sub(r'[^\w -]', '', heading.lower()).replace(' ', '-') for heading in headings}
                        self.assertIn(url.fragment, slugs, (page, link))

    def test_diagnostic_translation_preserves_format_arguments(self):
        catalog = json.loads((TOOLING / 'messages.en.json').read_text())
        formatter = Formatter()

        def arguments(template):
            return {key for _, key, _, _ in formatter.parse(template) if key is not None}

        for source, translated in catalog.items():
            with self.subTest(message=source):
                self.assertEqual(arguments(source), arguments(translated))
        paths = ['piton.py', 'install.py', 'export_skill.py', 'diff_gate.py', 'record_io.py', *[item.name for item in TOOLING.glob('check_*.py')]]
        for name in paths:
            tree = ast.parse((TOOLING / name).read_text())
            for node in ast.walk(tree):
                if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == 'tr'):
                    continue
                for child in ast.walk(node.args[0]):
                    if isinstance(child, ast.Constant) and isinstance(child.value, str):
                        self.assertIn(child.value, catalog, name)

    def test_english_install_upgrade_and_small_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            kit = project / 'piton'
            installer = TOOLING / 'install.py'
            installed = run(installer, '--lang', 'en', '--profiles', 'react', project)
            self.assertEqual(installed.returncode, 0, installed.stdout + installed.stderr)
            self.assertIn('Installed piton/locales/en.json', installed.stdout)
            self.assertNotRegex(installed.stdout, r'[\u4e00-\u9fff]')
            manifest = json.loads((kit / '.piton-manifest.json').read_text())
            self.assertEqual((manifest['lang'], manifest['profiles']), ('en', ['react']))
            self.assertFalse((kit / 'locales/zh.json').exists())

            checker = TOOLING / 'check_small_change.py'
            result = run(checker, project)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('SKIP | F1', result.stdout)
            self.assertNotRegex(result.stdout, r'[\u4e00-\u9fff]')

            index = (kit / 'status.md').read_text().rstrip() + '\n| 1 | Small change | Delivered | [Update icon](tasks/1.md) |\n'
            (kit / 'status.md').write_text(index)
            template = (kit / 'templates/small-change/task-record.md').read_text()
            entries = iter(('1', 'Only the orders sidebar icon changes', 'Icon renders for valid orders and is omitted for an empty list',
                            'Updated the orders sidebar link', 'The two icon scenarios passed', 'The changed entry point',
                            'python3 -B -m unittest test_orders', 'Ran 2 tests. OK', 'None'))
            task = re.sub(r'<TODO:[^<>]+>', lambda match: next(entries), template).replace('In progress', 'Delivered')
            (kit / 'tasks/1.md').write_text(task)
            result = run(checker, project)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('PASS | F4', result.stdout)
            self.assertIn('PASS | F11', result.stdout)
            self.assertNotRegex(result.stdout, r'[\u4e00-\u9fff]')

            blocked = run(installer, '--lang', 'zh', '--upgrade', '--force-upgrade', project)
            self.assertEqual(blocked.returncode, 2, blocked.stdout + blocked.stderr)
            self.assertIn('--lang en', blocked.stderr)
            upgraded = run(installer, '--lang', 'en', '--upgrade', project)
            self.assertEqual(upgraded.returncode, 0, upgraded.stdout + upgraded.stderr)
            self.assertEqual((kit / 'status.md').read_text(), index)
            self.assertEqual((kit / 'tasks/1.md').read_text(), task)

    def test_english_standalone_checks_preserve_gates_and_failures(self):
        terms = {
            value: LANGUAGES['en'][section][key]
            for section, values in LANGUAGES['zh'].items() if isinstance(values, dict)
            for key, value in values.items()
        }
        terms.update({'无': 'None', '是': 'Yes', '否': 'No', '已验证': 'Verified'})
        vocabulary = re.compile('|'.join(map(re.escape, sorted(terms, key=len, reverse=True))))
        cases = (
            ('feature', 'ok-feature-delivered', 'UNAVAILABLE | F15'),
            ('feature', 'ok-project-delivered', 'PASS | F8'),
            ('hotfix', 'ok-hotfix-rollback', 'PASS | F5'),
            ('discovery', 'good-discovery-and-decisions', 'PASS | F18'),
        )
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / 'piton'
            shutil.copytree(ROOT / 'skills/piton', skill)
            install_help = run(skill / 'scripts/install.py', '--help')
            self.assertEqual(install_help.returncode, 0, install_help.stdout + install_help.stderr)
            self.assertIn('Install or upgrade Piton', install_help.stdout)
            self.assertNotRegex(install_help.stdout, r'[\u4e00-\u9fff]')
            for checker, fixture, passed in cases:
                with self.subTest(fixture=fixture):
                    project = Path(tmp) / fixture
                    project.mkdir()
                    install = run(skill / 'scripts/install.py', '--lang', 'en', project)
                    self.assertEqual(install.returncode, 0, install.stdout + install.stderr)
                    source = FIXTURES / f'check_{checker}_records' / fixture / 'piton'
                    for file in source.rglob('*.md'):
                        target = project / 'piton' / file.relative_to(source)
                        target.parent.mkdir(parents=True, exist_ok=True)
                        body = vocabulary.sub(lambda match: terms[match[0]], file.read_text())
                        target.write_text(body)
                    result = run(skill / f'scripts/check_{checker}_records.py', project, '--today', '2026-12-07')
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertIn(passed, result.stdout)
                    if fixture == 'ok-feature-delivered':
                        gate = project / 'piton/tasks/1/confirmations/1.md'
                        original = gate.read_text()
                        gate.write_text(re.sub(r'^  Reply link = .+$', '  Reply link = [Reply](<TODO: relative-path>)',
                                               original, flags=re.M))
                        rejected = run(skill / 'scripts/check_feature_records.py', project)
                        self.assertEqual(rejected.returncode, 1, rejected.stdout + rejected.stderr)
                        self.assertIn('FAIL | F12', rejected.stdout)
                        gate.write_text(original)
                    if checker == 'feature':
                        overview = project / 'piton/status.md'
                        overview.write_text(overview.read_text().replace('Task ID', 'Unknown column', 1))
                        rejected = run(skill / 'scripts/check_feature_records.py', project)
                        self.assertEqual(rejected.returncode, 1, rejected.stdout + rejected.stderr)
                        self.assertIn('status.md is missing these headers: Task ID', rejected.stdout)
