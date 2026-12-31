'use strict';
(() => {
 const fontKey='ge-font-v1';
 const read=(k,f)=>{try{return JSON.parse(localStorage.getItem(k))??f}catch{return f}};
 const write=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));return true}catch{return false}};
 const el=(tag,text,cls)=>{const e=document.createElement(tag);if(text)e.textContent=text;if(cls)e.className=cls;return e};
 const button=(text,fn)=>{const b=el('button',text);b.type='button';b.addEventListener('click',fn);return b};
 // Retira o bloco antigo em páginas ainda no cache.
 document.getElementById('ge-saved-link')?.remove();
 document.getElementById('ge-saved-list')?.closest('section#salvos')?.remove();
 const body=document.getElementById('article-body');
 if(body){
 const path=new URL(document.querySelector('link[rel=canonical]').href).pathname,title=document.querySelector('article h1').textContent;
 const bar = el('div', '', 'ge-reader-tools');
 bar.setAttribute('role', 'group');
 bar.setAttribute('aria-label', 'Ferramentas de leitura');
 const status = el('span', '', 'ge-reader-status');
 status.setAttribute('role', 'status');
 const fonts = el('div', '', 'ge-font');
 let size = Number(read(fontKey, 19));
 if (!Number.isFinite(size)) size = 19;
 size = Math.min(28, Math.max(16, size));
 const fontLabel = el('span', '', 'visually-hidden');
 fontLabel.setAttribute('aria-live', 'polite');
 const apply = () => {
   body.style.fontSize = size + 'px';
   fontLabel.textContent = 'Tamanho da fonte em ' + size + ' pixels';
 };
 for (const [label,delta] of [['A−',-1],['A+',1]]) {
   const control = button(label, () => {
     size = Math.min(28, Math.max(16, size + delta));
     apply();
     write(fontKey, size);
     update();
   });
   control.title = delta < 0 ? 'Diminuir fonte' : 'Aumentar fonte';
   control.setAttribute('aria-label', control.title);
   fonts.append(control);
 }
 fonts.append(fontLabel);
 bar.append(fonts);
 const byline = el('div', '', 'ge-byline');
 const meta = document.querySelector('article .meta');
 body.before(byline);
 if (meta) byline.append(meta);
 byline.append(bar, status);
 apply();
 const progress=el('progress','','ge-progress');progress.max=100;progress.value=0;progress.setAttribute('aria-label','Progresso da leitura');document.body.append(progress);const update=()=>{const r=body.getBoundingClientRect();progress.value=Math.max(0,Math.min(100,100*(innerHeight-r.top)/Math.max(1,r.height)))};addEventListener('scroll',update,{passive:true});addEventListener('resize',update);update();
 const share=el('div','','ge-share');share.hidden=true;let excerpt='';const message=()=>`“${excerpt}”\n— Eliseu Batista da Silva, ${title}\n${location.origin}${path}`;share.append(button('Compartilhar trecho',async()=>{try{if(navigator.share)await navigator.share({text:message()});else await navigator.clipboard.writeText(message());status.textContent='Trecho compartilhado ou copiado.'}catch(e){if(e.name!=='AbortError')status.textContent='Não foi possível compartilhar.'}}),button('WhatsApp',()=>window.open('https://wa.me/?text='+encodeURIComponent(message()),'_blank','noopener,noreferrer')),button('Fechar',()=>{share.hidden=true}));document.body.append(share);
 document.addEventListener('selectionchange',()=>{const s=getSelection();if(s&&s.rangeCount&&body.contains(s.anchorNode)&&body.contains(s.focusNode)){const t=s.toString().trim();if(t.length>=8){excerpt=t.slice(0,1200);share.hidden=false;return}}if(!share.contains(document.activeElement))share.hidden=true});share.addEventListener('pointerdown',e=>e.preventDefault());
 // Referências: links externos, sem copiar uma tradução protegida.
 const aliases={'Gn':'Gênesis','Êx':'Êxodo','Ex':'Êxodo','Lv':'Levítico','Nm':'Números','Dt':'Deuteronômio','Js':'Josué','Jz':'Juízes','Rt':'Rute','Sl':'Salmos','Pv':'Provérbios','Ec':'Eclesiastes','Ct':'Cânticos','Is':'Isaías','Jr':'Jeremias','Ez':'Ezequiel','Dn':'Daniel','Mt':'Mateus','Mc':'Marcos','Lc':'Lucas','Jo':'João','At':'Atos','Rm':'Romanos','1Co':'1 Coríntios','2Co':'2 Coríntios','Gl':'Gálatas','Ef':'Efésios','Fp':'Filipenses','Cl':'Colossenses','1Ts':'1 Tessalonicenses','2Ts':'2 Tessalonicenses','1Tm':'1 Timóteo','2Tm':'2 Timóteo','Tt':'Tito','Fm':'Filemom','Hb':'Hebreus','Tg':'Tiago','1Pe':'1 Pedro','2Pe':'2 Pedro','1Jo':'1 João','2Jo':'2 João','3Jo':'3 João','Jd':'Judas','Ap':'Apocalipse','1Sm':'1 Samuel','2Sm':'2 Samuel','1Rs':'1 Reis','2Rs':'2 Reis','1Cr':'1 Crônicas','2Cr':'2 Crônicas','Ed':'Esdras','Ne':'Neemias','Et':'Ester','Jó':'Jó','Lm':'Lamentações','Os':'Oseias','Jl':'Joel','Am':'Amós','Ob':'Obadias','Jn':'Jonas','Mq':'Miqueias','Na':'Naum','Hc':'Habacuque','Sf':'Sofonias','Ag':'Ageu','Zc':'Zacarias','Ml':'Malaquias'};
 const names=[...Object.keys(aliases).map(x=>x.replace(/^([123])/, '$1\\s*')),...Object.values(aliases)].sort((a,b)=>b.length-a.length);const re=new RegExp('(?<![\\p{L}\\d])('+names.join('|')+')\\s+(\\d+)[.:](\\d+(?:\\s*[–—-]\\s*\\d+)?(?:,\\s*\\d+(?:[–—-]\\d+)?)*)','gu');
 const tip=el('div','','ge-ref-tip');tip.hidden=true;document.body.append(tip);let active=null;function show(a){active=a;tip.replaceChildren(el('strong',a.dataset.ref),el('p','Consultar a passagem no Bible Gateway (ARC).'));const link=el('a','Abrir passagem');link.href=a.href;link.target='_blank';link.rel='noopener noreferrer';tip.append(link,button('Fechar',()=>{tip.hidden=true;active=null}));tip.hidden=false;const r=a.getBoundingClientRect();tip.style.left=Math.max(8,Math.min(r.left,innerWidth-tip.offsetWidth-8))+'px';tip.style.top=Math.max(8,Math.min(r.bottom+6,innerHeight-tip.offsetHeight-8))+'px'}
 const walker=document.createTreeWalker(body,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement.closest('a,script,style,code,sup')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});const nodes=[];while(walker.nextNode())nodes.push(walker.currentNode);for(const n of nodes){const t=n.nodeValue;re.lastIndex=0;let m,last=0;const frag=document.createDocumentFragment();while((m=re.exec(t))){frag.append(t.slice(last,m.index));const book=aliases[m[1].replace(/\s/g,'')]||m[1];const ref=book+' '+m[2]+':'+m[3];const a=el('a',m[0],'ge-bible-ref');a.dataset.ref=ref;a.href='https://www.biblegateway.com/passage/?search='+encodeURIComponent(ref)+'&version=ARC';a.target='_blank';a.rel='noopener noreferrer';a.addEventListener('mouseenter',()=>show(a));a.addEventListener('focus',()=>show(a));a.addEventListener('click',e=>{e.preventDefault();show(a)});frag.append(a);last=re.lastIndex}if(last){frag.append(t.slice(last));n.replaceWith(frag)}}
 document.addEventListener('pointerdown',e=>{if(active&&!tip.contains(e.target)&&!active.contains(e.target)){tip.hidden=true;active=null}});document.addEventListener('keydown',e=>{if(e.key==='Escape'){tip.hidden=true;share.hidden=true;active=null}});addEventListener('scroll',()=>{tip.hidden=true;active=null},{passive:true});
 }
 // A lista pessoal só é lida quando o site é aberto como aplicativo.
 function setupSaved() {
   const nav = document.querySelector('.site-header nav');
   if (!nav || !window.matchMedia) return;
   const display = window.matchMedia('(display-mode: standalone)');
   const inApp = () => display.matches || navigator.standalone === true;
   const key = 'ge-saved-v1';
   const groups = [
     { type: 'favorite', label: 'Favoritar', heading: 'Favoritos' },
     { type: 'later', label: 'Ler depois', heading: 'Ler depois' }
   ];
   const path = body ? new URL(document.querySelector('link[rel=canonical]').href).pathname : null;
   const title = body ? document.querySelector('article h1').textContent : '';
   const bar = document.querySelector('.ge-reader-tools');
   const status = document.querySelector('.ge-reader-status');
   let ui = null;

   function loadItems() {
     const data = read(key, {});
     if (!data || typeof data !== 'object' || Array.isArray(data)) return {};
     return Object.fromEntries(Object.entries(data).filter(([url, item]) =>
       /^\/textos\/[a-z0-9-]+\.html$/.test(url) &&
       item && typeof item.title === 'string' && item.title.trim() &&
       (item.favorite === true || item.later === true)
     ));
   }

   function closeList() {
     const dialog = ui.dialog;
     if (dialog.open && dialog.close) dialog.close();
     else dialog.removeAttribute('open');
     ui.list.replaceChildren();
     ui.notice.textContent = '';
   }

   function change(url, group, remove) {
     if (!ui || !inApp()) return;
     const items = loadItems();
     const item = items[url] || { title };
     const adding = !remove && !item[group.type];
     if (adding) item[group.type] = true;
     else delete item[group.type];
     if (item.favorite || item.later) items[url] = item;
     else delete items[url];
     if (!write(key, items)) {
       const message = remove ? ui.notice : status;
       message.textContent = 'Não foi possível atualizar a lista. Verifique o armazenamento do aplicativo.';
       return;
     }
     render(items);
     if (status) status.textContent = adding ? 'Publicação salva.' : 'Publicação removida.';
     if (remove && ui.dialog.open) {
       ui.notice.textContent = 'Publicação removida de ' + group.heading + '.';
       ui.close.focus();
     }
   }

   function showList(items) {
     ui.list.replaceChildren();
     for (const group of groups) {
       const entries = Object.entries(items).filter(([, item]) => item[group.type] === true);
       if (!entries.length) continue;
       ui.list.append(el('h3', group.heading));
       for (const [url, item] of entries) {
         const row = el('div', '', 'ge-saved-row');
         const link = el('a', item.title);
         link.href = url;
         const remove = button('Remover', () => change(url, group, true));
         remove.setAttribute('aria-label', 'Remover “' + item.title + '” de ' + group.heading);
         row.append(link, remove);
         ui.list.append(row);
       }
     }
   }

   function render(items) {
     const empty = Object.keys(items).length === 0;
     for (const [type, control] of ui.actions) {
       control.setAttribute('aria-pressed', String(items[path]?.[type] === true));
     }
     if (empty && ui.dialog.open) {
       closeList();
       (ui.actions[0]?.[1] || nav.querySelector('a'))?.focus();
     }
     ui.launcher.hidden = empty;
     if (ui.dialog.open) showList(items);
   }

   function mount() {
     const dialog = el('dialog', '', 'ge-saved-dialog');
     dialog.id = 'ge-saved-dialog';
     dialog.setAttribute('aria-labelledby', 'ge-saved-title');
     const head = el('div', '', 'ge-saved-head');
     const heading = el('h2', 'Salvos');
     heading.id = 'ge-saved-title';
     const close = button('Fechar', closeList);
     head.append(heading, close);
     const list = el('div');
     const notice = el('p', '', 'ge-reader-status');
     notice.setAttribute('role', 'status');
     dialog.append(head, el('p', 'Leituras guardadas neste dispositivo.', 'muted'), list, notice);
     document.body.append(dialog);
     const launcher = button('Salvos', () => {
       if (!inApp() || !ui) return;
       const items = loadItems();
       if (!Object.keys(items).length) return render(items);
       notice.textContent = '';
       showList(items);
       if (dialog.showModal) dialog.showModal();
       else dialog.setAttribute('open', '');
       close.focus();
     });
     launcher.id = 'ge-saved-link';
     launcher.hidden = true;
     launcher.setAttribute('aria-haspopup', 'dialog');
     launcher.setAttribute('aria-controls', dialog.id);
     nav.append(launcher);
     const actions = [];
     if (bar && path) {
       for (const group of groups) {
         const control = button(group.label, () => change(path, group, false));
         control.className = 'ge-save-action ge-' + group.type;
         actions.push([group.type, control]);
       }
       bar.prepend(...actions.map(([, control]) => control));
     }
     return { launcher, dialog, list, notice, close, actions };
   }

   function sync() {
     if (inApp()) {
       if (!ui) ui = mount();
       render(loadItems());
     } else if (ui) {
       closeList();
       ui.dialog.remove();
       ui.launcher.remove();
       for (const [, control] of ui.actions) control.remove();
       if (status) status.textContent = '';
       ui = null;
     }
   }

   sync();
   if (display.addEventListener) display.addEventListener('change', sync);
   else if (display.addListener) display.addListener(sync);
   window.addEventListener('pageshow', sync);
   window.addEventListener('storage', event => {
     if (inApp() && (event.key === key || event.key === null)) sync();
   });
 }
 setupSaved();

 // Analytics: somente quando o proprietário informar seu endpoint.
 fetch('/assets/analytics.json').then(r=>r.ok?r.json():null).then(c=>{if(!c||!/^https:\/\/[a-z0-9-]+\.goatcounter\.com\/count$/.test(c.endpoint||'')||navigator.doNotTrack==='1'||location.hostname!=='gracaeficaz.com.br')return;const s=document.createElement('script');s.src='https://gc.zgo.at/count.js';s.async=true;s.dataset.goatcounter=c.endpoint;document.head.append(s)}).catch(()=>{});
})();
