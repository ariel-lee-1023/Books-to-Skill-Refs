#!/usr/bin/env python3
"""Recompute reading coverage from observed windows and explicit reader notes.

Legacy line spans retain their historical cost and range statistics. They cannot
verify delivery. Version 2 uses a contiguous partition of the original UTF-8 bytes.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re


def _unique(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError(f'duplicate reading ledger key {k!r}')
        obj[k] = v
    return obj


def load(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError('expected a local regular reading-ledger.json or worker ledger')
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=_unique)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def check_text(raw):
    """Inspect the decoded input without normalizing the frozen bytes."""
    text = raw.decode('utf-8')
    if '\x00' in text:
        raise ValueError('NUL in source text. Check the extraction and UTF-8 encoding.')
    if not text.replace('\ufeff', '').strip():
        raise ValueError('empty source text after excluding whitespace and byte order marks')


def check_title(title):
    # Keep the standalone reader aligned with question_map._label and DIVIDER.
    if (not isinstance(title, str) or not title.strip() or title != title.strip()
            or len(title.splitlines()) != 1 or ' · ' in title):
        raise ValueError('use the exact single-line work title without the " · " locator divider')


def check_reason(reason):
    if (not isinstance(reason, str) or not reason.replace('\ufeff', '').strip()
            or reason.splitlines() != [reason] or '\x00' in reason):
        raise ValueError('--shared-text-reason needs a nonempty single line')


def witness(title, source, first, last):
    """Short display cues for the reader. No cue can substitute for the byte check."""
    return digest(json.dumps([title, source['sha256'], first, last]).encode())[:6]


def receipt(title, source, first, last, note):
    """Bind a reader disposition to the exact ordered frames checked at ingestion."""
    fields = [title, source['sha256'], source['bytes'], source['lines'],
              first, last, note, witness(title, source, first, last), source['blocks'][first-1:last]]
    if 'shared_text_reason' in source:
        fields.append(source['shared_text_reason'])
    return digest(json.dumps(fields, sort_keys=True, separators=(',', ':')).encode())


def _positive(n):
    return type(n) is int and n > 0


def _hash(value):
    return isinstance(value, str) and re.fullmatch('[0-9a-f]{64}', value)


def _check_source(source):
    if 'shared_text_reason' in source:
        check_reason(source['shared_text_reason'])
    if (set(source) - {'shared_text_reason'} != {'bytes', 'lines', 'sha256', 'output_budget', 'blocks'}
            or not _hash(source['sha256']) or not _positive(source['bytes'])
            or not isinstance(source['blocks'], list) or not source['blocks']):
        raise ValueError('invalid reading source or missing block plan')
    offset = line = 0
    for b in source['blocks']:
        if (not isinstance(b, dict) or set(b) != {'end', 'start_line', 'end_line', 'tokens', 'wire'}
                or not _hash(b['wire'])
                or not all(_positive(b[k]) for k in ('end', 'start_line', 'end_line', 'tokens'))
                or not offset < b['end'] <= offset + 4096
                or not line <= b['start_line'] <= line + 1
                or not b['start_line'] <= b['end_line'] < b['start_line'] + b['end'] - offset):
            raise ValueError('invalid reading block boundaries or digest')
        offset, line = b['end'], b['end_line']
    if offset != source['bytes'] or line != source['lines']:
        raise ValueError('block plan does not cover the declared source')


def _coverage(source, seen):
    blocks = source['blocks']
    missing, lines = [], 0
    offset = confirmed = tokens = unavailable = 0
    for i, b in enumerate(blocks, 1):
        if i in seen:
            confirmed += b['end'] - offset
            tokens += b['tokens']
        else:
            if missing and missing[-1][1] == i - 1:
                missing[-1][1] = i
            else:
                missing.append([i, i])
            # Any missing piece makes that entire physical line incomplete.
            unavailable += b['end_line'] - max(lines, b['start_line']-1)
            lines = b['end_line']
        offset = b['end']
    return {'status': 'full' if not missing else 'partial' if seen else 'unread',
            'confirmed_bytes': confirmed, 'total_bytes': offset,
            'coverage_fraction': confirmed / offset, 'missing_blocks': missing,
            'missing_bytes': [[blocks[a-2]['end'] if a > 1 else 0, blocks[z-1]['end']]
                              for a, z in missing],
            'unique_lines': source['lines'] - unavailable,
            'input_tokens': tokens, 'budget_alert': tokens > 4 * source['output_budget']}


def summarize(data):
    if (not isinstance(data, dict) or not isinstance(data.get('sources'), dict)
            or not data['sources'] or not isinstance(data.get('reads'), list)):
        raise ValueError('expected sources and reads in the reading ledger')
    for name, source in data['sources'].items():
        if (not isinstance(name, str) or not name.strip() or not isinstance(source, dict)
                or not all(_positive(source.get(k)) for k in ('lines', 'output_budget'))):
            raise ValueError('expected a source name, line count and positive output budget')
    if any(not isinstance(e, dict) or not isinstance(e.get('source'), str)
           or e['source'] not in data['sources'] for e in data['reads']):
        raise ValueError('invalid event or unknown reading source')
    if 'version' not in data or (type(data['version']) is int and data['version'] == 1):
        return _legacy(data)
    if (type(data['version']) is not int or data['version'] != 2
            or set(data) != {'version', 'sources', 'reads'}):
        raise ValueError('unsupported reading ledger format')
    seen = {}
    titles = {}
    originals = {}
    for name, source in data['sources'].items():
        check_title(name)
        key = name.casefold()
        if key in titles:
            raise ValueError(f'duplicate or ambiguous short titles {titles[key]!r} and {name!r}')
        titles[key] = name
        _check_source(source)
        # At most one unannotated work per text, independent of merge order.
        if 'shared_text_reason' not in source:
            fingerprint = source['sha256']
            if fingerprint in originals:
                raise ValueError(f'{originals[fingerprint]!r} and {name!r} have identical frozen text. '
                                 'Check both files or use init --shared-text-reason for each additional copy.')
            originals[fingerprint] = name
        seen[name] = set()
    for event in data['reads']:
        name = event['source']
        src = data['sources'][name]
        first, last, note = (event.get(k) for k in ('first', 'last', 'note'))
        if (set(event) != {'source', 'first', 'last', 'receipt', 'note', 'seen'}
                or not _positive(first) or not _positive(last)
                or not first <= last <= len(src['blocks']) or last - first >= 6
                or not isinstance(note, str) or not note.strip()
                or event['seen'] != witness(name, src, first, last)
                or event['receipt'] != receipt(name, src, first, last, note)):
            raise ValueError(f'{name}: invalid or incomplete reading receipt')
        indices = range(first, last + 1)
        if not seen[name].isdisjoint(indices):
            raise ValueError(f'{name}: duplicate receipt or overlapping blocks')
        seen[name].update(indices)
    return {n: _coverage(s, seen[n]) for n, s in data['sources'].items()}


def _legacy(data):
    reports = {}
    for name in data['sources']:
        reports[name] = {'unique_lines': 0, 'repeated_lines': 0, 'input_tokens': 0, 'unresolved': [], 'ranges': []}
    for event in data['reads']:
        name = event['source']
        missing = {'start', 'end', 'tokens'} - event.keys()
        if missing:
            raise ValueError(f'{name}: legacy reading event missing {", ".join(sorted(missing))}')
        start, end, tokens = event['start'], event['end'], event['tokens']
        if any(type(x) is not int for x in (start, end, tokens)) or not 1 <= start <= end <= data['sources'][name]['lines'] or tokens < 0:
            raise ValueError('invalid reading span or token count')
        r = reports[name]
        if (not tokens or event.get('status', 'read') != 'read' or 'visible_ranges' in event
                or any(event.get(flag) for flag in ('truncated', 'clipped', 'failed'))
                or event.get('complete') is False or event.get('success') is False):
            continue
        overlap = sum(max(0, min(end, b) - max(start, a) + 1) for a, b in r['ranges'])
        if not event.get('reason') or ((overlap or event['reason'] == 'verification') and not event.get('question')):
            raise ValueError('record a reason for every read and an unresolved question for rereading/verification')
        if event.get('question'):
            question = event['question']
            if event.get('resolution'):
                r['unresolved'] = [q for q in r['unresolved'] if q != question]
            elif question not in r['unresolved']:
                r['unresolved'].append(question)
        r['input_tokens'] += tokens
        r['unique_lines'] += end - start + 1 - overlap
        r['repeated_lines'] += overlap
        merged = []
        for a, b in sorted(r['ranges'] + [[start, end]]):
            if merged and a <= merged[-1][1] + 1:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        r['ranges'] = merged
    for name, r in reports.items():
        source = data['sources'][name]
        r['status'] = 'legacy-unverified'
        r['coverage_fraction'] = None
        r['declared_fraction'] = r['unique_lines'] / source['lines']
        r['budget_alert'] = r['input_tokens'] > 4 * source['output_budget']
        del r['ranges']
    return reports


def require_full(reports, titles):
    for title in titles:
        row = reports.get(title)
        if not row or row['status'] != 'full':
            detail = f"missing blocks {row['missing_blocks'][:4]}" if row and 'missing_blocks' in row else 'unverified'
            raise ValueError(f'{title}: full scope requires complete reading receipts ({detail})')


def verify_sources(data, pairs):
    """Check the current work files from explicit user paths, never paths in the ledger."""
    if data.get('version') != 2 or len(pairs) != len(data['sources']) or (
            {name for name, _ in pairs} != set(data['sources'])):
        raise ValueError('supply each frozen work once with --source TITLE PATH')
    for title, path in pairs:
        raw = Path(path).read_bytes()
        src = data['sources'][title]
        if len(raw) != src['bytes'] or digest(raw) != src['sha256']:
            raise ValueError(f'{title}: current work differs from the recorded edition')
        check_text(raw)


def note_page(data, report, title, at=1):
    """Revisit intact notes in source order, including gaps after interrupted reads."""
    if data.get('version') != 2 or title not in report:
        raise ValueError('--notes needs an exact work title in a version 2 ledger')
    blocks = data['sources'][title]['blocks']
    if not 1 <= at <= len(blocks):
        raise ValueError(f'--at must be a block in 1..{len(blocks)}')
    spans = [(e['first'], e['last'], e['note']) for e in data['reads']
             if e['source'] == title and e['last'] >= at]
    spans.extend((a, b, None) for a, b in report[title]['missing_blocks'] if b >= at)
    rows = []
    size = 0
    for first, last, note in sorted(spans):
        # Never truncate a note or hide a gap to fit a page. A single long note
        # may need a larger host allowance. The cursor points to the next span.
        if rows and (len(rows) >= 20 or size + len(note or '') > 4800):
            break
        row = {'blocks': [first, last],
               'lines': [blocks[first-1]['start_line'], blocks[last-1]['end_line']]}
        if note is None:
            row['missing'] = True
        else:
            row['note'] = note
        rows.append(row)
        size += len(note or '')
    end = rows[-1]['blocks'][1]
    return {'title': title, 'status': report[title]['status'], 'spans': rows,
            'next_block': end + 1 if end < len(blocks) else None}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('ledger', type=Path)
    ap.add_argument('--out', type=Path)
    ap.add_argument('--against', type=Path, help='match the entire frozen v2 work plan, including omitted works')
    ap.add_argument('--source', nargs=2, action='append', metavar=('TITLE', 'PATH'),
                    help='check current source bytes, once per work')
    ap.add_argument('--require-full', action='store_true', help='fail on any gap or legacy record')
    ap.add_argument('--notes', metavar='TITLE', help='show a page of reader notes and gaps for one v2 work')
    ap.add_argument('--at', type=int, metavar='BLOCK', help='begin with the span containing this block')
    args = ap.parse_args()
    try:
        current = load(args.ledger)
        report = summarize(current)
        if args.against:
            planned = load(args.against)
            summarize(planned)
            if (args.against.samefile(args.ledger) or planned['reads'] or
                    planned.get('version') != 2 or current.get('version') != 2 or
                    current['sources'] != planned['sources']):
                raise ValueError('expected a separate unread plan matching the work inventory, edition and blocks')
        if args.source:
            verify_sources(current, args.source)
        if args.at is not None and args.notes is None:
            raise ValueError('--at requires --notes TITLE')
        if args.notes is not None:
            if args.out:
                raise ValueError('--notes is a read-only view, omit --out')
            page = note_page(current, report, args.notes, args.at if args.at is not None else 1)
            output = json.dumps(page, ensure_ascii=False, indent=2)
        else:
            output = json.dumps(report, indent=2, ensure_ascii=False)
        if args.out:
            if (args.out.is_symlink() or any(p and (args.out.resolve() == p.resolve()
                    or (args.out.exists() and args.out.samefile(p))) for p in (args.ledger, args.against,
                    *(Path(f) for _, f in args.source or [])))):
                raise ValueError('refusing to overwrite an input or a symlink')
            args.out.write_text(output + '\n', encoding='utf-8')
        print(output)
        if args.require_full:
            require_full(report, report)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        ap.error(str(exc))


if __name__ == '__main__':
    main()
