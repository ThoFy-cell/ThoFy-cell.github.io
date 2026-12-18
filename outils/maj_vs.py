#!/usr/bin/env python3
"""Ajoute à vs.json les points du duel d'alliance (Duel d'Alliance → Classements → Classement Hebdo).
Usage : python3 outils/maj_vs.py points.txt "2026-12-18 23:02" [final]
points.txt : une ligne par membre, « nom exact du site|points » (ex. « ThoFy|75655845 »), dans l'ordre du jeu.
« final » = classement de fin de semaine (samedi soir, ou courrier du dimanche).
Une seule photo par semaine (lundi → dimanche) : un relevé plus récent de la même semaine remplace le précédent.
"""
import datetime, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, quand = sys.argv[1:3]
final = len(sys.argv) > 3 and sys.argv[3] == 'final'
d = datetime.datetime.strptime(quand, '%Y-%m-%d %H:%M')
lundi = (d.date() - datetime.timedelta(days=d.weekday())).isoformat()
pts = {}
for l in open(src, encoding='utf-8'):
    if l.strip():
        n, p = l.rstrip('\n').rsplit('|', 1)
        pts[n.strip()] = int(p.replace(' ', ''))
path = os.path.join(ROOT, 'vs.json')
vs = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {'semaines': []}
old = [s for s in vs['semaines'] if s['lundi'] == lundi]
if old and old[0]['releve'] > quand:
    sys.exit('Un relevé plus récent existe déjà pour cette semaine : ' + old[0]['releve'])
vs['semaines'] = sorted([s for s in vs['semaines'] if s['lundi'] != lundi] + [{'lundi': lundi, 'releve': quand, 'final': final, 'points': pts}], key=lambda s: s['lundi'], reverse=True)
open(path, 'w', encoding='utf-8').write(json.dumps(vs, ensure_ascii=False, indent=1) + '\n')
print('semaine du', lundi, ':', len(pts), 'membres ;', len(vs['semaines']), 'semaine(s) dans vs.json')
