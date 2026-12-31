"""Componentes comuns e navegação gerados para o site inteiro."""
import json
import xml.etree.ElementTree as E
from hashlib import sha256
from bs4 import BeautifulSoup as B


def header_and_footer(s, terms, home):
    for link in s.select('.site-header a[href*="instagram.com"]'):
        link.decompose()
    # Na página inicial as âncoras não devem recarregar a página nem perder filtros.
    for link in s.select('.site-header a[href], .backlink[href], main > section > a[href]'):
        destination, _, anchor = link['href'].partition('#')
        if destination in ('', 'index.html', '/index.html', '../index.html', '/'):
            if anchor in ('publicacoes', 'contato', 'sobre'):
                link['href'] = ('#' if home else '/#') + anchor
            elif not anchor:
                link['href'] = '/'
    theme = s.select_one('#theme')
    theme.clear()
    theme['aria-label'] = 'Tema escuro'
    theme['title'] = 'Alternar tema'

    footer = s.select_one('.site-footer .wrap')
    footer.clear()
    owner = s.new_tag('span')
    owner.string = '© Eliseu Batista da Silva'
    footer.append(owner)
    details = s.new_tag('details')
    summary = s.new_tag('summary')
    summary.string = 'Uso dos textos'
    details.append(summary)
    notice = s.new_tag('p')
    notice.string = terms
    details.append(notice)
    footer.append(details)


def contact(s):
    # Aproveitar os destinos atuais para que a edição de contato continue no HTML.
    contact_area = s.select_one('#contato')
    mail = contact_area.select_one('a[href^="mailto:"]').extract()
    instagram = contact_area.select_one('a[href*="instagram.com"]').extract()
    for link in s.select('#sobre a[href="#contato"], #sobre a[href*="instagram.com"]'):
        sibling = link.next_sibling
        if sibling and str(sibling).strip() == '·':
            sibling.extract()
        link.decompose()
    contact_area.clear()
    invitation = s.new_tag('div')
    heading = s.new_tag('h2')
    heading.string = 'Contato'
    invitation.append(heading)
    text = s.new_tag('p')
    text.string = 'Tem uma dúvida ou sugestão sobre um texto?'
    invitation.append(text)
    contact_area.append(invitation)
    links = s.new_tag('div', attrs={'class': 'contact-links'})
    links.append(mail)
    links.append(instagram)
    contact_area.append(links)


def article_controls(s):
    article = s.select_one('main article')
    # Conservar o crédito e a URL da publicação na impressão, inclusive em PDF.
    if not article.select_one('.print-credit'):
        copyright_note = article.select_one('p.copyright')
        source = article.select_one('p.source')
        credit = s.new_tag('div', attrs={'class': 'print-credit'})
        copyright_note.insert_before(credit)
        credit.append(copyright_note.extract())
        credit.append(source.extract())

    share = s.select_one('#whatsapp')
    share.attrs.pop('class', None)
    share.string = 'WhatsApp'
    share['aria-label'] = 'Compartilhar no WhatsApp'
    s.select_one('#copy').string = 'Copiar link'
    printer = s.select_one('#print')
    printer.string = 'Imprimir / PDF'
    printer['aria-label'] = 'Imprimir ou salvar em PDF'
    actions = s.select_one('.actions')
    actions['role'] = 'group'
    actions['aria-label'] = 'Ações da publicação'


def install_button(s, home):
    """O convite fica oculto até o dispositivo indicar o modo de exibição."""
    button = s.new_tag('button', id='ge-install', type='button', hidden='')
    text = 'Instalar aplicativo'
    if home:
        primary = s.select_one('.hero .btn')
        actions = s.select_one('.hero .ge-hero-actions')
        if not actions:
            actions = s.new_tag('div', attrs={'class': 'ge-hero-actions'})
            primary.wrap(actions)
        caption = s.new_tag('small', id='ge-install-caption')
        caption.string = 'Salve textos para ler depois.'
        button['aria-labelledby'] = 'ge-install-label'
        button['aria-describedby'] = caption['id']
        label = s.new_tag('span', id='ge-install-label')
        label.string = text
        button.append(label)
        button.append(caption)
    else:
        actions = s.select_one('.actions')
        button.string = text
    actions.append(button)


def reference(card, book=None):
    text = card.select_one('.reference').get_text(' ', strip=True)
    if not book:
        return text
    for item in text.split(';'):
        item = item.strip()
        if item.casefold().startswith(book.casefold() + ' '):
            return item[len(book):].strip()
    return text


def reading_link(s, card, caption, direction=None):
    link = s.new_tag('a', href='/' + card.h3.a['href'])
    if direction:
        link['rel'] = direction
    label = s.new_tag('span')
    small = s.new_tag('small')
    small.string = caption
    label.append(small)
    label.append(card.h3.get_text(' ', strip=True))
    arrow = s.new_tag('span', attrs={'aria-hidden': 'true', 'class': 'reading-arrow'})
    arrow.string = '←' if direction == 'prev' else '→'
    link.append(label)
    link.append(arrow)
    return link


def suggestions(s, card, cards, series, books_of, score):
    for old in s.select('main > #ge-series, main > aside.related'):
        old.decompose()
    shown = {card.h3.a['href']}
    nav = s.new_tag('nav', id='ge-series',
                    attrs={'class': 'ge-series', 'aria-label': 'Exposições do mesmo livro'})
    for book in books_of(card):
        group = series.get(book, [])
        index = next((i for i, entry in enumerate(group) if entry is card), None)
        if index is None:
            continue
        for j, direction, label in [(index - 1, 'prev', 'Exposição anterior'),
                                     (index + 1, 'next', 'Próxima exposição')]:
            if not 0 <= j < len(group):
                continue
            other = group[j]
            url = other.h3.a['href']
            if url in shown:
                continue
            shown.add(url)
            caption = f'{label} em {book} · {reference(other, book)}'
            nav.append(reading_link(s, other, caption, direction))
    if nav.contents:
        s.main.append(nav)

    ranked = [(score(card, other), other) for other in cards if other.h3.a['href'] not in shown]
    ranked.sort(key=lambda pair: (pair[0], pair[1]['data-date']), reverse=True)
    related = s.new_tag('aside', attrs={'class': 'related', 'aria-labelledby': 'related-title'})
    heading = s.new_tag('h2', id='related-title')
    heading.string = 'Leia também'
    related.append(heading)
    count = 0
    for relevance, other in ranked:
        if relevance <= 0 or count == 2:
            break
        url = other.h3.a['href']
        if url not in shown:
            related.append(reading_link(s, other, reference(other)))
            shown.add(url)
            count += 1
    if count:
        s.main.append(related)


def enhance(root, base, cards, books_of, cats_of, passage, score):
    by_path = {card.h3.a['href']: card for card in cards}
    series = {}
    for card in cards:
        if 'Exposições Bíblicas' in cats_of(card):
            for book in books_of(card):
                if passage(card, book):
                    series.setdefault(book, []).append(card)
    for book, group in series.items():
        group.sort(key=lambda x: (passage(x, book), x['data-date'], x.h3.a['href']))

    def versioned(path):
        digest = sha256((root / path).read_bytes()).hexdigest()[:12]
        return f'/{path}?v={digest}'

    app = versioned('assets/js/app.js')
    install = versioned('assets/js/install.js')
    reading = versioned('assets/js/reading.js')
    stylesheet = versioned('assets/css/style.css')
    template = B((root / 'textos/como-a-igreja-cresce.html').read_text(encoding='utf-8'), 'html.parser')
    terms = template.select_one('article p.copyright').get_text(' ', strip=True)
    for f in root.rglob('*.html'):
        s = B(f.read_text(encoding='utf-8'), 'html.parser')
        if not s.select_one('.site-header'):
            continue
        for old in s.select('#ge-enhancements, #ge-saved-link, #ge-install, #ge-install-script, link[rel="manifest"]'):
            old.decompose()
        if f == root / 'index.html':
            for old in s.select('section#salvos'):
                old.decompose()
            contact(s)
        header_and_footer(s, terms, f == root / 'index.html')

        for link in s.select('link[rel="stylesheet"]'):
            if link.get('href', '').split('?')[0].endswith('assets/css/style.css'):
                link['href'] = stylesheet
        for script in s.select('script[src]'):
            if script['src'].split('?')[0].endswith('assets/js/app.js'):
                script['src'] = app
        s.head.append(s.new_tag('link', rel='manifest', href='/assets/manifest.webmanifest'))
        s.head.append(s.new_tag('script', src=reading, id='ge-enhancements', defer=''))
        rel = f.relative_to(root).as_posix()
        if rel == 'index.html' or rel in by_path:
            install_button(s, rel == 'index.html')
            s.head.append(s.new_tag('script', src=install, id='ge-install-script', defer=''))
        if rel in by_path:
            c = by_path[rel]
            article_controls(s)
            suggestions(s, c, cards, series, books_of, score)
            ld = s.select_one('script[type="application/ld+json"]')
            if ld:
                data = json.loads(ld.string)
                data.update(inLanguage='pt-BR', description=s.select_one('meta[name=description]')['content'],
                            url=base + '/' + rel)
                ld.string = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
            for key, value in [('article:author', 'Eliseu Batista da Silva'),
                               ('article:section', c['data-category'].split(' | ')[0])]:
                tag = s.find('meta', property=key) or s.new_tag('meta', property=key)
                tag['content'] = value
                if not tag.parent:
                    s.head.append(tag)
        f.write_text(str(s), encoding='utf-8')

    ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    tree = E.parse(root / 'sitemap.xml')
    for entry in tree.getroot():
        rel = entry.find('{' + ns + '}loc').text.removeprefix(base + '/')
        if rel in by_path:
            E.SubElement(entry, '{' + ns + '}lastmod').text = by_path[rel]['data-date']
    tree.write(root / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
