#!/usr/bin/env python3
"""Rule-based filters applied after the second pass (v2). Usage: post_filters.py in.csv out.csv notices.json
Drops: placeholder / non-code tokens, bare-digit codes, non-informative or non-error meanings (reminders, 'requires service'),
purely generic meanings, and rows whose source passage defines the code only as part of a range or family ('F01 a F24', 'codes de type')."""
import csv, json, re, sys
H = re.compile(r"famille|codes? de type|(?:indiquent?|signalent?|signifient?|correspondent?) (?:souvent|généralement|parfois)|\b[A-Za-z]{1,2}:?\d{1,2} (?:à|au|-) ?[A-Za-z]{0,2}:?\d{1,2}\b", re.I)
def bad(r):
    c = r['code']; m = r['meaning'].lower().strip(' .')
    if re.search(r'[#*?]|[xX]{2}|\bHH\b', c) or re.fullmatch(r'[A-Za-z]', c) or re.search(r'^erreur', c, re.I) or re.fullmatch(r'[A-Za-z]+\d+-[A-Za-z]+\d+', c): return 'code_placeholder'
    if c.isdigit(): return 'code_digit_only'
    if re.search(r'remind|in progress', m): return 'not_error'
    if re.match(r'(an? )?error code (?!for)', m) and 'indicated by' not in m or re.search(r'\brequir(es|ing)\b|^(contact|call)\b|report to service|resettable|may disappear|^error code', m): return 'noninformative'
    if re.fullmatch(r'(an? )?(general|technical|internal|system|unspecified)? ?(error|fault|problem|failure|malfunction|issue|anomaly)( detected)?', m): return 'vague'
def family(r, N):
    nid = r['source_url'].split('/')[4]; pat = re.escape(r['code']).replace(r'\ ', r'\s*')
    for p in json.loads(N[nid]['faq'] or '[]'):
        t = (p.get('question') or '') + ' ' + re.sub(r'<[^>]+>', ' ', p.get('reponse') or '')
        if re.search(r'(?<![A-Za-z0-9])' + pat + r'(?![A-Za-z0-9])', t, re.I) and H.search(t): return True
if __name__ == '__main__':
    rows = list(csv.DictReader(open(sys.argv[1], encoding='utf-8'))); N = json.load(open(sys.argv[3]))
    out = [r for r in rows if not bad(r) and not family(r, N)]
    with open(sys.argv[2], 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(rows[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(out)
    print(len(rows), '->', len(out))
