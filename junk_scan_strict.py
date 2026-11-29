import yaml, re, subprocess
from collections import Counter

old_raw = subprocess.check_output(['git', 'show', '12c4dea:papers.yaml'], cwd='.', text=True)
old_titles = {p['title'] for p in yaml.safe_load(old_raw)['papers']}
papers = yaml.safe_load(open('papers.yaml', encoding='utf-8'))['papers']
new = [p for p in papers if p['title'] not in old_titles]
print('NEW', len(new))

# Education context signal - if present, paper is in-scope even with medical/domain words
edu = re.compile(
    r'educat|teach|learn|student|school|classroom|tutor|course|curricul|assess|feedback|pedagog|'
    r'training|university|college|teacher|quiz|exam|grade|lesson|literacy|academic|faculty|'
    r'professor|lecturer|instruction|study (?:coach|companion)|didactic|higher ed|k[\-–]?12|'
    r'mooc|e[- ]?learning|blended learning|flipped classroom|pre[- ]?service|inservice', re.I)

# Strong off-topic signals (domain outside AI-in-education research)
off = re.compile(
    r'lung cancer|pregnan\w*|heartmate|fentanyl|monkeypox|hippocampus|patient record|'
    r'epidemiolog\w*|vaccin\w*|surg\w*|radiolog\w*|psychiatr\w*|protein|gene|bacteri\w*|virus|'
    r'disease|therapy|pharmaco\w*|biomedical|obesity|diabet\w*|fetal|embryo|cardiac|stroke|'
    r'infect\w*|covid|hiv\b|malaria|chemotherap\w*|blood and body donation|'
    r'release notes|changelog|conference announcement|product promo|'
    r'smartphone|raspberry pi|\batm\b|industrial sensor|'
    r'ivory|particulate|metaphor|poetry|fiction|'
    r'mario\b|platformer|game engine|minecraft|chess\b|poker\b|'
    r'satellite|weather|agricult\w*|soil\b|forest\b|'
    r'quantum|bandit optim|follow-the-perturbed|'
    r'kubernetes|docker|k8s\b|blockchain|cryptocurren\w*|stock market|'
    r'supply chain|welding|concrete\b|traffic\b|autonomous driv\w*|'
    r'deepfake|metaverse|social impacts|ethics in healthcare|'
    r'hippocratic|presidential address|society: vision|editorial:', re.I)

hits = [p for p in new if off.search(p.get('title', '')) and not edu.search(p.get('title', ''))]
print('STRICT_CANDIDATES', len(hits))
for i, p in enumerate(hits, 1):
    print('%3d | %s | %s | %s' % (i, p.get('category', ''), p.get('subcategory', ''), p.get('title', '')))
