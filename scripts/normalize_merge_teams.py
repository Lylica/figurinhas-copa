#!/usr/bin/env python3
import json,shutil,datetime
p='catalog.json'
backup=f"{p}.bak.normalize.{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"
shutil.copy(p,backup)
print('Backup saved to',backup)
with open(p,encoding='utf-8') as f:
    data=json.load(f)
stickers=data.get('stickers',[])

# mapping known variants to canonical team names (canonical are the TEAM_SIGLAS keys)
mapping={
    'RD Congo':'RD do Congo',
    'Qatar':'Catar'
}

# apply mapping
for s in stickers:
    t=s.get('team')
    if t in mapping:
        # normaliza o nome do time e, se o título for exatamente a variante,
        # também atualiza o título para o canonical (evita país duplicado como "RD Congo" title)
        old=t
        s['team']=mapping[t]
        if s.get('title')==old:
            s['title']=mapping[t]
    # if the title uses a variant name, normalize it too
    title_val=s.get('title')
    if title_val in mapping:
        s['title']=mapping[title_val]

# group by team preserving original order
from collections import defaultdict
team_to_items=defaultdict(list)
others=[]
for s in stickers:
    t=s.get('team')
    if t:
        team_to_items[t].append(s)
    else:
        others.append(s)

# deduplicate country and Foto oficial within each team
new_stickers=[]
for team, items in team_to_items.items():
    seen_country=False
    seen_foto=False
    seen_titles=set()
    kept=[]
    for it in items:
        title=it.get('title','')
        # skip duplicate titles (players), keep first occurrence
        if title in seen_titles:
            continue
        seen_titles.add(title)
        if title==team:
            if seen_country:
                continue
            seen_country=True
            kept.append(it)
            continue
        if title=='Foto oficial':
            if seen_foto:
                continue
            seen_foto=True
            kept.append(it)
            continue
        kept.append(it)
    new_stickers.append((items[0].get('id', 10**9), team, kept))

# sort teams by first occurrence id
new_stickers.sort(key=lambda x: x[0])
final_list=[]
for _,team,items in new_stickers:
    final_list.extend(items)
# append others
final_list.extend(others)

# reassign ids
for i,s in enumerate(final_list, start=1):
    s['id']=i

# write back
data['stickers']=final_list
data['count']=len(final_list)
with open(p,'w',encoding='utf-8') as f:
    json.dump(data,f,ensure_ascii=False,indent=2)
print('Wrote',p,'with',len(final_list),'stickers')
print('Canonicalized teams:',list(mapping.items()))
