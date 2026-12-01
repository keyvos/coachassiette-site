import os, re, sys, asyncio, subprocess, time
from html.parser import HTMLParser
ROOT = sys.argv[1]
pages = sorted(f for f in os.listdir(ROOT) if f.endswith('.html'))
problems = []
class P(HTMLParser):
    def __init__(s): super().__init__(); s.links=[]; s.imgs=[]; s.heads=[]; s.ids=set(); s.stack=[]
    def handle_starttag(s, t, a):
        a = dict(a)
        if 'id' in a:
            if a['id'] in s.ids: problems.append(f'id en double {a["id"]}')
            s.ids.add(a['id'])
        if t == 'a' and 'href' in a: s.links.append(a['href'])
        if t in ('link','script') and (a.get('href') or a.get('src')): s.links.append(a.get('href') or a.get('src'))
        if t in ('img','source'):
            if t == 'img' and 'alt' not in a: problems.append('image sans alt')
            s.imgs.append(a.get('src') or a.get('srcset'))
        if re.fullmatch(r'h[1-6]', t): s.heads.append(int(t[1]))
for p in pages:
    h = open(os.path.join(ROOT, p), encoding='utf-8').read()
    pr = P(); pr.feed(h)
    for l in pr.links + pr.imgs:
        if not l or l.startswith(('http', 'mailto:', '#')): continue
        path = l.split('#')[0] or p
        if path == './': path = 'index.html'
        if not os.path.exists(os.path.join(ROOT, path)): problems.append(f'{p}: lien cassé {l}')
        if '#' in l and path.endswith('.html'):
            anc = l.split('#')[1]
            if f'id="{anc}"' not in open(os.path.join(ROOT, path), encoding='utf-8').read(): problems.append(f'{p}: ancre absente {l}')
    if pr.heads.count(1) != 1: problems.append(f'{p}: {pr.heads.count(1)} titres h1')
    prev = 0
    for lv in pr.heads:
        if lv > prev + 1 and prev: problems.append(f'{p}: saut de titre h{prev} → h{lv}')
        prev = lv
    if 'à compléter' in h: problems.append(f'{p}: contient « à compléter »')
print('Pages :', pages)
print('Problèmes :', problems or 'aucun')
