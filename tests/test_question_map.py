"""Exercise the offline work records through the same public check in either tool."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PERSONA = (ROOT / 'scripts/question_map.py').exists() or (ROOT / 'scripts/validate_package.py').exists()
sys.path.insert(0, str(ROOT / ('scripts' if PERSONA else 'tools')))
from question_map import inspect_questions, format_counts, review_point  # noqa: E402


class QuestionMapTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.skill = self.root / '.agents/skills/advisor'
        self.ledger = 'transworld-identity' if PERSONA else 'fidelity-ledger'
        self.map = self.root / self.ledger / 'question-map.json'
        self.map.parent.mkdir()
        self.base = 'references/clusters/' if PERSONA else 'references/'
        self.first = self.skill / self.base / 'reference-gates.md'
        self.first.parent.mkdir(parents=True)
        self.core = self.skill / 'SKILL.md'
        self.routes = f'[When can I enter?]({self.base}reference-gates.md)\n'
        self.core.write_text('# Advisor\n<!-- question-map: 1 -->\n## Access\n' + self.routes)
        self.first.write_text('# Gates\n## Hours <!-- Frameworks & Structure -->\n'
                              'The gate opens at dawn in summer. (Journal (1960) · ch. 1)\n')
        self.modules = [self.first]
        self.standing = [self.core]
        self.item = {'summary': 'Summer hours', 'role': 'support', 'locator': 'ch. 1',
                     'targets': [self.base + 'reference-gates.md#Hours']}
        self.work = {'title': 'Journal (1960)', 'scope': 'partial', 'read': ['ch. 1'],
                     'items': [self.item]}
        self.works = [self.work]

    def check(self, **kw):
        self.map.write_text(json.dumps({'version': 1, 'works': self.works}, ensure_ascii=False))
        return inspect_questions(self.root, self.skill, self.ledger, self.modules, self.standing, **kw)

    def test_edition_title_and_localized_heading_resolve_both_ways(self):
        self.assertEqual(self.check(required=True), {
            'mode': 'questions', 'inspected': 1, 'full': 0, 'partial': 1,
            'contributing': 1, 'modules': 1})
        self.assertIn('editorial', format_counts(self.check()).lower())
        self.first.write_text(self.first.read_text().replace('Hours', 'Times'))
        with self.assertRaisesRegex(ValueError, 'Hours'):
            self.check()

    def test_unknown_locator_cannot_become_evidence_by_repetition(self):
        self.item['locator'] = 'ch. 8'
        self.first.write_text(self.first.read_text().replace('ch. 1', 'ch. 8'))
        with self.assertRaisesRegex(ValueError, 'ch. 8'):
            self.check()

    def test_standalone_source_list_is_not_a_claim(self):
        for prefix in ('- ', '1. ', '[Framing] ', '[User anchor] '):
            self.first.write_text('# Gates\n## Hours\n' + prefix + '(Journal (1960) · ch. 1)\n')
            with self.subTest(prefix=prefix), self.assertRaisesRegex(ValueError, 'prose'):
                self.check()

    def test_markdown_headings_match_the_visible_label_including_literal_underscores(self):
        original = self.first.read_text()
        self.item['targets'] = [self.base + 'reference-gates.md#Opening  hours_by_day']
        self.first.write_text(original.replace('## Hours', '## *Opening*  `hours_by_day`'))
        self.check()
        self.first.write_text(self.first.read_text() + '\n## Opening  hours_by_day\n')
        with self.assertRaisesRegex(ValueError, 'exact'):
            self.check()

    def test_retrieve_cited_block_under_its_actual_heading_only(self):
        for addition in ('\n## Storms\nFlooding closes gates. (Journal (1960) · ch. 1)',
                         '\nThis does not follow. (Unknown · p. 1)',
                         '\nSnow opens them. (Journal (1960) · ch. 42)',
                         '\nA new editorial generalization.',
                         '\n[Framing] An excluded claim. (Unknown · p. 1)'):
            with self.subTest(addition=addition):
                before = self.first.read_text()
                self.first.write_text(before + addition)
                with self.assertRaisesRegex(ValueError, 'reference-gates'):
                    self.check()
                self.first.write_text(before)

    def test_role_cues_cannot_be_grouped_or_erased(self):
        self.works.append({'title': '后记', 'scope': 'full', 'read': ['第3页'], 'items': [
            {'locator': '第3页', 'summary': 'Guard gives a different schedule',
             'role': 'other speaker', 'cue': '守门人', 'targets': self.item['targets']}]})
        old = self.first.read_text()
        self.first.write_text(old + '\n他说八点以后才开门。（后记 · 第3页 · 守门人）')
        self.assertEqual(self.check()['contributing'], 2)
        for s in ('（后记 · 第3页）', '（后记 · 第3页 · 记者）',
                  '(Journal (1960) · ch. 1) （后记 · 第3页 · 守门人）',
                  '(Journal (1960) · ch. 1, 后记 · 第3页 · 守门人)'):
            self.first.write_text(old + '\nThey agree. ' + s)
            with self.assertRaises(ValueError):
                self.check()

    def test_fences_comments_and_duplicate_headings_are_not_support(self):
        text = self.first.read_text()
        for value in (text + '\n## Hours\n', text.replace('## Hours', '```\n## Hours') + '```',
                      text.replace('The gate', '<!-- The gate') + '-->',
                      text.replace('The gate', '~~~md\nThe gate') + '~~~',
                      text.replace('The gate', 'This claim has no attribution. <!-- The gate') + '-->'):
            self.first.write_text(value)
            with self.assertRaises(ValueError):
                self.check()

    def test_orphan_must_not_hide_behind_an_index_or_commented_link(self):
        for stub in ('', '[Browse](references/topic-index.md)', '<!-- ' + self.routes + ' -->',
                     '```md\n' + self.routes + '```', self.routes.replace('.md)', '.md#absent)')):
            with self.subTest(router=stub), self.assertRaisesRegex(ValueError, 'reference-gates'):
                self.check(router=stub)
        self.check(router=self.routes.replace('.md)', '.md#hours)'))
        self.check(router=self.routes.replace('When can I enter?', '`When can I enter?`'))

    def test_only_introductory_metadata_is_exempt(self):
        self.first.write_text(self.first.read_text().replace('# Gates\n', '# Gates\n\n**Depth**: reference\n\n'))
        self.check()
        self.first.write_text(self.first.read_text() + '\n**Type**: All visitors may enter any time.\n')
        with self.assertRaisesRegex(ValueError, 'uncited'):
            self.check()

    def test_parenthesized_explanation_does_not_become_a_second_citation(self):
        self.first.write_text(self.first.read_text().replace('summer. (Journal (1960) · ch. 1)',
                                                             'summer (on the east side (Journal (1960) · ch. 1)).'))
        self.check()

    def test_fold_in_reuses_evidence_and_relinks_a_split_without_raw_text(self):
        second = self.first.with_name('reference-doors.md')
        second.write_text('# Doors\n## Schedule\nSide doors use summer hours. (Journal (1960) · ch. 1)')
        self.modules.append(second)
        self.routes += f'[Side doors]({self.base}reference-doors.md)\n'
        self.core.write_text(self.core.read_text() + self.routes)
        self.item['targets'].append(self.base + 'reference-doors.md#Schedule')
        self.assertEqual(self.check()['modules'], 2)
        self.assertEqual(self.check()['contributing'], 1)
        # A later edition qualifies only the new question.
        revision = {'locator': '`2', 'summary': 'Sunday exception', 'role': 'revision',
                    'cue': '1970 change', 'targets': [self.item['targets'][-1]]}
        self.works.append({'title': 'Journal (1970)', 'scope': 'full',
                           'read': ['`2'], 'items': [revision]})
        with self.assertRaisesRegex(ValueError, '1970 change'):
            self.check()
        second.write_text(second.read_text() + '\n\nSince 1970, except Sundays. '
                          '(Journal (1970) · `2 · 1970 change)\n')
        self.assertEqual(self.check()['contributing'], 2)
        self.item['targets'].pop()
        with self.assertRaisesRegex(ValueError, 'reference-doors'):
            self.check()

    def test_omission_and_standing_only_count_once(self):
        self.core.write_text(self.core.read_text() + 'The public schedule prevails.\n')
        excluded = {'summary': 'Same point', 'locator': 'p. 1',
                    'role': 'support', 'reason': 'No distinct condition'}
        self.works.extend([
            {'title': 'Review', 'scope': 'full', 'read': ['p. 1'], 'items': [excluded]},
            {'title': 'Memo', 'scope': 'partial', 'read': ['`5'], 'items': [
                {'summary': 'Rules', 'locator': '`5', 'role': 'support',
                 'targets': ['SKILL.md#Access']}]},
        ])
        self.assertEqual(self.check(), dict(mode='questions', inspected=3, full=1,
                                           partial=2, contributing=2, modules=1))
        excluded['reason'] = ''
        with self.assertRaisesRegex(ValueError, 'reason'):
            self.check()
        excluded['reason'] = 'Repetition'
        self.first.write_text(self.first.read_text() + '\nAn exception. (Review · p. 1)')
        with self.assertRaisesRegex(ValueError, 'Review'):
            self.check()

    def test_duplicate_work_and_noncanonical_target_fail(self):
        self.works.append(dict(self.work, title='JOURNAL (1960)'))
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            self.check()
        self.works.pop()
        for target in ('../SKILL.md#Access', self.ledger + '/log.md#Hours', 'SKILL.md#'):
            self.item['targets'] = [target]
            with self.assertRaises(ValueError):
                self.check()

    def test_ledger_cannot_become_a_runtime_link_or_retrieval_target(self):
        misplaced = self.first.parent / 'question-map.json'
        misplaced.write_text('{}')
        with self.assertRaisesRegex(ValueError, 'private'):
            self.check()
        misplaced.unlink()
        self.first.write_text(self.first.read_text() +
                              '\n[Framing] [Look up evidence](../../' + self.ledger + '/question-map.json)')
        with self.assertRaisesRegex(ValueError, 'private|ledger'):
            self.check()

    def test_exact_marker_pair_outside_frontmatter(self):
        original = self.core.read_text()
        for s in (self.routes, original + '\n<!-- question-map: 1 -->',
                  '---\n<!-- question-map: 1 -->\n---\n' + self.routes):
            self.core.write_text(s)
            with self.assertRaisesRegex(ValueError, 'question-map'):
                self.check()

    def test_sizing_labels_in_examples_do_not_change_the_review_point(self):
        self.assertEqual(review_point('# Hours\n'), 5000)
        self.assertEqual(review_point('<!-- review: complex -->'), 8000)
        self.assertEqual(review_point('<!-- review: long -->'), 10000)
        self.assertEqual(review_point('~~~md\n<!-- review: long -->\n~~~'), 5000)
        self.assertEqual(review_point('# Hours\n## Summer\n<!-- review: long -->'), 5000)
        self.assertEqual(review_point('# Hours\n\n    <!-- review: long -->'), 5000)
