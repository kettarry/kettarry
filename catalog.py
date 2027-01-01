"""Build the English GitHub profile from public repository topics."""

import json
import re
import subprocess
import warnings
from pathlib import Path

ROOT = Path(__file__).parent


def sections(rows: list[dict]) -> dict[str, str]:
    """Validate the ordered topic-to-title registry shared with new-repo."""
    if not isinstance(rows, list) or not rows:
        raise ValueError('Expected a non-empty category list')
    result = {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != {'topic', 'title'}:
            raise ValueError('Each category needs a topic and title')
        topic, title = row['topic'], row['title']
        if not isinstance(topic, str) or not re.fullmatch('[a-z0-9][a-z0-9-]{0,49}', topic):
            raise ValueError('Invalid category topic')
        if not isinstance(title, str) or not re.fullmatch('[A-Za-z0-9][A-Za-z0-9&+/-]*(?: [A-Za-z0-9&+/-]+)*', title):
            raise ValueError('Invalid category title')
        if topic in result or title in result.values():
            raise ValueError('Duplicate category topic or title')
        result[topic] = title
    return result


def parse_registry(text: str) -> dict[str, str]:
    def unique_fields(pairs):
        fields = dict(pairs)
        if len(fields) != len(pairs):
            raise ValueError('Duplicate category field')
        return fields

    return sections(json.loads(text, object_pairs_hook=unique_fields))


SECTIONS = parse_registry((ROOT / 'categories.json').read_text(encoding='utf-8'))
FEATURED = {
    'waystone': ('Waystone', 'Follow the Path of Exile 2 campaign in an overlay that reads your game log.'),
    'takt': ('Takt Glass', 'Track CPU and GPU load and temperatures with Rainmeter widgets.'),
    'route-menu': ('RouteMenu', 'Manage kvas and nfqws domain lists on your router over SSH.'),
    'phonoteka': ('Phonoteka', 'Find Russian-language audiobooks by title, author or narrator.'),
    'hermes-lab': ('Hermes Lab', 'Send a ComfyUI job from your Mac to a Windows PC and get the image back on your Mac.'),
}
NOTES = {
    'delegation-receipts': 'Check an AI agent’s work against its files and test results.',
    'repository-template': 'Start a repository with shared CI checks.',
    '.github': 'Shared workflows, issue forms and pull request templates.',
}
HEADER = '''![kettarry](docs/media/banner.svg)

[![CI](https://img.shields.io/github/actions/workflow/status/kettarry/kettarry/ci.yml?branch=main&label=CI&style=flat)](https://github.com/kettarry/kettarry/actions/workflows/ci.yml?query=branch%3Amain)
'''


def inventory(repos: list[dict]) -> dict:
    projects = {}
    found_profile = False
    for repo in repos:
        if repo['owner']['login'] != 'kettarry' or repo['visibility'] != 'public':
            continue
        if repo['private'] is not False or repo['archived'] is not False:
            continue
        slug = repo['name']
        if slug == 'kettarry':
            found_profile = True
            continue
        if not re.fullmatch(r'[A-Za-z0-9._-]{1,100}', slug) or slug in {'.', '..'}:
            raise ValueError('Invalid repository name')
        topics = repo['topics']
        if not isinstance(topics, list) or not all(re.fullmatch('[a-z0-9-]+', t) for t in topics):
            raise ValueError('Invalid topic list')
        sections = [key for key in SECTIONS if key in topics]
        if not sections:
            warnings.warn(f'Add a category topic to {slug} to list it in the profile')
            continue
        kind = 'fork' if repo['fork'] else 'template' if repo['is_template'] else ''
        projects[slug] = {'sections': sections, 'kind': kind}
    if not found_profile:
        raise ValueError('Missing public profile in repository listing')
    return projects


def row(slug: str, kind: str) -> str:
    name, description = FEATURED.get(slug, (slug, NOTES.get(slug, '')))
    icon = ''
    if slug in FEATURED:
        icon = f'<td><img src="docs/media/{slug}.svg" width="76" alt=""></td>'
    span = '' if icon else ' colspan="2"'
    label = f' ({kind})' if kind else ''
    note = f'<br>{description}' if description else ''
    link = f'<a href="https://github.com/kettarry/{slug}">{name}</a>'
    return f'<tr>{icon}<td{span}><strong>{link}</strong>{label}{note}</td></tr>'


def render(projects: dict) -> str:
    lines = [HEADER.rstrip()]
    ordered = sorted(projects, key=lambda slug: (slug not in FEATURED, slug.casefold()))
    for key, title in SECTIONS.items():
        rows = [row(name, projects[name]['kind']) for name in ordered if key in projects[name]['sections']]
        if rows:
            lines.extend(['', '### ' + title, '', '<table>', *rows, '</table>'])
    return '\n'.join(lines) + '\n'


def refresh() -> None:
    response = subprocess.run(
        ['gh', 'api', '--paginate', '--slurp', 'users/kettarry/repos?type=owner&per_page=100'],
        stdout=subprocess.PIPE, check=True, timeout=90,
    )
    pages = json.loads(response.stdout)
    if not isinstance(pages, list) or not all(isinstance(page, list) for page in pages):
        raise ValueError('Expected pages of repositories')
    projects = inventory([item for page in pages for item in page])
    text = render(projects)
    snapshot = json.dumps(projects, indent=2, sort_keys=True) + '\n'
    (ROOT / 'projects.json').write_bytes(snapshot.encode('utf-8'))
    (ROOT / 'README.md').write_bytes(text.encode('utf-8'))


if __name__ == '__main__':
    refresh()
