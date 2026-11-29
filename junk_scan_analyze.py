import yaml, re, os
from collections import Counter

p = 'papers.yaml'
data = yaml.safe_load(open(p, encoding='utf-8'))
papers = data['papers']
print('TOTAL', len(papers))
print('KEYS', sorted(papers[0].keys()))
# find keys that look like date/provenance
sample = papers[0]
for k in sample:
    v = sample[k]
    if isinstance(v, (str, int, float, bool)) or v is None:
        print('FIELD', k, '=', repr(v)[:120])

# distribution of source/date-ish fields
for k in ['source', 'ingested', 'added', 'added_date', 'date_added', 'fetch_date', 'created', 'year']:
    if k in sample:
        c = Counter(str(x.get(k))[:10] for x in papers)
        print('DIST', k, c.most_common(12))

# new papers = those without subcategory before backfill? Use source/date if available
new_candidates = []
for x in papers:
    blob = ' '.join(str(x.get(k, '')) for k in ['added', 'ingested', 'date_added', 'fetch_date', 'created'])
    if '2026-11-29' in blob:
        new_candidates.append(x)
print('NEW_BY_DATE', len(new_candidates))

# fallback: papers whose id/url indicates openalex bulk
if not new_candidates:
    for x in papers:
        if str(x.get('source', '')).lower() == 'openalex' or str(x.get('id', '')).startswith('https://openalex') or 'openalex' in str(x.get('url', '')).lower():
            new_candidates.append(x)
    print('NEW_BY_OPENALEX', len(new_candidates))

# suspicious marker scan over ALL papers (we can filter by new set later)
markers = re.compile(r'lung cancer|pregnan|heartmate|fentanyl|hippocampus|monkeypox|particulate|ivory|cuba|mario|quantum|bandit|benchmark|mri|clinical|patient|cancer|drug|epidemiolog|vaccin|surg|diagnos|radiolog|psychiatr|neuro|motor|vision|robot|game|platformer|satellite|agricult|weather|protein|gene|cell\b|bacteri|virus', re.I)

def scan(subset, label):
    hits = [x for x in subset if markers.search(x.get('title', ''))]
    print(label, 'SUSPICIOUS_TITLES', len(hits), 'of', len(subset))
    out = os.path.join(os.path.dirname(p), 'junk_candidates_%s.txt' % label)
    with open(out, 'w', encoding='utf-8') as f:
        for x in hits:
            f.write('%s | %s | %s | %s\n' % (
                x.get('id', ''), x.get('category', ''), x.get('subcategory', ''), x.get('title', '')))
    print('WROTE', out)

if new_candidates:
    scan(new_candidates, 'new')
    print('NEW_CATEGORIES', Counter(x.get('category') for x in new_candidates).most_common())
scan(papers, 'all')
