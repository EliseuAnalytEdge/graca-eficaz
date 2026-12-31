'use strict';

(() => {
  const button = document.getElementById('ge-install');
  if (!button || window.top !== window) return;

  const standalone = window.matchMedia('(display-mode: standalone)');
  const inApp = () => standalone.matches || navigator.standalone === true;
  let installed = false;
  let busy = false;
  let pending = null;
  let direct = typeof navigator.install === 'function';
  let guide = null;

  function sync() {
    button.hidden = installed || inApp();
    if (button.hidden) {
      pending = null;
      if (guide?.open) guide.close();
    }
    if (guide) guide.querySelector('.ge-install-now').hidden = !pending && !direct;
  }

  async function checkInstalled() {
    sync();
    if (button.hidden || !navigator.getInstalledRelatedApps) return;
    try {
      // O manifesto relaciona somente o próprio Graça Eficaz.
      const apps = await navigator.getInstalledRelatedApps();
      if (apps.some(app => app.platform === 'webapp')) {
        installed = true;
        sync();
      }
    } catch { /* A detecção é opcional. */ }
  }

  function instructions() {
    const ua = navigator.userAgent;
    if (/iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1)) {
      return [
        'No Safari, toque em Compartilhar.',
        'Escolha “Adicionar à Tela de Início”.',
        'Se aparecer a opção de abrir como aplicativo, ative-a e toque em Adicionar.'
      ];
    }
    if (/Android/.test(ua)) {
      if (/Firefox\//.test(ua)) return ['Abra o menu de três pontos e toque em Instalar.', 'Confirme a adição à tela inicial.'];
      return [
        'Abra esta página no Chrome e toque no menu de três pontos.',
        'Escolha “Instalar e criar atalho” ou “Adicionar à tela inicial”.',
        'Selecione Instalar e confirme.'
      ];
    }
    if (/Macintosh/.test(ua) && /Safari\//.test(ua) && !/Chrome\//.test(ua)) {
      return ['No Safari, abra o menu Arquivo e escolha “Adicionar ao Dock”.', 'Confirme o nome Graça Eficaz e clique em Adicionar.'];
    }
    if (/Edg\//.test(ua)) {
      return ['No menu de três pontos, abra Mais ferramentas e depois Aplicativos.', 'Escolha “Instalar este site como um aplicativo” e confirme.'];
    }
    return [
      'No Chrome, abra o menu de três pontos no canto superior direito.',
      'Selecione “Transmitir, salvar e compartilhar”.',
      'Clique em “Instalar esta página como um app” e confirme.'
    ];
  }

  function showGuide() {
    if (button.hidden) return;
    if (!guide) {
      const steps = instructions();
      const dialog = document.createElement('dialog');
      if (!dialog.showModal) {
        window.alert(steps.join('\n\n'));
        return;
      }
      guide = dialog;
      dialog.id = 'ge-install-guide';
      dialog.setAttribute('closedby', 'any');
      dialog.setAttribute('aria-labelledby', 'ge-install-title');
      dialog.innerHTML = `
        <div class="ge-install-head">
          <img src="/assets/img/app-192.png" width="46" height="46" alt="">
          <h2 id="ge-install-title">Instalar o Graça Eficaz</h2>
        </div>
        <p>Salve seus textos favoritos e acompanhe as novas publicações.</p>
        <ol></ol>
        <div class="ge-install-options">
          <button type="button" class="ge-install-close">Fechar</button>
          <button type="button" class="btn ge-install-now" hidden>Instalar agora</button>
        </div>`;
      const list = dialog.querySelector('ol');
      for (const step of steps) {
        const li = document.createElement('li');
        li.textContent = step;
        list.append(li);
      }
      dialog.querySelector('.ge-install-close').addEventListener('click', () => dialog.close());
      dialog.querySelector('.ge-install-now').addEventListener('click', () => {
        dialog.close();
        install();
      });
      document.body.append(dialog);
    }
    sync();
    if (!guide.open && !button.hidden) guide.showModal();
  }

  // A solicitação nativa precisa partir diretamente do clique do leitor.
  async function install() {
    if (busy || installed || inApp()) return;
    if (!direct && !pending) return showGuide();
    busy = true;
    try {
      if (direct) {
        await navigator.install();
        installed = true;
      } else {
        const prompt = pending;
        pending = null; // O evento só pode ser usado uma vez.
        const result = await prompt.prompt();
        const choice = result || await prompt.userChoice;
        if (choice?.outcome === 'accepted') installed = true;
      }
    } catch (error) {
      direct = false;
      if (error.name !== 'AbortError') showGuide();
    } finally {
      busy = false;
      sync();
    }
  }

  window.addEventListener('beforeinstallprompt', event => {
    if (inApp()) return;
    event.preventDefault();
    pending = event;
    installed = false;
    sync();
  });
  window.addEventListener('appinstalled', () => {
    installed = true;
    sync();
  });
  if (standalone.addEventListener) standalone.addEventListener('change', sync);
  else standalone.addListener?.(sync);
  window.addEventListener('pageshow', event => {
    if (event.persisted) checkInstalled();
  });
  button.addEventListener('click', install);
  checkInstalled();
})();
