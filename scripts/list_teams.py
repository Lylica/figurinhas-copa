#!/usr/bin/env python3
import json,collections
p='catalog.json'
with open(p,encoding='utf-8') as f:
    j=json.load(f)
teams=[s.get('team') or '' for s in j.get('stickers',[])]
cnt=collections.Counter(teams)
for k,v in sorted(cnt.items(), key=lambda x:(-x[1], x[0])):
    if not k.strip(): continue
    print(f'{v:3d}  {k}')
