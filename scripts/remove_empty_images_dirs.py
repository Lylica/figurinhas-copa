#!/usr/bin/env python3
from pathlib import Path
root = Path(__file__).resolve().parents[1]
for base in ['images','imagens']:
    p = root / base
    if not p.exists():
        continue
    # remove empty subdirs deepest-first
    dirs = sorted([d for d in p.rglob('*') if d.is_dir()], key=lambda x: -len(str(x)))
    for d in dirs:
        try:
            if not any(d.iterdir()):
                d.rmdir()
                print('Removed', d)
        except Exception as e:
            print('Could not remove', d, e)
    # remove base if now empty
    try:
        if not any(p.iterdir()):
            p.rmdir()
            print('Removed', p)
    except Exception as e:
        print('Could not remove base', p, e)
