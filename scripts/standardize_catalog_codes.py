#!/usr/bin/env python3
from pathlib import Path
import json
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'catalog.json'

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

def slug(s: str) -> str:
    if not s:
        return 'UNK'
    s = unicodedata.normalize('NFD', s)
    s = ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')
    s = ''.join(ch if ch.isalnum() else '-' for ch in s)
    return s.strip('-').upper()[:3]

def main():
    if not CATALOG.exists():
        print('catalog.json not found')
        return
    data = json.loads(CATALOG.read_text(encoding='utf-8'))
    stickers = data.get('stickers') if isinstance(data, dict) else None
    if not isinstance(stickers, list):
        print('unexpected catalog format')
        return

    by_team = {}
    for s in stickers:
        team = s.get('team') or ''
        by_team.setdefault(team, []).append(s)

    changed = 0
    # desired per-team positions: 2..12 then 14..18 (1 reserved for country, 13 for team photo)
    preferred_positions = list(range(2, 13)) + list(range(14, 19))
    for team, items in by_team.items():
        # sort by id if possible
        try:
            items.sort(key=lambda x: int(x.get('id', 0)))
        except Exception:
            pass
        sigla = TEAM_SIGLAS.get(team) or slug(team)
        # assign preferred positions in order of appearance
        for idx, it in enumerate(items):
            if idx < len(preferred_positions):
                pos = preferred_positions[idx]
            else:
                pos = preferred_positions[-1] + (idx - len(preferred_positions) + 1)
            new_code = f"{sigla} {pos}"
            if it.get('code') != new_code:
                it['code'] = new_code
                changed += 1

    if changed:
        CATALOG.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
        print(f'Updated {changed} sticker codes in catalog.json')
    else:
        print('No changes required')

if __name__ == '__main__':
    main()
