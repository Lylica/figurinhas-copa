#!/usr/bin/env python3
import json
from collections import defaultdict, Counter
p='catalog.json'
with open(p,'r',encoding='utf-8') as f:
    data=json.load(f)
stickers=data['stickers']

# duplicate ids
ids=[s.get('id') for s in stickers]
dups=[item for item,count in Counter(ids).items() if count>1]

print('Total stickers:',len(stickers))
print('Duplicate ids:',dups)

# per-team counts and last 5 entries per team
teams=defaultdict(list)
for s in stickers:
    teams[s.get('team')].append(s)

for team,items in teams.items():
    if not team: continue
    print(f"\nTeam: {team} — count: {len(items)}")
    # show last 5 titles
    for t in items[-5:]:
        print('  ',t.get('id'),t.get('title'),t.get('code'))

# find teams with unexpected small sizes
small=[(t,len(it)) for t,it in teams.items() if t and len(it)<12]
if small:
    print('\nTeams with <12 items:')
    for t,c in small:
        print(' -',t,c)
