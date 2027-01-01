"""Fixed framework and voice files for a collection-built expert (map v2)."""
from __future__ import annotations

from pathlib import Path
import re

from published_layout import INVENTORY
from question_map import _visible, has_prose, inspect_questions, routing_prose

MARKER = '<!-- question-map: 2 -->'
INDEXES = ('references/framework/index.md', 'references/voice/index.md')
DEPTHS = (
    'references/framework/lenses.md',
    'references/framework/inquiry.md',
    'references/framework/mechanisms.md',
    'references/framework/decisions.md',
    'references/voice/stance.md',
    'references/voice/architecture.md',
    'references/voice/texture.md',
)
LOADING = re.compile(r'^##[ \t]+(?:Loading depth \(host-agent note\)|'
                     r'[^\n]*\S[ \t]*<!--[ \t]*Loading depth[ \t]*-->)[ \t]*$', re.M | re.I)


def uses_fixed(root: Path, core: str) -> bool:
    """Detect partial migrations too. Legacy inventories can declare table folders."""
    if any(line.strip() == MARKER for line in routing_prose(core).splitlines()):
        return True
    root = Path(root)
    if (root / INVENTORY).is_file():
        return False  # The inventory and v1 map reader check the complete declared layout.
    return any(p.exists() or p.is_symlink() for p in ((root / name).parent for name in INDEXES))


def _routes(core: str) -> str:
    """Skip examples and hidden sections while preserving inline structural keys."""
    text = routing_prose(core)
    if not any(line.strip() == MARKER for line in text.splitlines()):
        raise ValueError(f'expected a standalone {MARKER} in SKILL.md')
    matches = list(LOADING.finditer(text))
    if len(matches) != 1:
        raise ValueError('SKILL.md needs one Loading depth (host-agent note) section')
    boundary = matches[0]
    if not has_prose(_visible(text[:boundary.start()])):
        raise ValueError('SKILL.md has no expert core before Loading depth')
    routes = text[boundary.end():]
    if re.search(r'^ {0,3}#{1,2}(?:[ \t]+|$)', routes, flags=re.M):
        raise ValueError('Loading depth routes must be the final section in SKILL.md')
    return routes


def _references(root: Path) -> list[Path]:
    folder = root / 'references'
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError('fixed labels require a local references/ directory')
    dirs = {Path(name).parent.as_posix() for name in INDEXES}
    for child in folder.rglob('*'):
        name = child.relative_to(root).as_posix()
        if child.is_symlink() or not (
            (name in dirs and child.is_dir())
            or ((name in INDEXES + DEPTHS or child.name == '.DS_Store') and child.is_file())
        ):
            raise ValueError(f'unexpected fixed-label path: {name}')
    for name in INDEXES:
        if not (root / name).is_file():
            raise ValueError(f'missing standing index {name}')
    return [root / name for name in DEPTHS if (root / name).is_file()]


def inspect_fixed(project: Path, root: Path, router: str) -> dict:
    """Verify the canonical skill tree, the full SKILL.md and its v2 reading record."""
    project, root = Path(project), Path(root)
    core = root / 'SKILL.md'
    ledger = project / 'fidelity-ledger'
    inventory = project / INVENTORY
    try:
        if root.is_symlink() or core.is_symlink() or not core.is_file():
            raise ValueError('expected a local skill directory and SKILL.md')
        if ledger.is_symlink() or not ledger.is_dir():
            raise ValueError('expected a local fidelity-ledger/ with question-map.json')
        if inventory.exists() or inventory.is_symlink():
            raise ValueError('published-layout.json applies only to flat references')
        if core.read_text(encoding='utf-8') != router:
            raise ValueError('fixed-label routing requires the full, current SKILL.md')
        loading = _routes(router)
        depths = _references(root)
        return inspect_questions(project, root, 'fidelity-ledger', depths,
                                 [root / name for name in INDEXES], required=True,
                                 router=loading, navigation=[core], version=2)
    except OSError as error:
        raise ValueError(f'cannot inspect the fixed library: {error}') from error
