import yaml, os

p = 'papers.yaml'
data = yaml.safe_load(open(p, encoding='utf-8'))
drop_urls = {
    'https://doi.org/10.4103/indianjpsychiatry.indianjpsychiatry_16_24',
    'https://dx.doi.org/10.1227/neu.0000000000002868',
    'https://doi.org/10.33279/jkcd.v14i4.843',
    'https://osf.io/n8cve',
    'https://doi.org/10.5281/zenodo.18150854',
    'https://doi.org/10.2139/ssrn.7740420',
    'https://doi.org/10.14525/jjd.v3i2.02',
    'https://doi.org/10.3389/frvir.2025.1576244',
    'https://doi.org/10.1109/inocon60754.2024.10511825',
    'https://doi.org/10.2991/978-94-6239-693-7_87',
    'https://doi.org/10.64388/irev9i9-1715132',
    'https://doi.org/10.5281/zenodo.18922232',
}
before = len(data['papers'])
matched = [x for x in data['papers'] if x.get('url') in drop_urls]
kept = [x for x in data['papers'] if x.get('url') not in drop_urls]
removed = before - len(kept)
print('MATCHED', len(matched), 'REMOVED', removed, 'KEPT', len(kept))
assert len(matched) == 12, 'expected exactly 12 matches, got %d' % len(matched)
assert removed == 12
for x in matched:
    print('DROP', x.get('url'), '|', x.get('title', '')[:80])
data['papers'] = kept
tmp = p + '.tmp'
with open(tmp, 'w', encoding='utf-8') as f:
    yaml.dump(data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
os.replace(tmp, p)
print('WROTE', p)
