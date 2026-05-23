import json
from pathlib import Path
import re

IN = Path('catalog.json')
if not IN.exists():
    print('catalog.json not found')
    raise SystemExit(1)

data = json.loads(IN.read_text(encoding='utf-8'))
stickers = data.get('stickers') if isinstance(data, dict) else data
if not isinstance(stickers, list):
    print('Unexpected catalog format')
    raise SystemExit(1)

TEAM_SIGLAS = {
    'México': 'MEX','África do Sul': 'RSA','Coreia do Sul': 'KOR','República Tcheca': 'CZE',
    'Canadá': 'CAN','Bósnia e Herzegovina': 'BIH','Catar': 'QAT','Suíça': 'SUI',
    'Brasil': 'BRA','Marrocos': 'MAR','Haiti': 'HAI','Escócia': 'SCO',
    'Estados Unidos': 'USA','Paraguai': 'PAR','Austrália': 'AUS','Turquia': 'TUR',
    'Alemanha': 'GER','Curaçao': 'CUW','Costa do Marfim': 'CIV','Equador': 'ECU',
    'Holanda': 'NED','Japão': 'JPN','Suécia': 'SWE','Tunísia': 'TUN',
    'Bélgica': 'BEL','Egito': 'EGY','Irã': 'IRN','Nova Zelândia': 'NZL',
    'Espanha': 'ESP','Cabo Verde': 'CPV','Arábia Saudita': 'KSA','Uruguai': 'URU',
    'França': 'FRA','Senegal': 'SEN','Iraque': 'IRQ','Noruega': 'NOR',
    'Argentina': 'ARG','Argélia': 'ALG','Áustria': 'AUT','Jordânia': 'JOR',
    'Portugal': 'POR','RD do Congo': 'COD','Uzbequistão': 'UZB','Colômbia': 'COL',
    'Inglaterra': 'ENG','Croácia': 'CRO','Gana': 'GHA','Panamá': 'PAN'
}

def slugify(value: str) -> str:
    if not value:
        return 'team'
    s = value
    s = s.normalize('NFD') if hasattr(s, 'normalize') else s
    # remove diacritics
    s = re.sub(r'\p{Diacritic}', '', s)
    s = re.sub(r'[^A-Za-z0-9]+', '-', s)
    s = s.strip('-').lower()
    return s or 'team'

# Fallback slugify safe version for Python re (without Unicode property)
import unicodedata

def _slug(v):
    if not v:
        return 'team'
    v = unicodedata.normalize('NFD', v)
    v = ''.join(ch for ch in v if unicodedata.category(ch) != 'Mn')
    v = re.sub(r'[^a-zA-Z0-9]+', '-', v)
    return v.strip('-').lower() or 'team'

by_team = {}
for item in stickers:
    team = item.get('team') or ''
    by_team.setdefault(team, []).append(item)

for team, items in by_team.items():
    # sort by id if present
    items.sort(key=lambda x: int(x.get('id', 0)))
    team_code = TEAM_SIGLAS.get(team) or (team[:3].upper() if team else 'UNK')
    slug = _slug(team)
    for idx, it in enumerate(items, start=1):
        code = f"{team_code}-{str(idx).zfill(3)}"
        it['code'] = it.get('code') or code
        # ensure image
        if not it.get('image'):
            title = (it.get('title') or '').lower()
            if 'escudo' in title or 'logo' in title:
                it['image'] = f"imagens/teams/{slug}-logo.svg"
            elif 'foto' in title or 'photo' in title:
                it['image'] = f"imagens/teams/{slug}-photo.jpg"
            elif 'técnico' in title or 'tecnico' in title or 'coach' in title:
                it['image'] = f"imagens/teams/{slug}-coach.jpg"
            else:
                # default to player image by index
                it['image'] = f"imagens/teams/{slug}-player-{str(idx).zfill(2)}.jpg"

# write back
OUT = IN
with OUT.open('w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print('catalog.json updated: added code and image fields')
