from PyPDF2 import PdfReader
import re, json, os

pdf_path = 'checklist-album-panini-mundial-2026.pdf'
out_path = 'catalog.json'

if not os.path.exists(pdf_path):
    print('ERROR: PDF not found:', pdf_path)
    raise SystemExit(1)

reader = PdfReader(pdf_path)
text = []
for p in reader.pages:
    try:
        text.append(p.extract_text() or '')
    except Exception:
        text.append('')
full = '\n'.join(text)

lines = [l.strip() for l in full.splitlines() if l.strip()]
items = []
for line in lines:
    m = re.match(r"^(\d{1,4})[\.\)\-\s]+(.+)$", line)
    if m:
        num = int(m.group(1))
        rest = m.group(2).strip()
        if ' - ' in rest:
            parts = rest.split(' - ')
            title = parts[0].strip()
            team = ' - '.join(parts[1:]).strip()
        else:
            parts = rest.split()
            if len(parts) >= 2 and parts[-1][0].isupper():
                team = parts[-1]
                title = ' '.join(parts[:-1])
            else:
                title = rest
                team = ''
        items.append({'id': num, 'title': title.strip(), 'team': team.strip()})

if not items:
    for line in lines:
        parts = re.split(r'\s{2,}|\t|,', line)
        if parts and re.match(r'^\d+$', parts[0].strip()):
            num = int(parts[0].strip())
            title = parts[1].strip() if len(parts) > 1 else ''
            team = parts[2].strip() if len(parts) > 2 else ''
            items.append({'id': num, 'title': title, 'team': team})

seen = set()
clean = []
for it in sorted(items, key=lambda x: x['id']):
    if it['id'] in seen: continue
    seen.add(it['id'])
    clean.append(it)

with open(out_path, 'w', encoding='utf-8') as f:
    json.dump({'source':'pdf-extract','count':len(clean),'stickers':clean}, f, ensure_ascii=False, indent=2)

with open('pdf_extracted_text.txt','w',encoding='utf-8') as f:
    f.write(full)

print('WROTE', out_path, 'with', len(clean), 'items')
