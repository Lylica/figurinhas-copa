#!/usr/bin/env python3
import json
p='catalog.json'
with open(p,'r',encoding='utf-8') as f:
    j=json.load(f)
stickers=j.get('stickers',[])
from collections import defaultdict
team_indices=defaultdict(list)
for i,s in enumerate(stickers):
    team=s.get('team')
    if team:
        team_indices[team].append(i)

bad=[]
for team,indices in team_indices.items():
    if len(indices)>=13:
        idx13=indices[12]
        if stickers[idx13].get('title')!='Foto oficial':
            bad.append(team)
    else:
        bad.append(team)

if not bad:
    print('All teams have Foto oficial at position 13')
else:
    print('Teams missing Foto oficial at 13 or too few stickers:')
    for t in bad:
        print('-',t)
