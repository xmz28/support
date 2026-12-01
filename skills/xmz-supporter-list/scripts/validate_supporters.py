#!/usr/bin/env python3
"""Read-only public roster checks; never imports or publishes payment evidence."""
import argparse
from collections import Counter
from datetime import datetime, timedelta
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def validate(repo, app_json=None, status=None):
    data = load(repo / 'supporters.json')
    require(set(data) == {'schema_version', 'revision', 'updated_at', 'updated_through', 'supporters', 'contributors'}, 'Unexpected public top-level fields')
    require(type(data['schema_version']) is int and data['schema_version'] == 2, 'Expected schema v2')
    require(type(data['revision']) is int and data['revision'] > 0, 'Invalid revision')
    require(datetime.strptime(data['updated_at'], '%Y-%m-%d').strftime('%Y-%m-%d') == data['updated_at'], 'Invalid update date')
    cutoff = datetime.fromisoformat(data['updated_through'])
    require(cutoff.utcoffset() == timedelta(hours=8), 'Cutoff must include UTC+08:00')
    people = data['supporters']
    require(isinstance(people, list) and len(people) <= 5000, 'Invalid supporter list')
    ids = set()
    colors = {'gold', 'purple', 'blue', 'green', 'standard'}
    for person in people:
        require(set(person) == {'id', 'name', 'color'}, 'Public supporter must contain only id, name, color')
        require(isinstance(person['id'], str) and person['id'].strip() and person['id'] not in ids, 'Invalid or duplicate supporter ID')
        require(isinstance(person['name'], str) and person['name'].strip(), 'Missing display name')
        require(person['color'] in colors, 'Unknown color')
        ids.add(person['id'])
    require(isinstance(data['contributors'], list) and len(data['contributors']) <= 1000, 'Invalid contributors')
    for person in data['contributors']:
        require({'name', 'contribution', 'category'} <= set(person) <= {'name', 'contribution', 'category', 'github'}, 'Unexpected contributor fields')
        require(all(isinstance(person[k], str) and person[k].strip() for k in ['name', 'contribution', 'category']), 'Invalid contributor')
        require(person.get('github') is None or isinstance(person['github'], str), 'Invalid GitHub name')
    for name, lang in [('README.md', 'zh'), ('README.zh-CN.md', 'zh'), ('README.en.md', 'en')]:
        content = (repo / name).read_text(encoding='utf-8')
        require(f'assets/supporters-{lang}.svg?v={data["revision"]}' in content, f'{name}: stale image revision')
    counts = Counter(p['color'] for p in people)
    for lang in ['zh', 'en']:
        text = ''.join(ET.parse(repo / f'assets/supporters-{lang}.svg').getroot().itertext())
        for person in people:
            require(person['name'] in text, f'{lang} SVG: missing name for {person["id"]}')
    # Regenerate in isolation to catch stale group counts, escaped Markdown names,
    # missing entries and changed image links without touching the working tree.
    with tempfile.TemporaryDirectory(prefix='supporter-verify-') as folder:
        scratch = Path(folder)
        (scratch / 'scripts').mkdir()
        (scratch / 'assets').mkdir()
        outputs = ['README.md', 'README.en.md', 'README.zh-CN.md', 'assets/supporters-zh.svg', 'assets/supporters-en.svg']
        for file in ['supporters.json', 'scripts/render_supporters.py', *outputs[:3]]:
            shutil.copy2(repo / file, scratch / file)
        result = subprocess.run([sys.executable, str(scratch / 'scripts/render_supporters.py')], cwd=scratch, text=True, capture_output=True)
        require(result.returncode == 0, 'Renderer failed: ' + result.stderr)
        for file in outputs:
            require((scratch / file).read_bytes() == (repo / file).read_bytes(), f'Stale generated file: {file}; run renderer')
    if app_json:
        require(load(app_json) == data, 'App bundled JSON differs from public JSON')
    if status:
        state = load(status)
        require(state['public_revision'] == data['revision'], 'Private status revision mismatch')
        require(datetime.fromisoformat(state['coverage_through']) == cutoff, 'Private status cutoff mismatch')
        require(state['display_entry_count'] == len(people), 'Private status display count mismatch')
        if state.get('channel_coverage_through'):
            cutoffs = [datetime.fromisoformat(value) for value in state['channel_coverage_through'].values()]
            require(all(value.utcoffset() == timedelta(hours=8) for value in cutoffs), 'Invalid channel timezone')
            require(min(cutoffs) == cutoff, 'Unified cutoff must be earliest channel cutoff')
    print(f'OK: revision={data["revision"]}, entries={len(people)}, cutoff={data["updated_through"]}, groups={dict(counts)}')
    print('Verified public fields, generated Markdown/SVG and image cache versions; optional local inputs checked when supplied.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--app-json', type=Path)
    parser.add_argument('--status', type=Path)
    args = parser.parse_args()
    try:
        validate(args.repo.resolve(), args.app_json, args.status)
    except (ValueError, KeyError, TypeError, OSError, ET.ParseError) as error:
        parser.exit(1, f'FAILED: {error}\n')


if __name__ == '__main__':
    main()
