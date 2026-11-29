import yaml, re, subprocess

old_raw = subprocess.check_output(['git', 'show', '12c4dea:papers.yaml'], cwd='.', text=True)
old_titles = {p['title'] for p in yaml.safe_load(old_raw)['papers']}
papers = yaml.safe_load(open('papers.yaml', encoding='utf-8'))['papers']
new = [p for p in papers if p['title'] not in old_titles]

edu = re.compile(r'educat|teach|learn|student|school|classroom|tutor|course|curricul|assess|feedback|pedagog|training|university|college|teacher|quiz|exam|grade|lesson|literacy|academic|faculty|professor|lecturer|instruction|study (?:coach|companion)|didactic|higher ed|k[\-–]?12|mooc|e[- ]?learning|blended learning|flipped classroom|pre[- ]?service|inservice', re.I)
off = re.compile(r'lung cancer|pregnan\w*|heartmate|fentanyl|monkeypox|hippocampus|patient record|epidemiolog\w*|vaccin\w*|surg\w*|radiolog\w*|psychiatr\w*|protein|gene|bacteri\w*|virus|disease|therapy|pharmaco\w*|biomedical|obesity|diabet\w*|fetal|embryo|cardiac|stroke|infect\w*|covid|hiv\b|malaria|chemotherap\w*|blood and body donation|release notes|changelog|conference announcement|product promo|smartphone|raspberry pi|\batm\b|industrial sensor|ivory|particulate|metaphor|poetry|fiction|mario\b|platformer|game engine|minecraft|chess\b|poker\b|satellite|weather|agricult\w*|soil\b|forest\b|quantum|bandit optim|follow-the-perturbed|kubernetes|docker|k8s\b|blockchain|cryptocurren\w*|stock market|supply chain|welding|concrete\b|traffic\b|autonomous driv\w*|deepfake|metaverse|social impacts|ethics in healthcare|hippocratic|presidential address|society: vision|editorial:', re.I)

hits = [p for p in new if off.search(p.get('title', '')) and not edu.search(p.get('title', ''))]
for i, p in enumerate(hits, 1):
    a = re.sub(r'\s+', ' ', p.get('abstract', ''))[:320]
    print('%02d | %s\n    T: %s\n    A: %s' % (i, p.get('url', ''), p.get('title', ''), a))
