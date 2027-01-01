#!/usr/bin/env python3
"""Read one frozen UTF-8 work through a host that may clip its output.

init prepares a text-free ledger. next emits the earliest unconfirmed blocks.
Only a later call with the actual returned bytes AND the reader's disposition
can commit them. Keep one ledger per work, then merge outside the runtime.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager, nullcontext
import json
import os
from pathlib import Path
import re
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bookrefs.tokens import estimate_tokens  # noqa: E402
from reading_audit import (check_reason, check_text, check_title, digest, load,  # noqa: E402
                           receipt, summarize, witness)


def _body(raw):
    """Wrap only the displayed copy. Line and byte positions refer to the original."""
    return re.sub(r'([^\n]{800})(?=[^\n])', r'\1\n', raw.decode('utf-8')).encode()


def plan(title, raw, budget, size=4096, *, shared_text_reason=None):
    check_title(title)
    check_text(raw)
    if shared_text_reason is not None:
        check_reason(shared_text_reason)
    if not 64 <= size <= 4096:
        raise ValueError('expected block size 64..4096')
    blocks = []
    start, line = 0, 1
    while start < len(raw):
        end = min(start + size, len(raw))
        if end < len(raw):
            # Prefer a paragraph boundary. Never cut a UTF-8 code point.
            lf = raw.rfind(b'\n', start + size // 2, end)
            if lf >= 0:
                end = lf + 1
            while raw[end] & 0xc0 == 0x80:
                end -= 1
        part = raw[start:end]
        next_line = line + part.count(b'\n')
        blocks.append(dict(end=end, start_line=line, end_line=next_line-int(part.endswith(b'\n')),
                           tokens=max(1, estimate_tokens(part.decode('utf-8'))), wire=digest(_body(part))))
        start, line = end, next_line
    src = dict(lines=blocks[-1]['end_line'], bytes=len(raw), output_budget=budget,
               sha256=digest(raw), blocks=blocks)
    if shared_text_reason is not None:
        src['shared_text_reason'] = shared_text_reason
    return {'version': 2, 'sources': {title: src}, 'reads': []}


def render(title, src, raw, first, last, *, context=False):
    blocks = src['blocks']
    if not 1 <= first <= last <= len(blocks) or last - first >= 6:
        raise ValueError('invalid reading window')
    start = blocks[first-2]['end'] if first > 1 else 0
    stop = blocks[last-1]['end']
    span = f"{first}-{last} {digest(title.encode())[:16]} {src['sha256']} bytes {start}:{stop}"
    chunks = []
    for number in range(first, last+1):
        b = blocks[number-1]
        body = _body(raw[start:b['end']])
        if digest(body) != b['wire']:
            raise ValueError('source block no longer matches the plan')
        chunks.append(f"[{number} | lines {b['start_line']}-{b['end_line']}]\n".encode())
        chunks.extend((body, b'\n'))
        start = b['end']
    if context:
        # A look back can cross a gap but can never serve as a receipt.
        return f'CONTEXT {span}\n'.encode() + b''.join(chunks) + f'END CONTEXT {span}\n'.encode()
    # The command can return intact while the surrounding chat clips its middle.
    # Spread three cues through the displayed copy, preferring nearby line breaks.
    payload = b''.join(chunks).decode()
    code = witness(title, src, first, last)
    original_length = len(payload)
    for i in (3, 2, 1):
        at = original_length * i // 4
        radius = min(160, original_length // 12)
        for separator in ('\n', ' '):
            near = [p for p in (payload.rfind(separator, at-radius, at),
                                payload.find(separator, at, at+radius)) if p >= 0]
            if near:
                at = min(near, key=lambda p: abs(at-p)) + 1
                break
        payload = payload[:at] + f'\n[seen {i}={code[i*2-2:i*2]}]\n' + payload[at:]
    payload = payload.encode()
    return f'BEGIN {span} size {len(payload)}\n'.encode() + payload + f'END {span}\n'.encode()


def confirm(data, raw, returned, note, seen):
    """Never infer receipt from stdout, an exit status, or a source-file hash."""
    if len(data['sources']) != 1 or not note.strip():
        raise ValueError('supply a reader finding or specific omission reason for one work')
    title, src = next(iter(data['sources'].items()))
    bounds = re.match(rb'BEGIN ([0-9]+)-([0-9]+) ', returned)
    if not bounds or digest(raw) != src['sha256']:
        raise ValueError('missing window header or changed source')
    a, b = map(int, bounds.groups())
    if returned != render(title, src, raw, a, b):
        raise ValueError('returned window is clipped or altered; retry without --received and lower --take')
    if seen != witness(title, src, a, b):
        raise ValueError('missing or wrong display cues; reopen the pending window')
    event = dict(source=title, first=a, last=b, note=note, seen=seen,
                 receipt=receipt(title, src, a, b, note))
    checked = {**data, 'reads': data['reads'] + [event]}
    summarize(checked)
    return checked


@contextmanager
def _writer(path):
    """Serialize the short read-modify-replace operation, never a reading session."""
    # Stable inode, released by the OS even if a worker dies mid-write.
    lock = path.with_name('.' + path.name + '.lock')
    if lock.is_symlink():
        raise ValueError('refusing a symlinked ledger lock')
    fd = os.open(lock, os.O_RDWR | os.O_CREAT | getattr(os, 'O_NOFOLLOW', 0), 0o600)
    with os.fdopen(fd, 'r+b') as f:
        if os.name == 'nt':
            import msvcrt
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def save(path, data, *, create):
    summarize(data)
    if path.is_symlink() or (create and path.exists()):
        raise ValueError(f'refusing to replace {path.name}')
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
            f.write('\n')
            f.flush()
            os.fsync(f.fileno())
            f.close()
            if create:
                os.link(tmp, path)
            else:
                os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


def merge(paths):
    data = {'version': 2, 'sources': {}, 'reads': []}
    for path in paths:
        part = load(path)
        summarize(part)
        if part.get('version') != 2 or data['sources'].keys() & part['sources'].keys():
            raise ValueError('need distinct version 2 worker ledgers, one writer per work')
        data['sources'].update(part['sources'])
        data['reads'].extend(part['reads'])
    summarize(data)
    return data


def checked_work(path, raw):
    data = load(path)
    reports = summarize(data)
    if data.get('version') != 2 or len(reports) != 1:
        raise ValueError('use a single version 2 work ledger')
    title, src = next(iter(data['sources'].items()))
    if digest(raw) != src['sha256'] or len(raw) != src['bytes']:
        raise ValueError('changed source; start a new ledger for this version')
    # Workers initialized before text validation may contain embedded NUL.
    check_text(raw)
    return data, reports, title, src


def advance(args):
    if len({x is None for x in (args.received, args.note, args.seen)}) != 1:
        raise ValueError('use --received, --seen and --note together after reading')
    returned = None
    if args.received is not None:
        returned = sys.stdin.buffer.read(32769) if args.received == '-' else Path(args.received).read_bytes()
    raw = args.source.read_bytes()
    with _writer(args.ledger) if returned is not None else nullcontext():
        data, reports, title, src = checked_work(args.ledger, raw)
        if returned is not None:
            data = confirm(data, raw, returned, args.note, args.seen)
            reports = summarize(data)
        gaps = reports[title]['missing_blocks']
        output = b''
        if not args.stop and (gaps or args.at is not None):
            first = args.at if args.at is not None else gaps[0][0]
            end = next((z for a, z in gaps if a <= first <= z), None)
            if end is None:
                raise ValueError('requested block already read or outside source')
            output = render(title, src, raw, first, min(end, first+args.take-1))
        if returned is not None:
            save(args.ledger, data, create=False)
    sys.stdout.buffer.write(output)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest='action', required=True)
    init = commands.add_parser('init', help='prepare a work without recording any reading')
    init.add_argument('ledger', type=Path)
    init.add_argument('source', type=Path)
    init.add_argument('--title', required=True)
    init.add_argument('--budget', type=int, required=True)
    init.add_argument('--block-bytes', type=int, default=4096)
    init.add_argument('--shared-text-reason',
                      help='explain an intentional additional copy of identical text on one line')
    read = commands.add_parser('next', help='optionally acknowledge the last return, then show the first gap')
    read.add_argument('ledger', type=Path)
    read.add_argument('source', type=Path)
    read.add_argument('--take', type=int, choices=range(1, 7), default=4)
    read.add_argument('--at', type=int, help='start at a particular unconfirmed block (1-based)')
    read.add_argument('--received', help='exact post-host stdout returned to the reader (file or - for stdin)')
    read.add_argument('--seen', help='the three displayed pairs in order, supplied by the reader')
    read.add_argument('--note', help='finding with locator, or what the passage contains and why omitted')
    read.add_argument('--stop', action='store_true', help='do not print a new window')
    context = commands.add_parser('context', help='revisit adjacent blocks without recording a read')
    context.add_argument('ledger', type=Path)
    context.add_argument('source', type=Path)
    context.add_argument('--at', type=int, required=True, help='first block, including confirmed blocks (1-based)')
    context.add_argument('--take', type=int, choices=range(1, 7), default=3)
    combine = commands.add_parser('merge', help='combine independent work ledgers into a new file')
    combine.add_argument('ledgers', nargs='+', type=Path)
    combine.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    try:
        if args.action == 'init':
            data = plan(args.title, args.source.read_bytes(), args.budget, args.block_bytes,
                        shared_text_reason=args.shared_text_reason)
            save(args.ledger, data, create=True)
        elif args.action == 'context':
            raw = args.source.read_bytes()
            _, _, title, src = checked_work(args.ledger, raw)
            last = min(len(src['blocks']), args.at + args.take - 1)
            sys.stdout.buffer.write(render(title, src, raw, args.at, last, context=True))
        elif args.action == 'merge':
            save(args.out, merge(args.ledgers), create=True)
        else:
            advance(args)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        p.error(str(exc))


if __name__ == '__main__':
    main()
