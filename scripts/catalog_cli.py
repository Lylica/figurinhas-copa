#!/usr/bin/env python3
"""Unified catalog management CLI.

Usage:
  python scripts/catalog_cli.py <command> [args...]

Commands:
  normalize          Run normalize_merge_teams.py
  standardize        Run standardize_catalog_codes_fixed.py
  fetch-flags        Run fetch_flags_commons.py (download SVG flags)
  fetch-images       Run fetch_wikimedia_images.py (download player images)
  list-teams         Run list_teams.py
  check              Run check_catalog_issues.py
  download-flag URL OUTPATH
                     Download single flag SVG to OUTPATH

This CLI delegates to the existing scripts in the `scripts/` folder.
"""
import sys
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'scripts'

def run_script(name, *args):
    path = SCRIPTS / name
    if not path.exists():
        print('Missing script', path)
        return 2
    cmd = [sys.executable, str(path)] + list(args)
    return subprocess.call(cmd)

def download_flag(url, outpath):
    # simple inline downloader using standard libs to avoid extra helpers
    import urllib.request
    headers = { 'User-Agent': 'AlbumFlagFetcher/1.0', 'Referer': 'https://commons.wikimedia.org/' }
    req = urllib.request.Request(url, headers=headers)
    out = Path(outpath)
    out.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(req, timeout=30) as r, open(out.with_suffix('.tmp'), 'wb') as f:
        f.write(r.read())
    out.replace(out.with_suffix('.tmp'))
    print('Wrote', out)
    return 0

def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    cmd = argv[1]
    if cmd == 'normalize':
        return run_script('normalize_merge_teams.py')
    if cmd == 'standardize':
        return run_script('standardize_catalog_codes_fixed.py')
    if cmd == 'fetch-flags':
        return run_script('fetch_flags_commons.py')
    if cmd == 'fetch-images':
        return run_script('fetch_wikimedia_images.py')
    if cmd == 'list-teams':
        return run_script('list_teams.py')
    if cmd == 'check':
        return run_script('check_catalog_issues.py')
    if cmd == 'download-flag':
        if len(argv) < 4:
            print('Usage: download-flag URL OUTPATH')
            return 2
        return download_flag(argv[2], argv[3])
    print('Unknown command', cmd)
    return 2

if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
