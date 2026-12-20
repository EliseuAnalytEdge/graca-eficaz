from pathlib import Path
from bs4 import BeautifulSoup as B
import subprocess,json,datetime,math,re,copy,xml.etree.ElementTree as E
from html import escape
root=Path(__file__).resolve().parents[1]; base='https://gracaeficaz.com.br'; home=root/'index.html'; h=B(home.read_text(),'html.parser'); listing=h.select_one('#articles'); template=B((root/'textos/como-a-igreja-cresce.html').read_text(),'html.parser')
for f in sorted((root/'originais').glob('*.docx')):
 m=f.with_suffix('.json'); assert m.exists(),f'Falta {m.name}'; d=json.loads(m.read_text()); slug=f.stem; assert re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*',slug); title=d['titulo']; ref=d['referencia']; cats=d['categorias']; date=d['data']; datetime.date.fromisoformat(date); book=d['livro']; desc=d['descricao']; assert cats and all(c in ['Estudos Bíblicos','Exposições Bíblicas','Dinheiro à Luz das Escrituras'] for c in cats)
 raw=subprocess.check_output(['pandoc',str(f),'-f','docx','-t','html5'],text=True); body=B(raw,'html.parser'); first=body.find(['h1','p']);
 if first and first.get_text(strip=True)==title: first.decompose()
 mins=max(1,math.ceil(len(body.get_text().split())/200)); s=copy.deepcopy(template); target=s.select_one('#article-body');target.clear();target.append(body);s.h1.string=title;s.select_one('article .eyebrow').string=' · '.join(cats);s.select_one('.reference').string=ref;s.select_one('article .meta').clear();s.select_one('article .meta').append(B(f'Por Eliseu Batista da Silva · <span id="reading-time">{mins} min de leitura</span> · <time datetime="{date}">{date}</time>','html.parser'));url=base+'/textos/'+slug+'.html';s.title.string=title+' | Graça Eficaz';s.select_one('link[rel=canonical]')['href']=url;s.select_one('#source-url').string=url
 for key,val in {'description':desc,'og:title':title,'og:description':desc,'og:url':url,'og:image':base+'/assets/img/og-image.png','twitter:title':title,'twitter:description':desc,'twitter:image':base+'/assets/img/og-image.png','article:published_time':date}.items():
  t=s.find('meta',attrs={'property':key}) or s.find('meta',attrs={'name':key});t['content']=val
 ld=s.select_one('script[type="application/ld+json"]'); data=json.loads(ld.string);data.update(headline=title,datePublished=date,mainEntityOfPage=url,articleSection=cats,image=base+'/assets/img/og-image.png');ld.string=json.dumps(data,ensure_ascii=False).replace('<','\\u003c');(root/'textos'/f'{slug}.html').write_text(str(s))
 for old in listing.select('.article'):
  if old.h3.a['href']==f'textos/{slug}.html':old.decompose()
 listing.append(B(f'<article class="article" data-category="{escape(" | ".join(cats))}" data-date="{date}" data-book="{escape(book)}"><span class="eyebrow">{escape(" · ".join(cats))}</span><h3><a href="textos/{slug}.html">{escape(title)}</a></h3><p class="reference">{escape(ref)}</p><p>{escape(desc)}</p><p class="meta"><time datetime="{date}">{date}</time> · {mins} min de leitura</p></article>','html.parser'))
 cards=listing.select('.article')
for c in sorted(listing.select('.article'),key=lambda c:c['data-date'],reverse=True):listing.append(c.extract())
books=h.select_one('#book');books.clear();books.append(B('<option value="">Todos os livros</option>','html.parser'))
for b in sorted({c['data-book'] for c in listing.select('.article')}):books.append(B(f'<option>{escape(b)}</option>','html.parser'))
home.write_text(str(h)); ns='http://www.sitemaps.org/schemas/sitemap/0.9';E.register_namespace('',ns); tree=E.Element('{'+ns+'}urlset');
for path in ['',*[c.h3.a['href'] for c in listing.select('.article')]]: E.SubElement(E.SubElement(tree,'{'+ns+'}url'),'{'+ns+'}loc').text=base+'/'+path
E.ElementTree(tree).write(root/'sitemap.xml',encoding='utf-8',xml_declaration=True)
for c in listing.select('.article'):
 f=root/c.h3.a['href'];s=B(f.read_text(),'html.parser');aside=s.select_one('.related');aside.clear();aside.append(B('<h2>Leia também</h2>','html.parser'))
 for other in [x for x in listing.select('.article') if x is not c][:3]:aside.append(B(f'<p><a href="../{other.h3.a["href"]}">{escape(other.h3.get_text())}</a></p>','html.parser'))
 f.write_text(str(s))
