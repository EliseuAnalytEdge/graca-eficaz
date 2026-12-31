from pathlib import Path
from urllib.parse import urlsplit, unquote
import json, sys, xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
root=Path(sys.argv[1]).resolve()
errors=[]
signup = json.loads((root/'assets/newsletter.json').read_text(encoding='utf-8')).get('signup_url', '').strip()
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
        if soup.select_one('body a[href$="/feed.xml"], .site-header a[href*="instagram.com"]'):
            errors.append(f'{file.relative_to(root)} contém um link de RSS ou um Instagram no menu.')
        if not signup and soup.select_one('#ge-newsletter'):
            errors.append(f'{file.relative_to(root)} contém um convite de inscrição sem provedor.')
    if file == root/'index.html':
        catalog = soup.select('#articles .article h3 a')
        pages = soup.select('#ge-pages a')
        expected = (len(catalog) + 5) // 6 if len(catalog) > 6 else 0
        if len(pages) != expected or (pages and pages[0].get('aria-current') != 'page'):
            errors.append('Confira a quantidade de páginas e a página inicial do acervo.')
        for n, link in enumerate(pages, 1):
            path = f'publicacoes/pagina-{n}.html'
            if link.get_text(strip=True) != str(n) or link.get('href') != '/' + path:
                errors.append(f'Link inválido para a página {n}.')
            if (root/path).is_file():
                page = BeautifulSoup((root/path).read_text(encoding='utf-8'), 'html.parser')
                batch = [a['href'].lstrip('/') for a in page.select('.articles .article h3 a')]
                if batch != [a['href'].lstrip('/') for a in catalog[6*(n-1):6*n]]:
                    errors.append(f'As publicações de {path} diferem do acervo.')
    if file == root/'index.html' or soup.select_one('#article-body'):
        location = '.hero .ge-hero-actions' if file == root/'index.html' else '.actions'
        if (len(soup.select('#ge-install')) != 1 or
                not soup.select_one(location + ' button#ge-install[type="button"][hidden]') or
                len(soup.select('script[defer][src^="/assets/js/install.js?v="]')) != 1):
            errors.append(f'{file.relative_to(root)} deve ter um único botão de instalação e seu script.')
        if signup and [a.get('href') for a in soup.select('#ge-newsletter a')] != [signup]:
            errors.append(f'{file.relative_to(root)} precisa de um só link de inscrição válido.')
        if not soup.select_one('head link[type="application/rss+xml"][href="/feed.xml"]'):
            errors.append(f'{file.relative_to(root)} sem descoberta automática do feed.')
    if soup.select_one('#article-body'):
        source = soup.select_one('.print-credit #source-url')
        canonical = soup.select_one('link[rel="canonical"]')['href']
        if not source or source.get_text(strip=True) != canonical or not soup.select_one('.print-credit .copyright'):
            errors.append(f'{file.name} sem autoria ou endereço canônico na impressão.')
        suggestions = [urlsplit(a['href']).path for a in soup.select('#ge-series a, aside.related a')]
        if (len(set(suggestions)) != len(suggestions) or urlsplit(canonical).path in suggestions
                or len(soup.select('aside.related a')) > 2):
            errors.append(f'{file.name} contém recomendações repetidas ou em excesso.')
    for tag in soup.select('[href], [src]'):
        for attr in ('href','src'):
            value=tag.get(attr,''); url=urlsplit(value)
            if not value or url.scheme or url.netloc or not url.path: continue
            path=(root/unquote(url.path).lstrip('/') if url.path.startswith('/') else file.parent/unquote(url.path))
            if path.is_dir(): path=path/'index.html'
            if not path.is_file(): errors.append(f'{file.relative_to(root)}: {value}')
if errors: raise SystemExit('Falhas na verificação do site\n'+'\n'.join(errors))
print('Sitemap, links, aplicativo, feed, créditos de impressão e recomendações validados.')
