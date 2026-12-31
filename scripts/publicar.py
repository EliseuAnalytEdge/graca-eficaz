from pathlib import Path
from bs4 import BeautifulSoup as B
import subprocess,json,datetime,math,re,unicodedata,xml.etree.ElementTree as E
from html import escape
root=Path(__file__).resolve().parents[1]; base='https://gracaeficaz.com.br'; home=root/'index.html'; h=B(home.read_text(),'html.parser'); listing=h.select_one('#articles'); template=B((root/'textos/como-a-igreja-cresce.html').read_text(),'html.parser')
categories=['Exposições Bíblicas','Teologia','Vida Cristã','Dinheiro']
aliases={'Estudos Bíblicos':'Teologia','Dinheiro à Luz das Escrituras':'Dinheiro'}
def norm(x): return ''.join(c for c in unicodedata.normalize('NFD',x.casefold()) if not unicodedata.combining(c)).strip()
def slugify(x): return re.sub(r'[^a-z0-9]+','-',norm(x)).strip('-')
ot='Gênesis|Êxodo|Levítico|Números|Deuteronômio|Josué|Juízes|Rute|1 Samuel|2 Samuel|1 Reis|2 Reis|1 Crônicas|2 Crônicas|Esdras|Neemias|Ester|Jó|Salmos|Provérbios|Eclesiastes|Cânticos|Isaías|Jeremias|Lamentações|Ezequiel|Daniel|Oseias|Joel|Amós|Obadias|Jonas|Miqueias|Naum|Habacuque|Sofonias|Ageu|Zacarias|Malaquias'.split('|')
nt='Mateus|Marcos|Lucas|João|Atos|Romanos|1 Coríntios|2 Coríntios|Gálatas|Efésios|Filipenses|Colossenses|1 Tessalonicenses|2 Tessalonicenses|1 Timóteo|2 Timóteo|Tito|Filemom|Hebreus|Tiago|1 Pedro|2 Pedro|1 João|2 João|3 João|Judas|Apocalipse'.split('|')
assert len(ot)==39 and len(nt)==27
canonical_books = {norm(name): name for name in ot + nt}
def read_books(data, filename):
 raw = data.get('livros', data.get('livro'))
 if isinstance(raw, str): raw = [raw]
 if not isinstance(raw, list) or not raw:
  raise ValueError(f'{filename}: informe pelo menos um livro bíblico')
 result = []
 for item in raw:
  name = canonical_books.get(norm(item)) if isinstance(item, str) else None
  if not name: raise ValueError(f'{filename}: livro bíblico inválido {item!r}')
  if name not in result: result.append(name)
 return result

def books_of(card):
 return [item.strip() for item in card['data-book'].split('|') if item.strip()]

for f in sorted((root/'originais').glob('*.docx')):
 m=f.with_suffix('.json'); assert m.exists(),f'Falta {m.name}'; d=json.loads(m.read_text()); slug=f.stem; assert re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*',slug); title=d['titulo']; ref=d['referencia']; cats=[aliases.get(c,c) for c in d['categorias']]; date=d['data']; datetime.date.fromisoformat(date); book=' | '.join(read_books(d, m.name)); desc=d['descricao']; assert cats and all(c in categories for c in cats)
 raw=subprocess.check_output(['pandoc',str(f),'-f','docx','-t','html5'],text=True); body=B(raw,'html.parser'); first=body.find(['h1','p']);
 if first and ' '.join(first.get_text().split())==' '.join(title.split()): first.decompose()
 mins=max(1,math.ceil(len(body.get_text().split())/200)); s=B((root/'textos'/f'{slug}.html').read_text(),'html.parser') if (root/'textos'/f'{slug}.html').exists() else B(str(template),'html.parser'); target=s.select_one('#article-body');target.clear();target.append(body);s.h1.string=title;s.select_one('article .eyebrow').string=' · '.join(cats);s.select_one('.reference').string=ref;s.select_one('article .meta').clear();s.select_one('article .meta').append(B(f'Por Eliseu Batista da Silva · <span id="reading-time">{mins} min de leitura</span> · <time datetime="{date}">{date}</time>','html.parser'));url=base+'/textos/'+slug+'.html';s.title.string=title+' | Graça Eficaz';s.select_one('link[rel=canonical]')['href']=url;s.select_one('#source-url').string=url
 for key,val in {'description':desc,'og:title':title,'og:description':desc,'og:url':url,'og:image':base+'/assets/img/og-image.png','twitter:title':title,'twitter:description':desc,'twitter:image':base+'/assets/img/og-image.png','article:published_time':date}.items():
  t=s.find('meta',attrs={'property':key}) or s.find('meta',attrs={'name':key});t['content']=val
 ld=s.select_one('script[type="application/ld+json"]'); data=json.loads(ld.string);data.update(headline=title,datePublished=date,mainEntityOfPage=url,articleSection=cats,image=base+'/assets/img/og-image.png');ld.string=json.dumps(data,ensure_ascii=False).replace('<','\\u003c');(root/'textos'/f'{slug}.html').write_text(str(s))
 themes=escape(' | '.join(d.get('temas',[])))
 for old in listing.select('.article'):
  if old.h3.a['href']==f'textos/{slug}.html':old.decompose()
 listing.append(B(f'<article class="article" data-category="{escape(" | ".join(cats))}" data-date="{date}" data-book="{escape(book)}" data-themes="{themes}"><span class="eyebrow">{escape(" · ".join(cats))}</span><h3><a href="textos/{slug}.html">{escape(title)}</a></h3><p class="reference">{escape(ref)}</p><p>{escape(desc)}</p><p class="meta"><time datetime="{date}">{date}</time> · {mins} min de leitura</p></article>','html.parser'))
 cards=listing.select('.article')
for c in sorted(listing.select('.article'),key=lambda c:c['data-date'],reverse=True):listing.append(c.extract())
books=h.select_one('#book');books.clear();books.append(B('<option value="">Todos os livros</option>','html.parser'))
for b in sorted({name for c in listing.select('.article') for name in books_of(c)}):books.append(B(f'<option>{escape(b)}</option>','html.parser'))
# Normalize legacy cards and build the complete catalog.
cards=listing.select('.article')
manual={'a-contribuicao-na-igreja-local':['Contribuição','Generosidade','Igreja local'], 'como-a-igreja-cresce':['Dons espirituais','Igreja local','Edificação'], 'o-valor-das-coisas-e-dos-dons':['Amor','Dons espirituais','Fé','Boas obras','Igreja local']}
for c in cards:
 cats=[aliases.get(x.strip(),x.strip()) for x in c['data-category'].split('|')]; c['data-category']=' | '.join(cats); c.select_one('.eyebrow').string=' · '.join(cats)
 if not c.get('data-themes'): c['data-themes']=' | '.join(manual.get(Path(c.h3.a['href']).stem,[]))
filter=h.select_one('#filter'); filter.clear(); filter.append(B('<option value="">Todas as categorias</option>','html.parser'))
for cat in categories: filter.append(B(f'<option>{escape(cat)}</option>','html.parser'))
def parts(c): return {norm(x) for x in c.get('data-themes','').split('|') if x.strip()}
def cats_of(c): return set(x.strip() for x in c['data-category'].split('|'))
def passage(c, book):
 refs=c.select_one('.reference').get_text().split(';')
 pattern=r'^'+re.escape(book)+r'(?=\s|[0-9])'
 ref=next((r.strip() for r in refs if re.match(pattern,r.strip(),re.I)), '')
 tail=re.sub(pattern, '',ref,flags=re.I).strip(); m=re.fullmatch(r'(\d+)(?:[.:](\d+)(?:[–—-](\d+)(?:[.:](\d+))?)?)?',tail)
 if not m:return None
 ch,a,b,end=m.groups(); return int(ch),int(a or 1),int(b if b and not end else a or 999)
def score(a,b):
 n=0
 for book in set(books_of(a)) & set(books_of(b)):
  n=max(n,20); x,y=passage(a,book),passage(b,book)
  if x and y and x[0]==y[0]: n=max(n,50 if max(x[1],y[1])<=min(x[2],y[2]) else 30)
 return n+10*min(3,len(parts(a)&parts(b)))+5*len(cats_of(a)&cats_of(b))
paths=[]
# Static archive pages with crawlable links; home retains full catalog for filtering.
nav=h.select_one('#archive-links')
if nav: nav.decompose()
for old in h.select('#ge-pages'): old.decompose()
nav=B('<section id="archive-links" aria-labelledby="archive-title"><h2 id="archive-title">Explore o acervo</h2><p class="muted">Encontre estudos e reflexões sobre as Escrituras.</p><h3>Categorias</h3><div class="catalog-grid" id="archive-categories"></div><h3>Livros bíblicos</h3><div id="archive-books"></div></section>','html.parser').section; listing.insert_after(nav)

def archive(path,title,items):
 paths.append(path); dest=root/path; dest.parent.mkdir(exist_ok=True)
 page=B(str(h),'html.parser'); page.title.string=title+' | Graça Eficaz'; url=base+'/'+path
 page.select_one('link[rel=canonical]')['href']=url
 for t in page.select('meta[property="og:url"]'): t['content']=url
 for t in page.select('meta[property="og:title"],meta[name="twitter:title"]'): t['content']=title+' | Graça Eficaz'
 for t in page.select('meta[name="description"],meta[property="og:description"],meta[name="twitter:description"]'): t['content']=title+' — publicações do Graça Eficaz.'
 for t in page.select('script[type="application/ld+json"]'): t.decompose()
 main=page.select_one('main'); main.clear(); section=B('<section class="wrap section"><a href="/index.html#publicacoes">← Todas as publicações</a><h1></h1><div class="articles"></div></section>','html.parser'); section.h1.string=title
 for c in items: section.select_one('.articles').append(B(str(c),'html.parser').article)
 main.append(section)
 for t in page.select('[href], [src]'):
  for attr in ('href','src'):
   v=t.get(attr,'')
   if v.startswith(('assets/','textos/','index.html')): t[attr]='/'+v
   elif v=='#contato':t[attr]='/index.html#contato'
 dest.write_text(str(page),encoding='utf-8')
# Canonical order of the 66 books; only existing archives receive links.
book_groups={}
for card in cards:
 for book in books_of(card): book_groups.setdefault(book, []).append(card)
book_groups=dict(sorted(book_groups.items()))
book_paths={}
for name,items in book_groups.items():
 path='livros/'+slugify(name)+'.html'; archive(path,name,items); book_paths[name]=path

def tile(name,count,path=None,symbol='▤',description=None,*,biblical=False):
 tag='a' if path else 'div'; href=f' href="/{escape(path)}"' if path else ''; cls='catalog-tile' if path else 'catalog-tile catalog-empty'; detail=description or (f'{count} publicação' if count==1 else f'{count} publicações' if count else 'Sem publicações')
 if biblical:
  badge=f'<span class="book-count" aria-hidden="true">{count}</span>' if count else ''
  return B(f'<{tag} class="{cls}"{href}><span class="book-title">{escape(name)}</span>{badge}<span class="book-detail">{escape(detail)}</span></{tag}>','html.parser')
 return B(f'<{tag} class="{cls}"{href}><span class="catalog-icon" aria-hidden="true">{symbol}</span><span><strong>{escape(name)}</strong><small>{escape(detail)}</small></span>'+('<span class="catalog-arrow" aria-hidden="true">›</span>' if path else '')+f'</{tag}>','html.parser')
for cat,symbol in zip(categories,['▤','◇','♡','◈']):
 items=[c for c in cards if cat in cats_of(c)]; path='categorias/'+slugify(cat)+'.html' if items else None
 if path: archive(path,cat,items)
 nav.select_one('#archive-categories').append(tile(cat,len(items),path,symbol))
nav.select_one('#archive-books').append(tile('Explore a Bíblia',len(book_groups),'livros/index.html','▤','Publicações organizadas por livro bíblico'))
archive('livros/index.html','Livros da Bíblia',[])
dest=root/'livros/index.html'; page=B(dest.read_text(),'html.parser'); section=page.select_one('main section'); section.select_one('.articles').decompose(); section.append(B('<p class="muted">Publicações organizadas na ordem bíblica. Selecione um livro disponível.</p>','html.parser'))
used=set()
for label,names in [('Antigo Testamento',ot),('Novo Testamento',nt)]:
 heading=page.new_tag('h2',attrs={'class':'catalog-testament'}); heading.string=label; section.append(heading); grid=page.new_tag('div',attrs={'class':'catalog-grid bible-grid'}); section.append(grid)
 for name in names:
  match=next((b for b in book_groups if norm(b)==norm(name)),None)
  if match: used.add(match)
  grid.append(tile(name,len(book_groups[match]) if match else 0,book_paths.get(match),biblical=True))
# Preserve access to metadata spellings outside the canonical list.
if set(book_groups)-used:
 heading=page.new_tag('h2'); heading.string='Outras referências'; section.append(heading); grid=page.new_tag('div',attrs={'class':'catalog-grid bible-grid'}); section.append(grid)
 for name in sorted(set(book_groups)-used): grid.append(tile(name,len(book_groups[name]),book_paths[name],biblical=True))
dest.write_text(str(page),encoding='utf-8')
page_size=6
listing['data-page-size']=str(page_size)
if len(cards)>page_size:
 pages=h.new_tag('nav',attrs={'class':'archive-pages','aria-label':'Arquivo de publicações'})
 for i in range(0,len(cards),page_size):
  number=i//page_size+1
  path=f'publicacoes/pagina-{number}.html'
  archive(path,f'Publicações — página {number}',cards[i:i+page_size])
  a=h.new_tag('a',href=path); a.string=f'Página {number}'; pages.append(a)
 # Os links funcionam também sem JavaScript. A busca continua tendo o acervo inteiro.
 pager=h.new_tag('nav', id='ge-pages', attrs={'aria-label':'Páginas de publicações'})
 pager.append('Página')
 for number, item in enumerate(pages.select('a'), 1):
  link=h.new_tag('a',href='/'+item['href'],attrs={'aria-label':item.string})
  link.string=str(number)
  if number==1: link['aria-current']='page'
  pager.append(link)
 listing.insert_after(pager)
 # Link all static archive pages to one another.
 for path in [x for x in paths if x.startswith('publicacoes/')]:
  dest=root/path; page=B(dest.read_text(),'html.parser'); links=B(str(pages),'html.parser').nav
  for a in links.select('a'):
   if a['href']==path: a['aria-current']='page'
   a['href']='/'+a['href']
  page.select_one('main section').append(links); dest.write_text(str(page),encoding='utf-8')
else:
 # Keep the previously published URL working, but do not list it in the sitemap.
 dest=root/'publicacoes/pagina-1.html'; dest.parent.mkdir(exist_ok=True)
 dest.write_text('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=/index.html#publicacoes"><title>Publicações | Graça Eficaz</title></head><body><a href="/index.html#publicacoes">Todas as publicações</a></body></html>',encoding='utf-8')
for c in cards:
 f=root/c.h3.a['href']; s=B(f.read_text(),'html.parser'); s.select_one('article .eyebrow').string=' · '.join(c['data-category'].split(' | ')); ld=s.select_one('script[type="application/ld+json"]')
 if ld:
  data=json.loads(ld.string); data['articleSection']=c['data-category'].split(' | '); data['keywords']=list(sorted(parts(c))); ld.string=json.dumps(data,ensure_ascii=False).replace('<','\\u003c')
 f.write_text(str(s),encoding='utf-8')
home.write_text(str(h),encoding='utf-8'); ns='http://www.sitemaps.org/schemas/sitemap/0.9'; E.register_namespace('',ns); tree=E.Element('{'+ns+'}urlset')
for path in ['',*[c.h3.a['href'] for c in cards],*paths]: E.SubElement(E.SubElement(tree,'{'+ns+'}url'),'{'+ns+'}loc').text=base+'/'+path
E.ElementTree(tree).write(root/'sitemap.xml',encoding='utf-8',xml_declaration=True)

# Melhorias permanentes, reaplicadas a cada publicação.
from melhorar import enhance
enhance(root, base, cards, books_of, cats_of, passage, score)

from newsletter import newsletter
newsletter(root, base, cards)
