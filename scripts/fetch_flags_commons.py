#!/usr/bin/env python3
import json, time, re, os
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'catalog.json'
OUT_FLAGS = ROOT / 'images' / 'teams'
OUT_FLAGS.mkdir(parents=True, exist_ok=True)

USER_AGENT = 'AlbumFlagFetcher/1.0 (https://example.local/)'

try:
    import requests
except Exception:
    requests = None


def http_get(url, params=None):
    headers = {'User-Agent': USER_AGENT}
    if requests:
        r = requests.get(url, params=params, headers=headers, timeout=30)
        r.raise_for_status()
        return r
    from urllib.request import Request, urlopen
    full = url
    if params:
        full = f"{url}?{urlencode(params)}"
    req = Request(full)
    req.add_header('User-Agent', USER_AGENT)
    return urlopen(req)


def search_commons_file(term):
    api = 'https://commons.wikimedia.org/w/api.php'
    params = {
        'action':'query','format':'json','list':'search','srsearch':term,'srnamespace':6,'srlimit':6
    }
    r = http_get(api, params=params)
    if requests:
        data = r.json()
    else:
        content = r.read()
        if isinstance(content, bytes): content = content.decode('utf-8')
        data = json.loads(content)
    return [h['title'] for h in data.get('query',{}).get('search',[])]


def get_image_url_from_commons(file_title):
    api = 'https://commons.wikimedia.org/w/api.php'
    params = {'action':'query','format':'json','titles':file_title,'prop':'imageinfo','iiprop':'url'}
    r = http_get(api, params=params)
    if requests:
        data = r.json()
    else:
        content = r.read()
        if isinstance(content, bytes): content = content.decode('utf-8')
        data = json.loads(content)
    pages = data.get('query',{}).get('pages',{})
    for p in pages.values():
        for ii in p.get('imageinfo',[]) if p.get('imageinfo') else []:
            return ii.get('url')
    return None


def download_url(url, path):
    try:
        headers = {'User-Agent': USER_AGENT, 'Referer': 'https://commons.wikimedia.org/', 'Accept': '*/*'}
        if requests:
            r = requests.get(url, headers=headers, stream=True, timeout=60)
            r.raise_for_status()
            with open(str(path)+'.tmp','wb') as f:
                for chunk in r.iter_content(8192):
                    if chunk: f.write(chunk)
        else:
            from urllib.request import Request, urlopen
            req = Request(url)
            for k,v in headers.items():
                req.add_header(k, v)
            r = urlopen(req)
            with open(str(path)+'.tmp','wb') as f:
                f.write(r.read())
        os.replace(str(path)+'.tmp', str(path))
        return True
    except Exception as e:
        print('download failed', url, e)
        try:
            if os.path.exists(str(path)+'.tmp'): os.remove(str(path)+'.tmp')
        except: pass
        return False


def slugify(v: str):
    import unicodedata
    if not v: return 'team'
    s = unicodedata.normalize('NFD', v)
    s = ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')
    s = re.sub(r'[^a-zA-Z0-9]+','-', s)
    return s.strip('-').lower() or 'team'


def main():
    data = json.loads(CATALOG.read_text(encoding='utf-8'))
    stickers = data.get('stickers', [])
    teams = sorted(set([s.get('team') or '' for s in stickers]))
    count = 0
    for team in teams:
        slug = slugify(team)
        out_svg = OUT_FLAGS / f"{slug}-flag.svg"
        if out_svg.exists():
            continue
        term = f"{team} flag" if team else 'flag'
        files = search_commons_file(term)
        time.sleep(0.3)
        url = None
        if files:
            for ft in files:
                u = get_image_url_from_commons(ft)
                if not u: continue
                if u.lower().endswith('.svg'):
                    url = u
                    break
            # if no svg found, try first available
            if not url and files:
                url = get_image_url_from_commons(files[0])
        if url and url.lower().endswith('.svg'):
            print('Downloading flag (svg) for', team, url)
            ok = download_url(url, out_svg)
            if ok:
                count += 1
        else:
            print('No SVG flag found for', team)
    print('Downloaded', count, 'SVG flags')

if __name__ == '__main__':
    main()
