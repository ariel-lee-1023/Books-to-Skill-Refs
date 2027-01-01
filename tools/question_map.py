"""Check declared reading and runtime attribution offline, without a source parser.

This small standard-library module ships with each independent tool. Its inputs
are the canonical runtime files selected by the host validator, never paths
discovered by following user-supplied ledger entries.
"""
from __future__ import annotations

import json
from pathlib import Path
import posixpath
import re
from urllib.parse import unquote

MARKER = '<!-- question-map: 1 -->'
DIVIDER = ' · '
HEADING = re.compile(r'^ {0,3}#{1,6}[ \t]+(.+)$')
LINK = re.compile(r'(?<![!\\])\[(?!\s*\])[^]\n]+(?:\n(?![ \t]*\n)[^]\n]*)*\]\(([^)\n]+)\)')
INLINE_CODE = re.compile(r'(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)', re.S)
REVIEW = re.compile(r'^<!-- review: (ordinary|complex|long) -->[ \t]*$', re.M)


def review_point(text):
    """Return the suggested point for a human review, never a cut-off."""
    header = re.split(r'^ {0,3}#{2,6}[ \t]+', routing_prose(text), maxsplit=1, flags=re.M)[0]
    tag = REVIEW.search(header)
    return {'ordinary': 5000, 'complex': 8000, 'long': 10000}[tag[1] if tag else 'ordinary']


def format_counts(report):
    if report['mode'] == 'legacy':
        return (f"Legacy modules {report['modules']} (file count proxy). "
                "Works inspected and contributing unknown. No question map verified.")
    label = 'fixed depth files' if report['mode'] == 'fixed' else 'question modules'
    scope = 'full' if report['mode'] == 'fixed' else 'declared full'
    return (f"Works inspected {report['inspected']} ({scope} {report['full']}, partial {report['partial']})"
            f" | contributing {report['contributing']} | {label} {report['modules']}. "
            "Structural trace only. Meaning, speaker and reading accuracy require editorial review.")


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'duplicate key {key!r} in question map')
        result[key] = value
    return result


def _label(value, where):
    if (not isinstance(value, str) or not value.strip() or value.strip() != value
            or '\n' in value or '\r' in value):
        raise ValueError(f'{where} needs a nonempty single-line label')
    return value


def _list(value, where):
    if not isinstance(value, list) or not value:
        raise ValueError(f'{where} needs a nonempty list')
    return value


def _read_map(path, version=1):
    doc = json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=_unique)
    if (not isinstance(doc, dict) or set(doc) != {'version', 'works'}
            or type(doc['version']) is not int or doc['version'] != version):
        raise ValueError(f'question-map.json requires version {version} and works only')
    return _list(doc['works'], 'works')


def _inventory(skill_root, files):
    root = skill_root.resolve()
    result = {}
    for path in files:
        path = Path(path)
        name = path.absolute().relative_to(skill_root.absolute()).as_posix()
        if (not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(root)
                or '..' in Path(name).parts or name in result):
            raise ValueError(f'invalid or duplicate runtime file {name}')
        result[name] = path.read_text(encoding='utf-8')
    return result


def _traces(works, files):
    titles = set()
    contributors = set()
    full = 0
    expected = set()
    for work in works:
        if not isinstance(work, dict) or set(work) != {'title', 'scope', 'read', 'items'}:
            raise ValueError('each work needs title, scope, read and items')
        title = _label(work['title'], 'work title')
        if title.casefold() in titles or DIVIDER in title:
            raise ValueError(f'duplicate or ambiguous short title {title}')
        titles.add(title.casefold())
        if work['scope'] not in ('full', 'partial'):
            raise ValueError(f'{title} needs full or partial reading scope')
        full += work['scope'] == 'full'
        labels = [_label(x, title) for x in _list(work['read'], title + ' read')]
        if len(labels) != len(set(labels)) or any(DIVIDER in x for x in labels):
            raise ValueError(f'{title} has duplicate or ambiguous reading labels')
        for item in _list(work['items'], title + ' items'):
            if (not isinstance(item, dict) or set(item) -
                    {'locator', 'summary', 'role', 'cue', 'targets', 'reason'}):
                raise ValueError(f'{title} has an invalid item')
            loc = _label(item.get('locator'), title + ' locator')
            where = title + DIVIDER + loc
            if loc not in labels:
                raise ValueError(f'{where} is outside declared reading scope')
            _label(item.get('summary'), where + ' summary')
            role = item.get('role')
            if role not in ('support', 'dissent', 'revision', 'other speaker'):
                raise ValueError(f'{where} has an unknown role')
            if ('reason' in item) == ('targets' in item):
                raise ValueError(f'{where} needs either targets or an omission reason')
            if role == 'support' and 'cue' in item:
                raise ValueError(f'{where} uses a cue for plain support')
            if 'reason' in item:
                _label(item['reason'], where + ' omission reason')
                continue
            citation = where
            if role != 'support':
                cue = _label(item.get('cue'), where + ' role cue')
                if DIVIDER in cue:
                    raise ValueError(f'{where} needs an unambiguous cue')
                citation += DIVIDER + cue
            for value in _list(item['targets'], where + ' targets'):
                target = _label(value, where + ' target')
                name, _, heading = target.partition('#')
                if name not in files or not heading or files[name].count(heading) != 1:
                    raise ValueError(f'{where} needs one exact file and heading at {target}')
                expected.add((target, citation))
                contributors.add(title)
    return expected, full, len(contributors)


def _blank(match):
    """Mask Markdown without moving subsequent headings in the original text."""
    return re.sub(r'[^\n]', ' ', match[0])


def prose(markdown):
    """Ignore frontmatter and fenced examples, including examples in quotes."""
    markdown = re.sub(r'\A---[ \t]*\n.*?\n---[ \t]*\n', _blank, markdown, flags=re.S)
    in_fence, quote_depth, in_comment = '', 0, False
    lines = []
    for line in markdown.split('\n'):
        # A fence inside a comment cannot open a code block, or vice versa.
        if in_comment:
            end = line.find('-->')
            if end == -1:
                lines.append(' ' * len(line))
                continue
            line = ' ' * (end + 3) + line[end + 3:]
            in_comment = False
        prefix = re.match(r'(?:[ \t]*>[ \t]?)*', line)[0]
        depth = prefix.count('>')
        if depth < quote_depth:
            in_fence = ''
        content = line[len(prefix):]
        fence = re.match(r'^[ \t]*(`{3,}|~{3,})(.*)$', content)
        if in_fence:
            if depth == quote_depth and fence and fence[1].startswith(in_fence) and not fence[2].strip():
                in_fence = ''
        else:
            opening = fence or re.match(r'^[ \t]*(?:[-*+]|\d{1,9}[.)])[ \t]+(`{3,}|~{3,})(.*)$', content)
            if not opening or (opening[1][0] == '`' and '`' in opening[2]):
                # Keep complete inline comments for the profile and loading keys.
                visible = INLINE_CODE.sub(_blank, line)
                start = visible.rfind('<!--')
                if start > visible.rfind('-->'):
                    in_comment = True
                    line = line[:start] + ' ' * (len(line) - start)
                lines.append(line)
                continue
            in_fence, quote_depth = opening[1], depth
        lines.append(' ' * len(line))
    return '\n'.join(lines)


def routing_prose(markdown):
    """Remove examples before finding a section, retaining inline structural keys."""
    text = prose(markdown)
    # Indented code starts a block. Indentation under a list item can instead
    # introduce a nested list or a continuation, even after a blank line.
    result = []
    block_start = True
    list_indent = None
    quote_depth = 0
    for line in text.split('\n'):
        expanded = line.expandtabs(4)
        prefix = re.match(r'(?: {0,3}> ?)*', expanded)[0]
        if prefix.count('>') != quote_depth:
            block_start, list_indent = True, None
            quote_depth = prefix.count('>')
        expanded = expanded[len(prefix):]
        if not expanded.strip():
            block_start = True
            result.append(line)
            continue
        indent = len(expanded) - len(expanded.lstrip(' '))
        if list_indent is not None and indent < list_indent:
            list_indent = None
        if block_start and indent >= (list_indent or 0) + 4:
            result.append(' ' * len(line))
            continue
        if list_indent is None:
            marker = re.match(r' {0,3}(?:[-+*]|\d{1,9}[.)]) +', expanded)
            if marker:
                list_indent = marker.end()
        block_start = bool(HEADING.match(expanded.lstrip(' ')))
        result.append(line)
    return '\n'.join(result)


def _visible(markdown, *, links=False):
    # A code span may wrap within a paragraph. Keep code in heading labels
    # for the map, but mask it when finding navigation, even in headings.
    parts = re.split(r'(^ {0,3}#{1,6}[ \t]+.*$|\n[ \t]*\n)', routing_prose(markdown), flags=re.M)
    masked = ''.join(part if not links and HEADING.match(part) else INLINE_CODE.sub('…', part)
                     for part in parts)
    return re.sub(r'<!--.*?-->', '', masked)


def _heading_text(title):
    """Keep the visible label of a simple ATX heading, preserving case and spaces."""
    title = re.sub(r'[ \t]+#+[ \t]*$', '', title).strip()
    title = re.sub(r'\[([^]\n]+)\]\([^)\n]+\)', r'\1', title)
    return re.sub(r'([*]{1,3}|(?<!\w)_{1,3}|~~|\x60+)(?=\S)(.+?)(?<!\s)\1',
                  r'\2', title)


def _sections(text):
    """Each block belongs to its nearest preceding ATX heading, including H3."""
    title, body = '', []
    for line in text.splitlines():
        heading = HEADING.match(line)
        if heading:
            if title or body:
                yield title, '\n'.join(body)
            title, body = _heading_text(heading[1]), []
        else:
            body.append(line)
    yield title, '\n'.join(body)


def _citations(block):
    # A title can itself contain parenthesized edition information.
    stack = []
    for end, char in enumerate(block):
        if char in '(（':
            stack.append((end, False))
        elif stack and char == '·' and block[end-1:end+2] == DIVIDER:
            # Count only separators at this level, ignoring an enclosing aside.
            stack[-1] = (stack[-1][0], True)
        elif char in ')）' and stack:
            start, has_divider = stack.pop()
            if has_divider and (block[start], char) in [('(', ')'), ('（', '）')]:
                yield block[start + 1:end]


def has_prose(body):
    """Reject empty destinations and link directories posing as professional guidance."""
    text = re.sub(r'^#{1,6}[ \t].*$|^\*\*(?:Depth|Type|Format|Sections|Pages)\*\*:.*$',
                  '', body, flags=re.M)
    text = LINK.sub('', text.replace('![', '['))
    text = re.sub(r'^[ \t]*(?:\d{1,9}[.)]|\[Framing\]|\[User anchor\])[ \t]+', '', text, flags=re.M)
    if re.search(r'\w', re.split(r'[(（]', text, maxsplit=1)[0]):
        return True
    for citation in _citations(text):
        text = text.replace(citation, '')
    return bool(re.search(r'\w', text))


def _blocks(body):
    """A list, quotation or table may interrupt a paragraph without a blank line."""
    lines = []
    kind = None
    for line in body.splitlines():
        start = re.match(r'^ {0,3}(?:(?P<list>[-+*]|\d{1,9}[.)])[ \t]+|(?P<quote>>)|(?P<table>\|))', line)
        if not line.strip() or (start and kind != start.lastgroup):
            if lines:
                yield '\n'.join(lines).strip()
            lines, kind = [], None
        if line.strip():
            if start:
                kind = start.lastgroup
            lines.append(line)
    if lines:
        yield '\n'.join(lines).strip()


def _module_traces(name, sections, *, standing=False):
    found = set()
    first_heading = next((title for title, _ in sections if title), '')
    for heading, body in sections:
        target = name + '#' + heading
        for block in _blocks(body):
            if not block or block == '---':
                continue
            citations = list(_citations(block))
            if not citations:
                if standing:
                    continue
                header = heading in ('', first_heading) and all(
                    re.match(r'^\*\*(?:Depth|Type|Format|Sections|Pages)\*\*:', line)
                    for line in block.splitlines())
                if header or block.startswith(('[User anchor] ', '[Framing] ')):
                    continue
                raise ValueError(f'{target} has an uncited block: {block[:65]}')
            if not has_prose(block):
                raise ValueError(f'{target} needs prose with its citation')
            if len(citations) > 1 and any(s.count(DIVIDER) > 1 for s in citations):
                raise ValueError(f'{target} needs separate blocks for distinct positions or speakers')
            found.update((target, s) for s in citations)
    if not found and not standing:
        raise ValueError(f'{name} has no source-backed question block')
    return found


def _check_anchor(name, anchor, headings, url):
    if anchor:
        slugs = [re.sub(r'[^\w\s-]', '', s.lower()).replace(' ', '-') for s in headings[name]]
        if slugs.count(anchor) != 1:
            raise ValueError(f'unknown or ambiguous question route {url}')


def route_targets(router):
    """Use the same visible Markdown destinations in package and map checks."""
    # A heading's code contributes to its title, but never to its link targets.
    for url in LINK.findall(_visible(router, links=True)):
        if url.startswith('<') and url.endswith('>'):
            url = url[1:-1]
        yield unquote(url)


def _check_routes(router, names, headings, *, strict=False):
    linked = set()
    for url in route_targets(router):
        name, _, anchor = url.partition('#')
        if name not in names:
            if strict:
                raise ValueError(f'unknown fixed-label route {url}')
            continue
        _check_anchor(name, anchor, headings, url)
        linked.add(name)
    if names - linked:
        raise ValueError('missing direct question route: ' + ', '.join(sorted(names - linked)))


def _check_local_links(name, text, headings):
    """Resolve Markdown cross-links without taking file paths from runtime prose."""
    for url in route_targets(text):
        path, _, anchor = url.partition('#')
        if re.match(r'^[a-z][a-z0-9+.-]*:', path, re.I) or (path and not path.endswith('.md')):
            continue
        target = posixpath.normpath(posixpath.join(posixpath.dirname(name), path)) if path else name
        if target not in headings:
            raise ValueError(f'{name} has an unknown local reference {url}')
        _check_anchor(target, anchor, headings, url)


def _fixed_traces(sections, modules, traces):
    """Check standing synthesis and any cross-links between the two reference trees."""
    if not any(target.startswith('references/framework/') for target, _ in traces):
        raise ValueError('the framework needs a retained source contribution')
    standing = set(sections) - set(modules)
    populated = set()
    observed = set()
    for name, pairs in sections.items():
        if name in standing:
            observed.update(_module_traces(name, pairs, standing=True))
        for title, body in pairs:
            if has_prose(body):
                populated.add(name + '#' + title)
    for name in sorted(standing):
        if not any(target.startswith(name + '#') for target in populated):
            raise ValueError(f'{name} needs a synthesis or a specific evidence limit')
    expected = set()
    for target, citation in traces:
        if target not in populated:
            raise ValueError(f'{target} needs visible text under its own heading')
        # Standing synthesis can omit support parentheses. Dissent, revisions
        # and other speakers still need a visible citation and role cue.
        if (target.partition('#')[0] in standing
                and (citation.count(DIVIDER) > 1 or (target, citation) in observed)):
            expected.add((target, citation))
    return expected, observed


def inspect_questions(project, skill_root, ledger, modules, standing, *, required=False,
                      router=None, navigation=(), version=1):
    """Validate the mapped build, or identify an unchanged legacy layout."""
    skill_root = Path(skill_root)
    path = Path(project) / ledger / 'question-map.json'
    core = (skill_root / 'SKILL.md').read_text(encoding='utf-8')
    if ((skill_root / 'question-map.json').exists() or (skill_root / 'question-map.json').is_symlink()
            or any((skill_root / 'references').rglob('question-map.json'))):
        raise ValueError('private question-map.json copied into runtime')
    if path.is_symlink() or (path.exists() and (path.parent.is_symlink() or not path.is_file())):
        raise ValueError('question-map.json must be a local regular file')
    markers = [s.strip() for s in routing_prose(core).splitlines() if s.strip().startswith('<!-- question-map:')]
    if not markers and not path.exists() and not required:
        return dict(mode='legacy', inspected=None, full=None, partial=None,
                    contributing=None, modules=len(modules))
    marker = MARKER if version == 1 else f'<!-- question-map: {version} -->'
    if markers != [marker] or not path.is_file():
        raise ValueError(f'expected both {marker} and {ledger}/question-map.json')
    works = _read_map(path, version)
    questions = _inventory(skill_root, modules)
    texts = {**_inventory(skill_root, standing), **questions}
    # Navigation is checked for record leaks but is never a citation target.
    for name, text in {**texts, **_inventory(skill_root, navigation)}.items():
        if re.search(r'(?:fidelity-ledger|transworld-identity)(?=[/\\#?)>])|question-map\.json',
                     unquote(text), re.I):
            raise ValueError(f'{name} exposes a private ledger in runtime text')
    sections = {name: list(_sections(_visible(text))) for name, text in texts.items()}
    headings = {name: [title for title, _ in pairs] for name, pairs in sections.items()}
    traces, full, contributing = _traces(works, headings)
    fixed = version == 2
    reading = path.with_name('reading-ledger.json')
    if fixed and (full or reading.exists() or reading.is_symlink()):
        # Check both directions. A later fold-in can drop a reviewed work even
        # when every remaining full claim still has its own receipts.
        from reading_audit import load, require_full, summarize
        reports = summarize(load(reading))
        require_full(reports, (w['title'] for w in works if w['scope'] == 'full'))
        confirmed = {name for name, row in reports.items() if row.get('confirmed_bytes')}
        missing = confirmed - {w['title'] for w in works}
        if missing:
            raise ValueError('reviewed works absent from question-map.json: ' + ', '.join(sorted(missing)))
    _check_routes(core if router is None else router, set(texts if fixed else questions),
                  headings, strict=fixed)
    expected = {(t, c) for t, c in traces if t.partition('#')[0] in questions}
    observed = set()
    for name in questions:
        observed.update(_module_traces(name, sections[name]))
    if fixed:
        # Navigation can point back to the core, but map items cannot target it.
        visible_core = _visible(core)
        if any(_citations(visible_core)):
            raise ValueError('SKILL.md cannot carry map citations. Cite the corresponding reference instead.')
        headings['SKILL.md'] = [title for title, _ in _sections(visible_core)]
        for name, text in {**texts, 'SKILL.md': core}.items():
            if len(set(headings[name])) != len(headings[name]):
                raise ValueError(f'{name} needs unique headings')
            _check_local_links(name, text, headings)
        index_expected, index_observed = _fixed_traces(sections, questions, traces)
        expected.update(index_expected)
        observed.update(index_observed)
    else:
        for target, _ in traces:
            name, _, heading = target.partition('#')
            if name not in questions and not has_prose(dict(sections[name])[heading]):
                raise ValueError(f'{target} needs visible text under its own heading')
    if expected != observed:
        missing = [f'{t} lacks ({c})' for t, c in sorted(expected - observed)]
        extra = [f'{t} has no retained record for ({c})' for t, c in sorted(observed - expected)]
        raise ValueError(' | '.join((missing + extra)[:6]))
    return dict(mode='fixed' if fixed else 'questions', inspected=len(works), full=full,
                partial=len(works)-full, contributing=contributing, modules=len(questions))
