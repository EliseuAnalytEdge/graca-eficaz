from pathlib import Path
from urllib.parse import urlsplit, unquote
import json, sys, xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
root=Path(sys.argv[1]).resolve()
errors=[]
manifest_path = '/assets/manifest.webmanifest'
manifest = json.loads((root / manifest_path.lstrip('/')).read_text(encoding='utf-8'))
if manifest.get('display') != 'standalone' or manifest.get('start_url') != '/':
    errors.append('Verifique o modo de abertura do aplicativo.')
for size in (192, 512):
    icon = next((i for i in manifest.get('icons', []) if i.get('sizes') == f'{size}x{size}'), {})
    image = root / icon.get('src', '').lstrip('/')
    if not image.is_file() or image.read_bytes()[16:24] != size.to_bytes(4, 'big') * 2:
        errors.append(f'Ícone PNG inválido ou ausente para {size}px.')
for loc in ET.parse(root/'sitemap.xml').getroot().iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc'):
    path=root/unquote(urlsplit(loc.text).path).lstrip('/')
    if path.is_dir(): path=path/'index.html'
    if not path.is_file(): errors.append(f'Sitemap: {loc.text}')
for file in root.rglob('*.html'):
    soup=BeautifulSoup(file.read_text(encoding='utf-8'),'html.parser')
    if soup.select_one('.site-header'):
        if soup.select_one('#ge-saved-link, #ge-saved-list, a[href$="#salvos"]'):
            errors.append(f'{file.relative_to(root)} contém navegação pessoal no HTML público.')
        if [t.get('href') for t in soup.select('link[rel="manifest"]')] != [manifest_path]:
            errors.append(f'{file.relative_to(root)} precisa de um único manifesto do aplicativo.')
    for tag in soup.select('[href], [src]'):
        for attr in ('href','src'):
            value=tag.get(attr,''); url=urlsplit(value)
            if not value or url.scheme or url.netloc or not url.path: continue
            path=(root/unquote(url.path).lstrip('/') if url.path.startswith('/') else file.parent/unquote(url.path))
            if path.is_dir(): path=path/'index.html'
            if not path.is_file(): errors.append(f'{file.relative_to(root)}: {value}')
if errors: raise SystemExit('Links inválidos:\n'+'\n'.join(errors))
print('Sitemap e links locais validados.')
