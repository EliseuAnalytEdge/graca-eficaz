# Graça Eficaz — versão 4

Site estático, sem instalação de dependências, banco de dados ou servidor próprio.

## Antes de publicar

1. Extraia o ZIP. Abra `index.html` no navegador para conferir o site. Mantenha as pastas juntas.
2. Crie uma conta em github.com e um repositório público chamado `graca-eficaz` (ou outro nome de sua escolha). Ative a autenticação em dois fatores.
3. Seu endereço será `https://SEU-USUARIO.github.io/graca-eficaz/`. Substitua todas as ocorrências de `https://usuario.github.io/repositorio/` nos HTML, sitemap.xml e robots.txt pelo endereço real, incluindo a barra final. Use um editor de texto como VS Code e a função localizar/substituir em arquivos. Isso atualiza canonical, OG, Twitter e a fonte impressa.
4. A imagem `assets/img/og-image.png` já tem 1200 × 630 pixels e usa a marca original. Pode substituí-la por outra de mesmas dimensões. Se mudar o nome, atualize og:image e twitter:image em todos os HTML.
5. No repositório, escolha Add file > Upload files. Envie o conteúdo da pasta extraída, não a pasta externa nem o ZIP. Preserve assets e textos. Confirme com Commit changes. Se o arquivo oculto `.nojekyll` não for enviado, crie-o pelo botão Add file > Create new file (pode conter uma linha em branco).
6. Em Settings > Pages, escolha Deploy from a branch, branch main, pasta /(root), Save. Aguarde a publicação e abra o endereço exibido. Ative Enforce HTTPS se disponível.
7. Teste a página inicial, os três modelos, pesquisa, tema, links, impressão e compartilhamento no celular. O site não foi publicado por este pacote.
8. Para indexação, cadastre o site no Google Search Console e envie sitemap.xml. Os modelos não devem entrar no sitemap. A indexação e as prévias sociais não são garantidas.

## Adicionar um texto

1. Copie `textos/modelo-estudo.html` para `textos/meu-novo-texto.html`. Use nomes sem espaços ou acentos.
2. Troque title, description, og:title, og:description, twitter:title, twitter:description, canonical, og:url e a fonte impressa. Mantenha as URLs absolutas nas metatags e os caminhos relativos dos recursos.
3. Troque categoria, h1, referência e corpo dentro de article-body. Use h2 para seções, p para parágrafos, blockquote para citações, ul/li para listas. Identifique a tradução bíblica e respeite seus direitos autorais.
4. Substitua a linha de metadados por, por exemplo:

```html
<p class="meta">Eliseu Batista da Silva · <time datetime="2027-01-15">15 de janeiro de 2027</time> · <span id="reading-time">5 min de leitura</span></p>
```

5. Remova o parágrafo class="model" da página real e altere robots para `index, follow`. O tempo de leitura da página será calculado a 200 palavras/minuto.
6. No index.html, copie um card completo dentro de articles. Exemplo de card real (troque os dados ilustrativos pelos seus):

```html
<article class="article" data-category="Estudos Bíblicos" data-date="2027-01-15">
  <span class="eyebrow">Estudos Bíblicos</span>
  <h3><a href="textos/meu-novo-texto.html">Título do texto</a></h3>
  <p class="reference">Referência bíblica</p>
  <p>Resumo do texto.</p>
  <p class="meta"><time datetime="2027-01-15">15 de janeiro de 2027</time> · 5 min de leitura</p>
  <a class="read-link" href="textos/meu-novo-texto.html">Ler texto →</a>
</article>
```

O tempo de leitura do card é informado manualmente; mantenha-o coerente com o texto. Use data-date vazio se não houver data. Os textos sem data ficam no fim.
7. Acrescente ao sitemap, dentro de urlset, `<url><loc>https://SEU-USUARIO.github.io/graca-eficaz/textos/meu-novo-texto.html</loc></url>`.
8. Envie os arquivos alterados ao GitHub e confirme o commit. Quando não precisar mais dos modelos, remova seus cards e arquivos. Guarde uma cópia do modelo fora do site.

## Observações

- O botão PDF abre a impressão do navegador: selecione Salvar como PDF. A marca, autoria e fonte permanecem no texto. Desative cabeçalhos e rodapés do navegador se desejar.
- Compartilhamento e cópia de link ficam disponíveis quando a página é servida por HTTP/HTTPS. Para compartilhar com terceiros, use o endereço público, não um servidor local.
- O robots.txt de um site de projeto fica em uma subpasta; robôs normalmente consultam o robots.txt na raiz do domínio. Por isso os modelos têm noindex próprio e ficam fora do sitemap.
- O site não coleta dados de leitores nem usa serviços de terceiros para funcionar. Instagram e WhatsApp são links externos acionados pelo visitante.
- Guarde cópias locais e em outro local de armazenamento. Não coloque rascunhos privados ou credenciais no repositório público.
- Para domínio próprio, configure-o em Settings > Pages e no provedor DNS, e atualize as URLs absolutas. O domínio pode ter custo anual.
