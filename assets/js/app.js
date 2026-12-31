'use strict';

// Tema: preferência do sistema, com escolha manual persistente.
const systemTheme = window.matchMedia('(prefers-color-scheme: dark)');
const themeButton = document.getElementById('theme');
let chosenTheme = null;
try {
  const saved = localStorage.getItem('graca-eficaz-theme');
  if (saved === 'dark' || saved === 'light') chosenTheme = saved;
} catch (error) {
  // O site continua funcionando quando o armazenamento é bloqueado.
}
function applyTheme() {
  const dark = chosenTheme ? chosenTheme === 'dark' : systemTheme.matches;
  document.documentElement.dataset.theme = dark ? 'dark' : 'light';
  themeButton.setAttribute('aria-pressed', String(dark));
  themeButton.title = dark ? 'Usar tema claro' : 'Usar tema escuro';
}
if (themeButton) {
  applyTheme();
  themeButton.hidden = false;
  themeButton.addEventListener('click', () => {
    chosenTheme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('graca-eficaz-theme', chosenTheme); } catch (error) { /* Sem persistência. */ }
    applyTheme();
  });
  systemTheme.addEventListener('change', applyTheme);
}

// Pesquisa e ordenação dos cards HTML, sem injetar conteúdo.
const list = document.getElementById('articles');
function normalize(text) {
  return text.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
}
if (list) {
  const cards = Array.from(list.querySelectorAll('.article'));
  const search = document.getElementById('search');
  const filter = document.getElementById('filter');
  const book = document.getElementById("book");
  const sort = document.getElementById('sort');
  const buttons = Array.from(document.querySelectorAll('[data-filter]'));
  function dateOf(card) {
    const value = card.dataset.date;
    return /^\d{4}-\d{2}-\d{2}$/.test(value) && Number.isFinite(Date.parse(value)) ? value : '';
  }
  const pageSize = Number(list.dataset.pageSize) || 6;
  const pager = document.getElementById('ge-pages');
  const count = document.getElementById('count');
  const empty = document.getElementById('empty');
  list.after(empty);

  function pageFromUrl() {
    const n = Number(new URL(location.href).searchParams.get('pagina'));
    return Number.isSafeInteger(n) && n > 0 ? n : 1;
  }
  function pageUrl(n) {
    const url = new URL(location.href);
    if (n === 1) url.searchParams.delete('pagina');
    else url.searchParams.set('pagina', n);
    return url;
  }
  function pagination(page, pages) {
    if (!pager) return;
    pager.hidden = pages <= 1;
    pager.replaceChildren('Página');
    if (pager.hidden) return;
    // Em acervos maiores, mantenha a primeira, a última e as vizinhas à vista.
    const start = Math.max(2, Math.min(page - 1, pages - 3));
    for (let n = 1; n <= pages; n++) {
      if (pages > 7 && n !== 1 && n !== pages && (n < start || n > start + 2)) {
        if (n === start - 1 || n === start + 3) pager.append('…');
        continue;
      }
      const link = document.createElement('a');
      const url = pageUrl(n);
      url.hash = 'publicacoes';
      link.href = url.href;
      link.textContent = String(n);
      link.setAttribute('aria-label', 'Página ' + n);
      link.setAttribute('aria-controls', 'articles');
      if (n === page) link.setAttribute('aria-current', 'page');
      link.addEventListener('click', event => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        if (n !== page) {
          history.pushState(null, '', url);
          render(n);
        }
        list.querySelector('h3 a')?.focus({preventScroll: true});
        count.scrollIntoView({block: 'start', behavior: 'instant'});
      });
      pager.append(link);
    }
  }
  function render(requested = 1) {
    const query = normalize(search.value);
    const category = filter.value;
    const matches = (field, value) => !value || field.split('|').some(item => item.trim() === value);
    const ordered = cards.filter(card =>
      matches(card.dataset.book, book.value) && matches(card.dataset.category, category) &&
      normalize(card.textContent + ' ' + (card.dataset.themes || '')).includes(query)
    ).sort((a, b) => {
      const x = dateOf(a), y = dateOf(b);
      if (!x && y) return 1;
      if (x && !y) return -1;
      if (sort.value === 'az') return a.querySelector('h3').textContent.localeCompare(b.querySelector('h3').textContent, 'pt-BR');
      return sort.value === 'old' ? x.localeCompare(y) : y.localeCompare(x);
    });
    const total = ordered.length;
    const pages = Math.ceil(total / pageSize);
    const page = Math.min(requested, pages || 1);
    const offset = (page - 1) * pageSize;
    list.replaceChildren(...ordered.slice(offset, offset + pageSize));
    pagination(page, pages);
    buttons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.filter === category)));
    count.textContent = `${total} ${total === 1 ? 'resultado' : 'resultados'}` +
      (pages > 1 ? ` · Página ${page} de ${pages}` : '');
    empty.hidden = total !== 0;
  }
  function resetPage() {
    if (pageFromUrl() !== 1) history.replaceState(null, '', pageUrl(1));
    render();
  }
  for (const button of buttons) {
    button.addEventListener('click', () => {
      filter.value = filter.value === button.dataset.filter ? '' : button.dataset.filter;
      resetPage();
    });
  }
  search.addEventListener('input', resetPage);
  for (const field of [filter, sort, book]) field.addEventListener('change', resetPage);
  window.addEventListener('popstate', () => render(pageFromUrl()));
  document.querySelector('.tools').hidden = false;
  render(pageFromUrl());
}

// Datas em português, sem deslocamento de fuso horário.
for (const date of document.querySelectorAll('time[datetime]')) {
  const parsed = new Date(date.dateTime + 'T12:00:00');
  if (!Number.isNaN(parsed.getTime())) date.textContent = new Intl.DateTimeFormat('pt-BR', { dateStyle: 'long' }).format(parsed);
}

// Âncoras são apenas navegação interna, não rotas de artigos.
function focusAnchor() {
  const target = document.getElementById(location.hash.slice(1));
  if (target) target.focus({ preventScroll: true });
}
window.addEventListener('hashchange', focusAnchor);
if (location.hash) focusAnchor();
for (const link of document.querySelectorAll('a[href^="#"]')) {
  link.addEventListener('click', () => {
    const target = document.getElementById(link.hash.slice(1));
    if (target) target.focus({ preventScroll: true });
  });
}

const terms = document.querySelector('.site-footer details');
if (terms) {
  terms.addEventListener('toggle', () => {
    if (terms.open) terms.scrollIntoView({ block: 'nearest' });
  });
}

// Ações da página de leitura. Links locais não são compartilháveis.
const body = document.getElementById('article-body');
if (body) {
  const status = document.getElementById('status');
  const url = new URL(document.querySelector('link[rel=canonical]').href);
  const publicUrl = location.protocol === 'https:' || location.protocol === 'http:';
  const whatsapp = document.getElementById('whatsapp');
  const copy = document.getElementById('copy');
  document.querySelector('.actions').hidden = false;
  whatsapp.hidden = !publicUrl;
  copy.hidden = !publicUrl;
  if (publicUrl) {
    whatsapp.href = 'https://wa.me/?text=' + encodeURIComponent(document.title + '\n' + url.href);
  }
  copy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(url.href);
      status.textContent = 'Link copiado.';
    } catch (error) {
      status.textContent = 'Não foi possível copiar automaticamente. Copie o endereço na barra do navegador.';
    }
  });
  document.getElementById('print').addEventListener('click', () => window.print());
  if (!document.querySelector('main .model')) {
    const words = body.textContent.trim().split(/\s+/).filter(Boolean).length;
    document.getElementById('reading-time').textContent = `${Math.max(1, Math.ceil(words / 200))} min de leitura`;
  }
}
