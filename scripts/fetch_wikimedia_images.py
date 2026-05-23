#!/usr/bin/env python3
"""Download player and team images from Wikimedia Commons/Wikipedia.

Usage:
  python scripts/fetch_wikimedia_images.py

This script reads `catalog.json`, searches Commons for each player/team image,
downloads found images into `images/players/` or `images/teams/flags/`, and
updates the `image` field for the sticker in `catalog.json`.

It prefers files from Commons (file namespace). If none found, it falls back
to searching Wikipedia pages for a page image.

Be mindful of rate limits; this script waits briefly between queries.
"""
import json
import os
import re
import time
from pathlib import Path
from urllib.parse import quote_plus

try:
    import requests
except Exception:
    requests = None

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'catalog.json'
OUT_PLAYERS = ROOT / 'imagens' / 'players'
OUT_FLAGS = ROOT / 'imagens' / 'teams'
OUT_PLAYERS.mkdir(parents=True, exist_ok=True)
OUT_FLAGS.mkdir(parents=True, exist_ok=True)

USER_AGENT = 'AlbumFetcher/1.0 (https://example.local/)'

def http_get(url, params=None, stream=False):
    if requests:
        headers = {'User-Agent': USER_AGENT}
        r = requests.get(url, params=params, headers=headers, stream=stream, timeout=30)
        r.raise_for_status()
        return r
    # fallback
    from urllib.request import Request, urlopen
    from urllib.parse import urlencode
    full = url
    if params:
        full = f"{url}?{urlencode(params)}"
    req = Request(full)
    req.add_header('User-Agent', USER_AGENT)
    return urlopen(req)

def search_commons_file(term):
    # Search file namespace (6) in Commons
    api = 'https://commons.wikimedia.org/w/api.php'
    params = {
        'action': 'query', 'format': 'json', 'list': 'search', 'srsearch': term,
        'srnamespace': 6, 'srlimit': 5
    }
    r = http_get(api, params=params)
    if requests:
        data = r.json()
    else:
        content = r.read()
        if isinstance(content, bytes):
            content = content.decode('utf-8')
        data = json.loads(content)
    hits = data.get('query', {}).get('search', [])
    return [h['title'] for h in hits]

def get_image_url_from_commons(file_title):
    api = 'https://commons.wikimedia.org/w/api.php'
    params = {'action': 'query', 'format': 'json', 'titles': file_title, 'prop': 'imageinfo', 'iiprop': 'url'}
    r = http_get(api, params=params)
    if requests:
        data = r.json()
    else:
        content = r.read()
        if isinstance(content, bytes):
            content = content.decode('utf-8')
        data = json.loads(content)
    pages = data.get('query', {}).get('pages', {})
    for p in pages.values():
        for ii in p.get('imageinfo', []) if p.get('imageinfo') else []:
            return ii.get('url')
    return None

def search_wikipedia_page_image(name, lang='en'):
    # search Wikipedia for page and then get pageimage original
    api = f'https://{lang}.wikipedia.org/w/api.php'
    params = {'action': 'query', 'format': 'json', 'list': 'search', 'srsearch': name, 'srlimit': 3}
    r = http_get(api, params=params)
    if requests:
        data = r.json()
    else:
        content = r.read()
        if isinstance(content, bytes):
            content = content.decode('utf-8')
        data = json.loads(content)
    hits = data.get('query', {}).get('search', [])
    for h in hits:
        title = h['title']
        # get page image
        params2 = {'action': 'query', 'format': 'json', 'titles': title, 'prop': 'pageimages', 'piprop': 'original'}
        r2 = http_get(api, params=params2)
        if requests:
            d2 = r2.json()
        else:
            content2 = r2.read()
            if isinstance(content2, bytes):
                content2 = content2.decode('utf-8')
            d2 = json.loads(content2)
        pages = d2.get('query', {}).get('pages', {})
        for p in pages.values():
            if 'original' in p:
                return p['original']['source']
    return None

def download_url(url, path):
    try:
        r = http_get(url, stream=True)
        # determine extension from url
        ext = Path(url.split('?')[0]).suffix or '.jpg'
        temp = str(path) + '.tmp'
        if requests:
            with open(temp, 'wb') as f:
                for chunk in r.iter_content(8192):
                    if chunk:
                        f.write(chunk)
        else:
            with open(temp, 'wb') as f:
                f.write(r.read())
        os.replace(temp, path)
        return True
    except Exception as e:
        print('download failed', url, e)
        return False

def slugify(v: str):
    import unicodedata
    if not v:
        return 'team'
    s = unicodedata.normalize('NFD', v)
    s = ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')
    s = re.sub(r'[^a-zA-Z0-9]+', '-', s)
    return s.strip('-').lower() or 'team'

def main():
    data = json.loads(CATALOG.read_text(encoding='utf-8'))
    stickers = data.get('stickers')
    if not stickers:
        print('No stickers found')
        return

    by_team = {}
    for s in stickers:
        team = s.get('team') or ''
        by_team.setdefault(team, []).append(s)

    updated = 0
    for team, items in by_team.items():
        slug = slugify(team)
        # try to fetch team flag once
        flag_path = OUT_FLAGS / f"{slug}-flag.svg"
        if not flag_path.exists():
            term = f"{team} flag" if team else 'flag'
            files = search_commons_file(term)
            time.sleep(0.3)
            url = None
            if files:
                url = get_image_url_from_commons(files[0])
            if url:
                print('Downloading flag for', team, url)
                download_url(url, flag_path)
                time.sleep(0.3)

        # process player-like titles in this team
        for idx, it in enumerate(items, start=1):
            title = (it.get('title') or '')
            low = title.lower()
            # heuristics: skip titles that are clearly non-player (Escudo, Foto, Extra, Técnico)
            if any(k in low for k in ('escudo','foto','extra','técnico','tecnico','foto oficial')):
                continue

            # build output filename
            code = it.get('code') or f"{team[:3].upper()[:3]}-{str(idx).zfill(3)}"
            out_fn = OUT_PLAYERS / f"{slug}-player-{str(idx).zfill(2)}.jpg"
            if out_fn.exists():
                # update catalog path
                it['image'] = str(Path('imagens') / 'players' / out_fn.name).replace('\\','/')
                continue

            # search Commons for file
            q = f"{title} {team}"
            files = search_commons_file(q)
            time.sleep(0.4)
            image_url = None
            if files:
                for ftitle in files:
                    url = get_image_url_from_commons(ftitle)
                    if url:
                        image_url = url
                        break
                    time.sleep(0.2)

            # fallback to Wikipedia page image
            if not image_url:
                image_url = search_wikipedia_page_image(f"{title} {team}")
                time.sleep(0.4)

            if image_url:
                print('Found image for', title, '->', image_url)
                ok = download_url(image_url, out_fn)
                if ok:
                    it['image'] = str(Path('images') / 'players' / out_fn.name).replace('\\','/')
                    updated += 1
                time.sleep(0.3)
            else:
                print('No image found for', title)

    if updated:
        with open(CATALOG, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print('Updated catalog.json with', updated, 'images')
    else:
        print('No images downloaded')

if __name__ == '__main__':
    main()
