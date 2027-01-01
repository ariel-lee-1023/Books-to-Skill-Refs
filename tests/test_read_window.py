"""Exercise the post-display boundary. Never promote a slice plan into a read."""
import copy
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[1] / 'tools'
sys.path.insert(0, str(TOOLS))
import reading_audit as audit  # noqa: E402


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)
        self.text = self.dir / 'work'
        self.log = self.dir / 'window.json'
        self.text.write_bytes(('preface\n' + '语🎼abc' * 3800 + '\nend').encode())

    def run_cli(self, *args, stdin=None, ok=True, tool='read_window', error=None):
        p = subprocess.run([sys.executable, str(TOOLS / (tool + '.py')), *map(str, args)],
                           input=stdin, capture_output=True)
        self.assertEqual(p.returncode == 0, ok, p.stderr.decode() or p.stdout[:100])
        self.assertNotIn(b'Traceback', p.stderr)
        if error:
            self.assertRegex(p.stderr.decode(), error)
        return p.stdout

    def init(self):
        self.run_cli('init', self.log, self.text, '--title', 'Book', '--budget', 100)

    def next(self, *args, **kwargs):
        return self.run_cli('next', self.log, self.text, *args, **kwargs)

    def report(self):
        return audit.summarize(json.loads(self.log.read_text()))['Book']

    @staticmethod
    def cues(frame):
        return ''.join(re.findall(r'\[seen [123]=([0-9a-f]{2})\]', frame.decode(errors='replace')))

    def accept(self, returned, *args, **kwargs):
        return self.next('--received', '-', '--note', 'Contrasting reading of the introduction',
                         '--seen', self.cues(returned), *args, stdin=returned, **kwargs)

    def test_old_plan_and_truncation_do_not_verify_reading(self):
        for extra in ({}, {'truncated': True}, {'status': 'truncated'}, {'failed': True},
                      {'clipped': True}, {'success': False}, {'complete': False},
                      {'visible_ranges': [[1, 1], [10, 10]]}, {'tokens': 0}):
            data = {'sources': {'Book': {'lines': 10, 'output_budget': 10}}, 'reads': [
                {'source': 'Book', 'start': 1, 'end': 10, 'tokens': 4, 'reason': 'initial', **extra}]}
            row = audit.summarize(data)['Book']
            self.assertNotEqual(row['coverage_fraction'], 1)
            self.assertEqual(row['status'], 'legacy-unverified')
            self.assertEqual(row['declared_fraction'], 0 if extra else 1, extra)

    def test_missing_historical_fields_have_actionable_errors(self):
        old = {'sources': {'Book': {'lines': 2, 'output_budget': 10}}, 'reads': [
            {'source': 'Book', 'reason': 'initial', 'start': 1, 'end': 2, 'tokens': 2}]}
        for field in ('start', 'end', 'tokens'):
            bad = copy.deepcopy(old)
            del bad['reads'][0][field]
            with self.assertRaisesRegex(ValueError, 'Book.*missing ' + field):
                audit.summarize(bad)
        self.log.write_text(json.dumps(bad))
        self.run_cli(self.log, tool='reading_audit', ok=False, error='Book.*missing tokens')
        self.next(ok=False, error='Book.*missing tokens')

    def test_decode_for_validation_only(self):
        for raw, error in ((b'', 'empty source'), ('\ufeff\r\n'.encode(), 'empty source'),
                           ('\u3000\ufeff\u00a0'.encode(), 'empty source'), (b'abc\0def', 'NUL')):
            self.text.write_bytes(raw)
            self.run_cli('init', self.log, self.text, '--title', 'Book', '--budget', 1,
                         ok=False, error=error)
            self.assertFalse(self.log.exists())
        raw = '\ufeff\u3000Opening.\r\n'.encode()
        self.text.write_bytes(raw)
        self.init()
        source = audit.load(self.log)['sources']['Book']
        self.assertEqual(set(source), {'bytes', 'lines', 'sha256', 'output_budget', 'blocks'})
        self.assertEqual(source['sha256'], audit.digest(raw))
        self.assertEqual(source['bytes'], len(raw))
        self.accept(self.next(), '--stop')
        self.run_cli(self.log, '--source', 'Book', self.text, '--require-full', tool='reading_audit')

    def test_ambiguous_work_titles_fail_before_reading(self):
        from read_window import plan
        for title in ('A · B', ' A', 'A\nB'):
            with self.assertRaisesRegex(ValueError, 'title'):
                plan(title, b'text', 10)
        self.run_cli('init', self.log, self.text, '--title', 'Straße', '--budget', 1)
        other = self.dir/'another'
        other.write_bytes(b'Different text')
        self.run_cli('init', self.dir/'b', other, '--title', 'STRASSE', '--budget', 1)
        self.run_cli('merge', self.log, self.dir/'b', '--out', self.dir/'out', ok=False,
                     error='Straße.*STRASSE')

    def test_shared_text_needs_a_reason_for_each_extra_copy_in_any_order(self):
        from read_window import plan
        self.text.write_bytes(b'The same source.\n')
        self.init()
        other = self.dir/'other'
        other.write_bytes(self.text.read_bytes())
        second = self.dir/'second'
        self.run_cli('init', second, other, '--title', 'Copy', '--budget', 1)
        output = self.dir/'merged'
        for left, right in ((self.log, second), (second, self.log)):
            self.run_cli('merge', left, right, '--out', output, ok=False,
                         error='(Book.*Copy|Copy.*Book).*shared-text-reason')
            self.assertFalse(output.exists())
        combined = audit.load(self.log)
        combined['sources'].update(audit.load(second)['sources'])
        output.write_text(json.dumps(combined))
        self.run_cli(output, tool='reading_audit', ok=False, error='Book.*Copy.*shared-text-reason')
        additional = self.dir/'additional'
        why = 'Two catalog entries share this exact transcription.'
        self.run_cli('init', additional, other, '--title', 'Separate', '--budget', 1,
                     '--shared-text-reason', why)
        self.run_cli('merge', additional, self.log, second, '--out', self.dir/'three',
                     ok=False, error='Book.*Copy')
        frozen = self.dir/'plan'
        self.run_cli('merge', additional, self.log, '--out', frozen)
        source = audit.load(frozen)['sources']['Separate']
        self.assertEqual(source['shared_text_reason'], why)
        self.accept(self.next(), '--stop')
        wire = self.run_cli('next', additional, other)
        self.run_cli('next', additional, other, '--received', '-', '--seen', self.cues(wire),
                     '--note', 'L1. The transcription matches.', stdin=wire)
        merged = self.dir/'review'
        self.run_cli('merge', self.log, additional, '--out', merged)
        self.run_cli(merged, '--against', frozen, '--source', 'Book', self.text,
                     '--source', 'Separate', other, '--require-full', tool='reading_audit')
        damaged = audit.load(merged)
        damaged['sources']['Separate']['shared_text_reason'] = 'Altered reason'
        with self.assertRaisesRegex(ValueError, 'invalid or incomplete reading receipt'):
            audit.summarize(damaged)
        for bad in ('', ' \ufeff', 'line\nbreak', 'a\x00b'):
            with self.assertRaisesRegex(ValueError, 'shared-text-reason'):
                plan('Extra', b'text', 10, shared_text_reason=bad)
            damaged['sources']['Separate']['shared_text_reason'] = bad
            with self.assertRaisesRegex(ValueError, 'shared-text-reason'):
                audit.summarize(damaged)

    def test_only_exact_observed_output_followed_by_a_note_counts(self):
        self.init()
        pending = self.log.read_bytes()
        body = self.next()
        self.assertLess(len(body), 25000)
        self.assertLessEqual(max(map(len, body.decode().splitlines())), 1000)
        self.assertEqual(self.report()['coverage_fraction'], 0)
        cut = len(body) // 2
        for bad in (body[:cut] + body[cut+33:], body[:cut] + b' ... tokens truncated ... ' + body[cut:],
                    body[:cut], body[4:], body.replace(b'abc', b'bad', 1), b'', body + body):
            self.accept(bad, ok=False)
            self.assertEqual(self.log.read_bytes(), pending)
        self.next('--received', '-', '--note', '  ', '--seen', self.cues(body), stdin=body, ok=False)
        self.next('--received', '-', '--note', 'Full cache but clipped display', stdin=body, ok=False)
        self.next('--received', '-', '--note', 'Missing cue', '--seen', self.cues(body)[2:], stdin=body, ok=False)
        self.assertEqual(self.log.read_bytes(), pending)
        smaller = self.next('--take', 1)
        second = self.accept(smaller, '--take', 1)
        self.assertEqual(self.report()['unique_lines'], 1)
        self.assertGreater(self.report()['confirmed_bytes'], 0)
        self.assertLess(self.report()['coverage_fraction'], 1)
        self.assertEqual(self.next('--take', 1), second)
        self.accept(smaller, ok=False)
        self.run_cli(self.log, '--require-full', tool='reading_audit', ok=False)
        while second:
            second = self.accept(second)
        self.assertEqual(self.report()['confirmed_bytes'], self.text.stat().st_size)
        self.assertEqual(self.report()['unique_lines'], 3)
        self.assertEqual(self.report()['status'], 'full')
        self.run_cli(self.log, '--require-full', tool='reading_audit')

    def test_context_spans_confirmed_neighbors_without_changing_coverage(self):
        self.init()
        self.accept(self.next('--take', 1), '--stop')
        self.accept(self.next('--at', 3, '--take', 1), '--stop')
        before = self.log.read_bytes()
        args = ('context', self.log, self.text, '--at')
        view = self.run_cli(*args, 1, '--take', 3)
        self.assertTrue(view.startswith(b'CONTEXT 1-3 '))
        self.assertIn(b'preface', view)
        self.assertIn(b'[3 | lines ', view)
        self.assertNotIn(b'[4 | lines ', view)
        self.assertNotIn(b'[seen ', view)
        self.accept(view, ok=False, error='missing window header')
        self.next('--at', 1, ok=False, error='already read')
        self.assertTrue(self.next().startswith(b'BEGIN 2-2 '))
        for extra in ((0,), (999,), (1, '--take', 7), (1, '--received', '-')):
            self.run_cli(*args, *extra, ok=False)
        self.text.write_bytes(b'new source')
        self.run_cli(*args, 1, ok=False, error='changed source')
        self.assertEqual(before, self.log.read_bytes())

    def test_middle_gap_does_not_disappear_between_first_and_last(self):
        self.init()
        head = self.next('--take', 1)
        self.accept(head, '--stop')
        tail = self.next('--at', 3)
        self.accept(tail, '--stop')
        while self.report()['missing_blocks'][-1][-1] > 2:
            self.accept(self.next('--at', self.report()['missing_blocks'][-1][0]), '--stop')
        self.assertEqual(self.report()['missing_blocks'], [[2, 2]])
        self.assertEqual(self.report()['unique_lines'], 2)
        self.assertEqual(self.accept(self.next()), b'')
        data = json.loads(self.log.read_text())
        self.assertEqual(audit.summarize(data)['Book']['status'], 'full')
        for change in ({'truncated': True}, {'first': 2}, {'receipt': 'a'*64}, {'seen': 'de'}, {'note': ''}):
            bad = copy.deepcopy(data)
            bad['reads'][0].update(change)
            with self.assertRaises(ValueError):
                audit.summarize(bad)
        data['reads'].append(data['reads'][0])
        with self.assertRaises(ValueError):
            audit.summarize(data)

    def test_reader_notes_keep_source_order_gaps_and_whole_spans(self):
        self.init()
        self.accept(self.next('--at', 4, '--take', 2), '--stop')
        self.accept(self.next('--take', 2), '--stop')
        original = self.log.read_bytes()
        def view(*args, ok=True):
            return self.run_cli(self.log, *args, ok=ok, tool='reading_audit')
        page = json.loads(view('--notes', 'Book'))
        self.assertEqual(page['status'], 'partial')
        self.assertEqual([s['blocks'] for s in page['spans'][:3]], [[1, 2], [3, 3], [4, 5]])
        self.assertTrue(page['spans'][1]['missing'])
        self.assertEqual(page['spans'][0]['lines'], [1, 2])
        self.assertEqual(json.loads(view('--notes', 'Book', '--at', '5'))['spans'], page['spans'][2:])
        self.assertIsNone(page['next_block'])
        self.assertNotIn('receipt', str(page))
        self.assertNotIn('seen', str(page))
        for invalid in (('--notes', 'bad'), ('--at', 1), ('--notes', 'Book', '--at', 0),
                        ('--notes', 'Book', '--out', self.log), ('--notes', 'Book', '--require-full')):
            view(*invalid, ok=False)
        self.assertEqual(original, self.log.read_bytes())

    def test_note_paging_does_not_skip_an_objection_or_change_a_receipt(self):
        self.init()
        first = self.next('--take', 1)
        long_note = 'Long qualification. ' * 300
        self.next('--received', '-', '--note', long_note, '--seen', self.cues(first),
                  '--stop', stdin=first)
        self.accept(self.next('--take', 1), '--stop')
        def page(*args, ok=True):
            return self.run_cli(self.log, '--notes', 'Book', *args, tool='reading_audit', ok=ok)
        result = json.loads(page())
        self.assertEqual(result['spans'][0]['note'], long_note)
        self.assertEqual(result['next_block'], 2)
        self.assertEqual(json.loads(page('--at', 2))['spans'][0]['blocks'], [2, 2])
        data = json.loads(self.log.read_bytes())
        data['reads'][1]['note'] = 'Different conclusion'
        self.log.write_text(json.dumps(data))
        page(ok=False)

    def test_source_identity_and_partial_ledger_cannot_be_bypassed(self):
        self.init()
        first = self.next()
        self.run_cli('init', self.log, self.text, '--title', 'Book', '--budget', 100, ok=False)
        before = self.log.read_bytes()
        self.text.write_bytes(self.text.read_bytes().replace(b'abc', b'xyz', 1))
        self.accept(first, ok=False)
        self.assertEqual(self.log.read_bytes(), before)
        self.run_cli('merge', self.log, self.log, '--out', self.dir/'all.json', ok=False)
        self.assertFalse((self.dir/'all.json').exists())

    def test_join_parallel_books_preserves_gaps_and_originals(self):
        self.init()
        another = self.dir / 'other.json'
        short = self.dir / 'short'
        short.write_bytes(b'one\r\ntwo\n')
        self.run_cli('init', another, short, '--title', 'B', '--budget', 1)
        frozen = self.dir / 'plan.json'
        self.run_cli('merge', self.log, another, '--out', frozen)
        wire = self.run_cli('next', another, short)
        self.run_cli('next', another, short, '--received', '-', '--seen', self.cues(wire),
                     '--note', 'Revises first answer', stdin=wire)
        out = self.dir / 'all.json'
        self.run_cli('merge', self.log, another, '--out', out)
        reports = audit.summarize(json.loads(out.read_text()))
        self.assertEqual(reports['B']['unique_lines'], 2)
        self.assertEqual(reports['Book']['status'], 'unread')
        self.assertEqual(reports['B']['status'], 'full')
        self.assertNotIn('one\\r', out.read_text())
        self.assertNotIn(str(self.dir), out.read_text())
        self.run_cli(another, '--against', out, '--require-full', tool='reading_audit', ok=False)
        self.run_cli(out, '--against', out, tool='reading_audit', ok=False)
        self.run_cli(out, '--against', frozen, tool='reading_audit')
        one = self.run_cli(out, '--notes', 'B', tool='reading_audit')
        self.assertEqual(json.loads(one)['spans'][0]['note'], 'Revises first answer')
        self.run_cli(out, '--notes', 'B', '--require-full', tool='reading_audit', ok=False)
        self.run_cli(another, '--against', frozen, tool='reading_audit', ok=False)
        self.run_cli(out, '--source', 'B', short, tool='reading_audit', ok=False)
        self.run_cli(out, '--source', 'B', short, '--source', 'Book', self.text, tool='reading_audit')
        self.run_cli(another, '--source', 'B', short, '--out', short, tool='reading_audit', ok=False)
        self.run_cli(another, '--source', 'B', short, '--require-full', tool='reading_audit')
        short.write_bytes(b'one\\r\\nsix\\n')
        self.run_cli(another, '--source', 'B', short, '--require-full', tool='reading_audit', ok=False)

    def test_overlapping_worker_and_abandoned_lock(self):
        from read_window import _writer
        self.init()
        first = self.next()
        with _writer(self.log):
            self.accept(first, ok=False)
        self.assertEqual(self.report()['confirmed_bytes'], 0)
        # An abandoned inode must not block a new writer.
        self.accept(first, '--stop')
        self.assertGreater(self.report()['confirmed_bytes'], 0)

    def test_oversized_or_contradictory_preview_spans_are_not_silently_shortened(self):
        for script in ('clean_slice', 'probe_structure'):
            self.run_cli(self.text, '--source', '', tool=script, ok=False, error='nonempty')
            for args in (('--range', '2,20'), ('--range', '0,1'), ('--range', '3,2'),
                         ('--range', '1,1', '--source', 'ignored')):
                self.run_cli(self.text, *args, tool=script, ok=False)
            meta = {'sources': [{'filename':'sample', 'start_line':1, 'end_line':20}]}
            (self.dir/'metadata.json').write_text(json.dumps(meta))
            self.run_cli(self.text, '--source', 'sample', tool=script, ok=False)
        data = self.run_cli(self.text, '--range', '1,2', '--json', tool='clean_slice')
        self.assertEqual(json.loads(data)['status'], 'preview')

    def test_cleaning_never_replaces_the_input_or_source_inventory(self):
        original = self.text.read_bytes()
        alias = self.dir / 'copy'
        alias.hardlink_to(self.text)
        link = self.dir / 'link'
        link.symlink_to(self.text)
        metadata = self.dir / 'metadata.json'
        metadata.write_text('{"sources":[]}')
        for output in (self.text, alias, link, metadata):
            with self.subTest(output=output):
                self.run_cli(self.text, '--range', '1,1', '--out', output, tool='clean_slice',
                             ok=False, error='overwrite')
                self.assertEqual(self.text.read_bytes(), original)
                self.assertEqual(metadata.read_text(), '{"sources":[]}')
        preview = self.dir / 'preview'
        self.run_cli(self.text, '--range', '1,1', '--out', preview, tool='clean_slice')
        self.assertEqual(preview.read_text().strip(), 'preface')

    def test_strict_ledger_fields_and_swapped_receipts(self):
        self.init()
        wire = self.next()
        initial = self.log.read_bytes()
        self.accept(wire+wire, ok=False)
        self.assertEqual(initial, self.log.read_bytes())
        self.accept(wire, '--stop')
        d = json.loads(self.log.read_text())
        with self.assertRaises(ValueError):
            audit.require_full(audit.summarize(d), ['Other'])
        for key, value in (('end', 0), ('end_line', 400000), ('wire', '0'*64)):
            damaged = copy.deepcopy(d)
            damaged['sources']['Book']['blocks'][0][key] = value
            with self.assertRaises(ValueError):
                audit.summarize(damaged)
        self.log.write_text('{"version":2, "version":2, "sources":{}, "reads":[]}')
        self.run_cli(self.log, tool='reading_audit', ok=False)
