"""Pick dot candidates per word (route order) to minimise layout_check issues and maximise min h-gap.
usage: from optimize import best; best(topic_no, [(word,[(x,y,pos),...]),...])"""
import json, sys, itertools, random
sys.path.insert(0, '/workspace/ep/palace-all')
import layout_check as L
from compose2 import W
T = {t['no']: t for t in json.load(open('/workspace/ep/palace-all/topics.json', encoding='utf-8'))}
def score(topic, choice):
    wm = {w[0]: w for w in T[topic]['words']}
    sp = [{'word': w, 'ipa': wm[w][1], 'zh': wm[w][2], 'xPct': x, 'yPct': y, 'gapPx': 18, 'cardPos': p} for w, (x, y, p) in choice]
    b = L.boxes(sp); iss = []; mingap = 1e9
    for i in range(len(b)):
        for j in range(i + 1, len(b)):
            a, c = b[i], b[j]
            xo = a[1] < c[3] + 12 and c[1] < a[3] + 12; yo = a[2] < c[4] and c[2] < a[4]
            if xo and yo: iss.append(('S', 'OVL ' + a[0] + '/' + c[0]))
            elif xo:
                dy = abs(a[5] - c[5])
                if dy < 15: iss.append(('S', f'band {a[0]}/{c[0]} {dy:.0f}'))
                elif dy < 30: iss.append(('W', f'band {a[0]}/{c[0]} {dy:.0f}'))
            if yo and not xo: mingap = min(mingap, max(c[1] - a[3], a[1] - c[3]))
        if b[i][2] < 0 or b[i][4] > 1440: iss.append(('S', 'OUT ' + b[i][0]))
    for r in L.route_gap(sp, b):
        if r.startswith('SEVERE'): iss.append(('S', r))
    s = sum(1000 if k == 'S' else 100 for k, _ in iss) - min(mingap, 200) / W * 100
    return s, iss, mingap / W * 100
def best(topic, cands, iters=40000, seed=1):
    random.seed(seed)
    cur = [(w, c[0]) for w, c in cands]; cs, ci, cg = score(topic, cur); bestv = (cs, cur, ci, cg)
    for it in range(iters):
        k = random.randrange(len(cands)); w, c = cands[k]
        new = list(cur); new[k] = (w, random.choice(c))
        s, i, g = score(topic, new)
        if s <= cs or random.random() < 0.02:
            cur, cs = new, s
            if s < bestv[0]: bestv = (s, new, i, g)
    return bestv
