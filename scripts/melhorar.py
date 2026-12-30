from bs4 import BeautifulSoup as B
import json, xml.etree.ElementTree as E
from hashlib import sha256
from pathlib import Path

def enhance(root, base, cards, books_of, cats_of, passage):
    dates={c.h3.a['href']:c['data-date'] for c in cards}
    # Uma publicação pode ser aberta em uma aba ou na janela do aplicativo.
    # Nenhum HTML público deve trazer a lista ou o atalho de leituras pessoais.
    def versioned(path):
        digest = sha256((root / path).read_bytes()).hexdigest()[:12]
        return f'/{path}?v={digest}'
    reading = versioned('assets/js/reading.js')
    stylesheet = versioned('assets/css/style.css')
    for f in root.rglob('*.html'):
        s=B(f.read_text(encoding='utf-8'),'html.parser')
        if not s.select_one('.site-header'): continue
        for old in s.select('#ge-enhancements, #ge-saved-link, #ge-series, link[rel="manifest"]'):
            old.decompose()
        if f == root / 'index.html':
            for old in s.select('section#salvos'):
                old.decompose()
        for link in s.select('link[rel="stylesheet"]'):
            if link.get('href', '').split('?')[0].endswith('assets/css/style.css'):
                link['href'] = stylesheet
        s.head.append(s.new_tag('link', rel='manifest', href='/assets/manifest.webmanifest'))
        s.head.append(s.new_tag('script',src=reading,id='ge-enhancements',defer=''))
        rel=f.relative_to(root).as_posix()
        if rel in dates:
            c=next(x for x in cards if x.h3.a['href']==rel)
            aside=s.select_one('.related'); nav=B('<nav id="ge-series" class="ge-series" aria-label="Sequência bíblica"></nav>','html.parser').nav
            if 'Exposições Bíblicas' in cats_of(c):
                for book in books_of(c):
                    if not passage(c,book): continue
                    group=sorted([x for x in cards if 'Exposições Bíblicas' in cats_of(x) and book in books_of(x) and passage(x,book)],key=lambda x:(passage(x,book),x['data-date'],x.h3.a['href']))
                    i=next(i for i,x in enumerate(group) if x.h3.a['href']==rel)
                    if len(group)<2: continue
                    heading=s.new_tag('h2'); heading.string='Continue em '+book; nav.append(heading)
                    for j,label in [(i-1,'← Exposição anterior'),(i+1,'Próxima exposição →')]:
                        if 0<=j<len(group):
                            x=group[j]; a=s.new_tag('a',href='/'+x.h3.a['href']); a.string=label+': '+x.h3.get_text(); nav.append(a)
            if nav.contents: aside.insert_before(nav)
            ld=s.select_one('script[type="application/ld+json"]')
            if ld:
                data=json.loads(ld.string); data.update(inLanguage='pt-BR',description=s.select_one('meta[name=description]')['content'],url=base+'/'+rel); ld.string=json.dumps(data,ensure_ascii=False).replace('<','\\u003c')
            for key,val in [('article:author','Eliseu Batista da Silva'),('article:section',c['data-category'].split(' | ')[0])]:
                t=s.find('meta',property=key) or s.new_tag('meta',property=key); t['content']=val
                if not t.parent:s.head.append(t)
        f.write_text(str(s),encoding='utf-8')
    ns='http://www.sitemaps.org/schemas/sitemap/0.9'; tree=E.parse(root/'sitemap.xml')
    for u in tree.getroot():
        loc=u.find('{'+ns+'}loc').text; rel=loc.removeprefix(base+'/')
        if rel in dates: E.SubElement(u,'{'+ns+'}lastmod').text=dates[rel]
    tree.write(root/'sitemap.xml',encoding='utf-8',xml_declaration=True)
