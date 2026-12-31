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
  // Os arquivos numerados continuam disponíveis para indexação. A página
  // inicial revela os demais resultados sem trocar os textos que já aparecem.
  const batch = 6;
  let limit = batch;
  const more = document.createElement('button');
  more.type = 'button';
  more.className = 'show-more';
  more.textContent = 'Ver mais publicações';
  more.setAttribute('aria-controls', 'articles');
  more.addEventListener('click', () => {
    const previous = limit;
    limit += batch;
    render(false);
    const next = list.querySelectorAll('.article:not([hidden]) h3 a')[previous];
    if (next) next.focus({ preventScroll: true });
  });
  list.after(more);
  function render(reset = true) {
    if (reset) limit = batch;
    const query = normalize(search.value);
    const category = filter.value;
    const ordered = cards.slice().sort((a, b) => {
      const x = dateOf(a), y = dateOf(b);
      if (!x && y) return 1;
      if (x && !y) return -1;
      if (sort.value === 'az') return a.querySelector('h3').textContent.localeCompare(b.querySelector('h3').textContent, 'pt-BR');
      return sort.value === 'old' ? x.localeCompare(y) : y.localeCompare(x);
    });
    let count = 0;
    for (const card of ordered) {
      const visible = (!book.value || card.dataset.book.split("|").map(value => value.trim()).includes(book.value)) && (!category || card.dataset.category.split("|").map(value => value.trim()).includes(category)) && normalize(card.textContent + " " + (card.dataset.themes || "")).includes(query);
      if (visible) count += 1;
      card.hidden = !visible || count > limit;
      list.append(card);
    }
    more.hidden = count <= limit;
    buttons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.filter === category)));
    document.getElementById('count').textContent = `${count} ${count === 1 ? 'resultado' : 'resultados'}`;
    document.getElementById('empty').hidden = count !== 0;
  }
  for (const button of buttons) {
    button.addEventListener('click', () => {
      filter.value = filter.value === button.dataset.filter ? '' : button.dataset.filter;
      render();
    });
  }
  search.addEventListener('input', render);
  filter.addEventListener('change', render);
  sort.addEventListener('change', render);
  book.addEventListener('change', render);
  
  document.querySelector('.tools').hidden = false;
  render();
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
