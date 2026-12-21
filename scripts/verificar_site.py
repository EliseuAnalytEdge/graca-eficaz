from pathlib import Path
from urllib.parse import urlsplit, unquote
import sys, xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
root=Path(sys.argv[1]).resolve()
errors=[]
for loc in ET.parse(root/'sitemap.xml').getroot().iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc'):
    path=root/unquote(urlsplit(loc.text).path).lstrip('/')
    if path.is_dir(): path=path/'index.html'
    if not path.is_file(): errors.append(f'Sitemap: {loc.text}')
for file in root.rglob('*.html'):
    soup=BeautifulSoup(file.read_text(encoding='utf-8'),'html.parser')
    for tag in soup.select('[href], [src]'):
        for attr in ('href','src'):
            value=tag.get(attr,''); url=urlsplit(value)
            if not value or url.scheme or url.netloc or not url.path: continue
            path=(root/unquote(url.path).lstrip('/') if url.path.startswith('/') else file.parent/unquote(url.path))
            if path.is_dir(): path=path/'index.html'
            if not path.is_file(): errors.append(f'{file.relative_to(root)}: {value}')
if errors: raise SystemExit('Links inválidos:\n'+'\n'.join(errors))
print('Sitemap e links locais validados.')
