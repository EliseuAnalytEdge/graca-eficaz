"""Generate RSS and add newsletter links without changing article content."""
from bs4 import BeautifulSoup as B
from datetime import datetime, timezone
from email.utils import format_datetime
from urllib.parse import urlsplit
import json
import xml.etree.ElementTree as E

def newsletter(root, base, cards):
    cfg=json.loads((root/'assets/newsletter.json').read_text())
    signup=cfg.get('signup_url','').strip()
    if signup and (urlsplit(signup).scheme!='https' or not urlsplit(signup).hostname):
        raise ValueError('newsletter signup_url deve ser HTTPS')
    E.register_namespace('atom','http://www.w3.org/2005/Atom')
    rss=E.Element('rss',version='2.0'); ch=E.SubElement(rss,'channel')
    def add(parent,key,value): E.SubElement(parent,key).text=value
    for key,value in [('title','Graça Eficaz'),('link',base+'/'),('description','Conhecer as Escrituras. Viver a Palavra.'),('language','pt-BR')]: add(ch,key,value)
    E.SubElement(ch,'{http://www.w3.org/2005/Atom}link',href=base+'/feed.xml',rel='self',type='application/rss+xml')
    for c in sorted(cards,key=lambda c:(c['data-date'],c.h3.a['href']),reverse=True):
        item=E.SubElement(ch,'item'); url=base+'/'+c.h3.a['href']; add(item,'title',c.h3.get_text(strip=True)); add(item,'link',url); add(item,'guid',url)
        desc=next((p.get_text(' ',strip=True) for p in c.find_all('p',recursive=False) if not set(p.get('class',[])) & {'reference','meta'}),'')
        add(item,'description',desc); add(item,'pubDate',format_datetime(datetime.fromisoformat(c['data-date']).replace(tzinfo=timezone.utc)))
    E.ElementTree(rss).write(root/'feed.xml',encoding='utf-8',xml_declaration=True)
    for f in [root/'index.html',*[root/c.h3.a['href'] for c in cards]]:
        s=B(f.read_text(encoding='utf-8'),'html.parser')
        for old in s.select('#ge-newsletter, #ge-rss'): old.decompose()
        s.head.append(s.new_tag('link',id='ge-rss',rel='alternate',type='application/rss+xml',title='Graça Eficaz — RSS',href='/feed.xml'))
        # O XML continua disponível para leitores de feeds, sem link no conteúdo.
        if signup:
            section = B(
                '<section id="ge-newsletter" class="ge-newsletter" aria-labelledby="ge-newsletter-title">'
                '<div><h2 id="ge-newsletter-title">Receba os próximos textos por e-mail</h2>'
                '<p></p></div></section>', 'html.parser'
            ).section
            section.p.string = ('Inscrição gratuita pelo follow.it. Cancele quando quiser.'
                                if urlsplit(signup).hostname == 'follow.it'
                                else 'Inscreva-se para receber as novidades do Graça Eficaz.')
            link = s.new_tag('a', href=signup, rel='noopener noreferrer', target='_blank',
                             attrs={'aria-label': 'Inscrever-se por e-mail (abre em nova aba)'})
            link.string = 'Inscrever-se'
            section.append(link)
            if f == root / 'index.html':
                s.select_one('#publicacoes').append(section)
            else:
                s.main.append(section)
        f.write_text(str(s), encoding='utf-8')
