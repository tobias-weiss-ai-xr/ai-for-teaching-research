import yaml, re, os, subprocess
from collections import Counter

# old corpus from commit before ingestion
old_raw = subprocess.check_output(['git', 'show', '12c4dea:papers.yaml'], cwd='.', text=True)
old = yaml.safe_load(old_raw)['papers']
old_titles = {p['title'] for p in old}
new_all = yaml.safe_load(open('papers.yaml', encoding='utf-8'))['papers']
new = [p for p in new_all if p['title'] not in old_titles]
print('OLD', len(old), 'TOTAL', len(new_all), 'NEW', len(new))

# Junk markers: medical/life science, non-research artifacts, off-topic tech, culture
markers = re.compile(
    r'\b(cancer|tumou?r|pregnan\w*|fentanyl|monkeypox|hippocampus|mri\b|patient|clinical|diagnos\w*|'
    r'epidemiolog\w*|vaccin\w*|surg\w*|radiolog\w*|psychiatr\w*|neuro\w*|protein|gene|bacteri\w*|virus|'
    r'heart\b|lung\b|drug|disease|therapy|pharmaco\w*|biomedical|healthcare|nurs\w*|obesity|diabet\w*|'
    r'fetal|embryo|cardiac|stroke|infect|covid|hiv\b|malaria|tubercol|chemotherap\w*|'
    r'release notes|changelog|announcement|interview|editorial|promo|'
    r'smartphone|raspberry pi|atm\b|industrial sensor|'
    r'ivory|particulate|metaphor|poetry|novel\b|fiction|'
    r'mario|platformer|game engine|minecraft|chess\b|poker\b|sport\w*|'
    r'satellite|weather|agricult\w*|crop\b|soil\b|forest\b|'
    r'quantum|bandit|optimization of learning rates|follow-the-perturbed|'
    r'kubernetes|docker|k8s\b|blockchain|cryptocurren\w*|currency|stock market|'
    r'supply chain|logistics|manufactur\w*|welding|concrete\b|traffic\b|autonomous driv\w*)', re.I)

hits = [p for p in new if markers.search(p.get('title', ''))]
print('CANDIDATES', len(hits))
out = 'junk_candidates_new.txt'
with open(out, 'w', encoding='utf-8') as f:
    for p in hits:
        f.write('%s | %s | %s | %s\n' % (
            p.get('url', ''), p.get('category', ''), p.get('subcategory', ''), p.get('title', '')))
print('WROTE', out)
print('NEW_CATEGORIES', Counter(p.get('category') for p in new).most_common())
