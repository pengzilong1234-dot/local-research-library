#!/usr/bin/env python3
"""Build an offline figure guide from explicitly selected local documents.

Python 3.10+, no Python packages. PDF processing uses Poppler. Never traverses
the library looking for papers. All source paths come from local JSON files.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from datetime import date

CARDS = 'paper-nav.cards'
MEDIA = 'paper-nav.assets'
TYPES = {'.pdf': 'pdf', '.html': 'html', '.md': 'md', '.pptx': 'pptx'}
TEMPLATE = Path(__file__).resolve().parents[3] / 'index.html'
START = '<script id="catalogData" type="application/json">'
MARK = '<meta name="local-paper-nav-generated" content="{}">'
HEADINGS = {'observation', 'simulation', 'synthetic', 'theory', 'interpretation', 'estimate', 'review'}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sha(file):
    h = hashlib.sha256()
    with file.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def serial(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def fingerprint(record):
    # The PDF digest and all claim, text and crop fields are part of this snapshot.
    excluded = {'review', 'path', 'copies', 'related', 'topics', 'aliases'}
    body = {k: v for k, v in record.items() if k not in excluded}
    return hashlib.sha256(serial(body).encode()).hexdigest()


def located(root, rel):
    require(isinstance(rel, str) and rel and '\\' not in rel, 'Use a relative path with / separators')
    require(not any(p in {'', '.', '..'} for p in rel.split('/')) and ':' not in rel,
            f'Invalid relative path {rel!r}')
    target = (root / rel).resolve()
    require(target.is_relative_to(root) and target.is_file(), f'Missing local file {rel!r}')
    require(target.suffix.lower() in TYPES, f'Unsupported file {rel!r}')
    return target


def folder(root, name, create=False):
    path = root / name
    require(path.resolve() == path, f'Use a regular directory for {name}')
    if create:
        path.mkdir(exist_ok=True)
    require(path.is_dir(), f'Missing {name} directory')
    return path


def poppler(cmd, *arguments):
    program = shutil.which(cmd)
    require(program, f'Install Poppler and put {cmd} on PATH')
    r = subprocess.run([program, *map(str, arguments)], capture_output=True, timeout=120)
    require(r.returncode == 0, r.stderr.decode('utf-8', 'replace')[:650] or f'{cmd} failed')
    return r.stdout


def pages_of(file):
    raw = poppler('pdftotext', '-raw', '-enc', 'UTF-8', file, '-')
    pages = raw.decode('utf-8').split('\f')
    if pages and not pages[-1].strip():
        pages.pop()
    require(len(pages) > 0, 'Could not determine PDF page count')
    return pages


def normalize(s):
    text = unicodedata.normalize('NFKC', s).casefold().replace('\xad', '')
    return re.sub(r'[\s‐‑‒–—−-]', '', text)


def blank_guide():
    return dict(kind='', heading='', lead='', highlight='', method='', limit='', percentBase='',
                claims=[dict(phrase='', source='', items=[1])],
                figs=[dict(n=0, part='', panels='', p=0, title='', focus='', read='', caution='',
                           basis='', sect='', caption='', cropAt720=[0, 0, 0, 0], audit='',
                           refs=[dict(page=0, anchor='')])])


def draft(root, file):
    doc = located(root, file)
    require(Path(file).name not in {'paper-nav.html', 'paper-nav.proof.html'}, 'Choose a source document')
    kind = TYPES[doc.suffix.lower()]
    digest = sha(doc)
    ident = 'doc-' + digest[:20]
    record = dict(schema=1, id=ident, type=kind, path=file, copies=[], sha256=digest,
                  title=doc.stem, label='', authors=[], year='', journal='', doi='',
                  aliases=[], topics=[], related=[], note='')
    if kind == 'pdf':
        record.update(pages=len(pages_of(doc)), guide=blank_guide(),
                      review=dict(reviewer='', finding='', digest=''))
    path = folder(root, CARDS, create=True) / (ident + '.json')
    require(not path.exists(), 'Already drafted. List identical additional files in copies, or update path.')
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(record, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print('Draft', path)
    return path


def nonempty(obj, keys, where):
    for key in keys.split():
        text = obj.get(key)
        require(isinstance(text, str) and text.strip() and not re.search(
            r'\b(?:todo|tbd|placeholder)\b|待填|待核实|待复核|占位符', text, re.I), f'{where}: missing {key}')


def textlist(obj, key):
    v = obj.get(key)
    require(isinstance(v, list) and all(isinstance(x, str) and x.strip() for x in v), f'Expected {key} list')


def valid_page(n, pages, tag):
    require(type(n) is int and 1 <= n <= len(pages), f'{tag}: invalid PDF page')
    return pages[n - 1]


def verify_figure(f, pages):
    n = f['n']
    label = f.get('label')
    tag = label or f"Fig. {n}{f['part']}"
    nonempty(f, 'title focus read caution basis sect caption audit', tag)
    require(len(f['title']) <= 90, f'{tag}: shorten the thumbnail caption')
    require(isinstance(f['part'], str) and isinstance(f['panels'], str), f'{tag}: panel letters')
    require(set(re.findall('[a-z]', f['part'].lower())) <= set(f['panels'].lower()), f'{tag}: unindexed panel')
    text = valid_page(f['p'], pages, tag)
    phrase = normalize(f['caption'])
    require(len(phrase) >= 4, f'{tag}: caption anchor too short')
    if label:
        require(n == 0 and not f['part'] and not f['panels'], 'Use n=0 and empty panels for non-figures')
        require(re.match(r'^(?:表|式|第|附录|章节|Table\b|Eq\.?|Section\b|Appendix\b)', label, re.I),
                'Use a table, equation, appendix or section label')
        require(phrase in normalize(text), f'{tag}: anchor not on evidence page')
    else:
        require(type(n) is int and n > 0, f'{tag}: expected a positive integer figure number')
        start = rf'(?im)^[ \t]*(?:fig(?:ure)?\.?|图)\s*{n}(?!\d)\s*[.．:：、–—-]?\s*'
        require(any(normalize(text[m.end():]).startswith(phrase) for m in re.finditer(start, text)),
                f"{tag}: caption not found at start of a line on PDF page {f['p']}")
    require(isinstance(f['refs'], list) and f['refs'], f'{tag}: a body-text reference is required')
    for ref in f['refs']:
        nonempty(ref, 'anchor', tag)
        body = valid_page(ref['page'], pages, tag)
        key = normalize(ref['anchor'])
        require(len(key) >= 5 and key in normalize(body), f"{tag}: body anchor not found on page {ref['page']}")
    box = f['cropAt720']
    require(isinstance(box, list) and len(box) == 4 and all(type(v) is int for v in box),
            f'{tag}: expected four integer crop coordinates')
    x, y, r, b = box
    require(0 <= x < r <= 720 and 0 <= y < b <= 3600 and r - x >= 60 and b - y >= 22,
            f'{tag}: invalid crop relative to 720-pixel-wide page')
    return tag


def verify_guide(p, pages, reviewed):
    require(p['pages'] == len(pages), 'PDF page count changed')
    g = p['guide']
    nonempty(g, 'kind heading lead method limit', 'guide')
    require(len(g['heading']) <= 110 and len(g['lead']) <= 360, 'Shorten headline or lead')
    if g.get('highlight'):
        require(g['lead'].count(g['highlight']) == 1, 'Highlight exactly one substring of the lead')
    figs = g['figs']
    require(isinstance(figs, list) and 1 <= len(figs) <= 3, 'Use 1–3 evidence items')
    tags = [verify_figure(f, pages) for f in figs]
    require(len(tags) == len(set(tags)), 'Repeated figure with the same panel')
    claims = g['claims']
    require(isinstance(claims, list) and claims, 'No evidence for headline result')
    for c in claims:
        nonempty(c, 'phrase source', 'claim')
        require(c['source'] in HEADINGS and c['phrase'] in g['lead'], 'Invalid source type or changed claim')
        require(isinstance(c['items'], list) and c['items'] and
                all(type(k) is int and 1 <= k <= len(figs) for k in c['items']), 'Invalid evidence index')
        if c['source'] == 'interpretation':
            require(re.search(r'作者|文中认为|文中提出|文中推测|authors?|suggest|interpret|propose', g['lead'], re.I),
                    'Attribute the interpretation to its authors')
    require(any(1 in c['items'] for c in claims), 'First figure must support the lead')
    if re.search(r'[%％]', g['lead']):
        nonempty(g, 'percentBase', 'percentage')
        require(g['percentBase'] in g['lead'], 'Missing denominator or comparison baseline in lead')
    for val in re.findall(r'\d+(?:\.\d+)?\s*[%％]', g['lead']):
        require(any(val in c['phrase'] and any(val in figs[k-1]['audit'] for k in c['items'])
                    for c in claims), f'Missing numerical evidence for {val}')
    if reviewed:
        nonempty(p['review'], 'reviewer finding', 'review')
        require(p['review']['digest'] == fingerprint(p), 'Review missing or stale. Inspect a new proof.')


def load_records(root, reviewed):
    files = sorted(folder(root, CARDS).glob('*.json'))
    require(files, 'No JSON records. Start with draft.')
    records = []
    used_ids, used_paths, digests = set(), set(), set()
    errors = []
    for file in files:
        try:
            require(file.resolve().parent == file.parent, 'Linked record outside the cards directory')
            p = json.loads(file.read_text('utf-8-sig'))
            require(p['schema'] == 1 and re.fullmatch(r'[A-Za-z0-9_-]+', p['id']), 'Invalid schema or ID')
            nonempty(p, 'title path sha256', 'record')
            for key in ['authors', 'aliases', 'topics', 'related', 'copies']:
                textlist(p, key)
            for key in ['label', 'year', 'journal', 'doi', 'note']:
                require(isinstance(p.get(key), str), f'{key} must be a string')
            require(not p['year'] or re.fullmatch(r'\d{4}', p['year']), 'Year must be a four-digit string')
            doc = located(root, p['path'])
            require(TYPES[doc.suffix.lower()] == p['type'], 'Type does not match file')
            require(p['id'] not in used_ids and p['sha256'] not in digests, 'Duplicate ID or file content')
            for rel in [p['path'], *p['copies']]:
                other = located(root, rel)
                require(rel not in used_paths, f'Duplicate file {rel}')
                require(other.suffix.lower() == doc.suffix.lower() and sha(other) == p['sha256'],
                        f'File version mismatch: {rel}')
                used_paths.add(rel)
            if p['type'] == 'pdf':
                verify_guide(p, pages_of(doc), reviewed)
            else:
                nonempty(p, 'note', 'resource')
            records.append(p)
            used_ids.add(p['id'])
            digests.add(p['sha256'])
        except (ValueError, OSError, KeyError, TypeError, AttributeError, subprocess.SubprocessError) as err:
            errors.append(f'{file.name}  {err}')
    for p in records:
        for dest in p['related']:
            if dest not in used_paths:
                errors.append(f"{p['id']}  Unresolved related record {dest}")
    require(not errors, '\n'.join(errors))
    return records


def crop(file, fig, small):
    left, top, right, bottom = fig['cropAt720']
    width = right - left
    height = bottom - top
    # Render directly from PDF at two scales. Keep axes, labels and panels together.
    factor = min((510 if small else 1800)/width, (360 if small else 1500)/height, 5)
    w = round(720 * factor)
    x, y, dx, dy = [round(n * w / 720) for n in (left, top, width, height)]
    data = poppler('pdftoppm', '-singlefile', '-f', fig['p'], '-l', fig['p'],
                   '-scale-to-x', w, '-scale-to-y', -1,
                   '-x', x, '-y', y, '-W', dx, '-H', dy, '-png', file)
    require(data.startswith(b'\x89PNG') and
            [int.from_bytes(data[i:i+4], 'big') for i in (16, 20)] == [dx,dy],
            f"Crop leaves PDF page {fig['p']}")
    return data


def save_image(root, data):
    short = hashlib.sha256(data).hexdigest()[:32] + '.png'
    file = folder(root, MEDIA, create=True) / short
    if file.exists():
        require(file.resolve() == file and file.read_bytes() == data, 'Unexpected existing image')
    else:
        with file.open('xb') as f:
            f.write(data)
    return f'{MEDIA}/{short}'


def make_catalog(root, records, proof):
    topics, quick, items = {}, [], []
    for p in records:
        primary = {k:p[k] for k in ('id','title','label','type','authors','year','journal',
                                    'doi','aliases','related','note','path')}
        primary['author'] = ''
        primary['topics'] = []
        for topic in p['topics'] or ['其他资料']:
            uid = 't-' + hashlib.sha256(topic.encode()).hexdigest()[:14]
            topics[uid] = topic
            primary['topics'].append(uid)
        if p['aliases'] and p['aliases'][0] not in quick:
            quick.append(p['aliases'][0])
        if p['type'] == 'pdf':
            g = p['guide']
            guide = {k:g.get(k, '') for k in ('kind','heading','lead','highlight','method','limit')}
            guide['figs'] = []
            for fig in g['figs']:
                viewer = {k:fig.get(k, '') for k in ('n','part','panels','label','p','title',
                                                      'focus','read','caution','basis','sect')}
                viewer['refPages'] = [r['page'] for r in fig['refs']]
                for sz in ('small', 'large'):
                    viewer[sz] = save_image(root, crop(located(root, p['path']), fig, sz == 'small'))
                guide['figs'].append(viewer)
            primary['guide'] = guide
        require(sha(located(root,p['path'])) == p['sha256'], 'Source changed while building')
        for rel in [p['path'], *p['copies']]:
            item = dict(primary, path=rel, folder=Path(rel).parent.as_posix(), group=p['id'])
            if rel != p['path']:
                item.pop('guide', None)
                item['related'] = []
            items.append(item)
    return dict(generated=date.today().isoformat(), demo=False, proof=proof, topics=topics,
                quick=quick[:5], aliasGroups=[], items=items)


def build(root, records, template, proof):
    require(template.is_file(), 'Missing index.html. Set --template to the public demo index.html.')
    page = template.read_text('utf-8')
    require(page.count(START) == 1 and 'function showFigure(' in page, 'Unrecognized template')
    left, tail = page.split(START)
    raw, right = tail.split('</script>', 1)
    require(json.loads(raw).get('demo') is True, 'Use the unmodified public demo template')
    filename = 'paper-nav.proof.html' if proof else 'paper-nav.html'
    target = root / filename
    mark = MARK.format('proof' if proof else 'reviewed')
    require(target.resolve() == target, 'Cannot write to a linked file')
    if target.exists():
        with target.open(encoding='utf-8') as stream:
            require(mark in stream.read(512), 'Existing output was not created by this command')
    content = make_catalog(root, records, proof)
    left = left.replace('<head>', '<head>\n' + mark, 1)
    encoded = serial(content).replace('<', '\\u003c')
    built = left + START + '\n' + encoded + '\n</script>' + right
    with tempfile.NamedTemporaryFile(dir=root, delete=False) as out:
        temp = Path(out.name)
    try:
        temp.write_text(built, encoding='utf-8', newline='\n')
        os.replace(temp, target)
    finally:
        temp.unlink(missing_ok=True)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['draft','proof','check','build'])
    parser.add_argument('--root', type=Path, required=True, help='Private library folder')
    parser.add_argument('--file', help='Path relative to --root, using /')
    parser.add_argument('--template', type=Path, default=TEMPLATE, help='Trusted public index.html')
    args = parser.parse_args()
    root = args.root.expanduser().resolve()
    require(root.is_dir(), 'Private library folder does not exist')
    if args.action == 'draft':
        require(args.file, 'draft needs --file')
        draft(root, args.file)
        return
    require(not args.file, '--file is only for draft. Other commands read all records.')
    proof = args.action == 'proof'
    records = load_records(root, not proof)
    if args.action in ('proof', 'build'):
        print('Created', build(root, records, args.template, proof))
    if proof:
        print('Inspect the proof and each original PDF before recording review decisions.')
        for p in records:
            if p['type'] == 'pdf':
                print(p['id'], fingerprint(p))
    count = sum(len(p.get('guide',{}).get('figs',[])) for p in records)
    print(f'{len(records)} records, {count} evidence items', '(proof only)' if proof else '(review records checked)')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError) as err:
        sys.exit(f'Not built: {err}')
