#!/usr/bin/env python3
from pathlib import Path
import json
import unicodedata
from collections import defaultdict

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
    'Portugal': 'POR','RD do Congo': 'COD','RD Congo': 'COD','Uzbequistão': 'UZB','Colômbia': 'COL',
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
    data = json.loads(CATALOG.read_text(encoding='utf-8'))
    stickers = data.get('stickers', [])

    by_team = defaultdict(list)
    for s in stickers:
        by_team[s.get('team')].append(s)

    changed = 0
    for team, items in by_team.items():
        # sort by id
        try:
            items.sort(key=lambda x: int(x.get('id', 0)))
        except Exception:
            pass
        sigla = TEAM_SIGLAS.get(team) or slug(team or '')
        # locate country and foto
        country = None
        foto = None
        others = []
        for it in items:
            if it.get('title') == team:
                country = it
            elif it.get('title') == 'Foto oficial':
                foto = it
            else:
                others.append(it)
        # assign country code
        if country:
            new_code = f"{sigla} 1"
            if country.get('code') != new_code:
                country['code'] = new_code
                changed += 1
        # assign foto code
        if foto:
            new_code = f"{sigla} 13"
            if foto.get('code') != new_code:
                foto['code'] = new_code
                changed += 1
        # assign player positions: 2..12 then 14..
        # first 11 go to 2..12
        for i, player in enumerate(others):
            if i < 11:
                pos = 2 + i
            else:
                pos = 14 + (i - 11)
            new_code = f"{sigla} {pos}"
            if player.get('code') != new_code:
                player['code'] = new_code
                changed += 1

    if changed:
        CATALOG.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
        print(f'Updated {changed} sticker codes in catalog.json')
    else:
        print('No changes required')

if __name__ == '__main__':
    main()
