# Graça Eficaz
Site estático. Para instalar esta atualização, envie o conteúdo do ZIP à raiz do repositório, incluindo a pasta oculta `.github` (se necessário crie o arquivo `.github/workflows/publicar.yml` manualmente). Não apague CNAME. Exclua apenas autor.png da raiz, não assets/img/autor.png.

## Automação
Em Settings → Pages → Build and deployment → Source, selecione GitHub Actions. Em Settings → Actions → General, permita workflows e escrita do token se necessário. Em Actions → Publicar textos → Run workflow, execute e confira o deploy. O workflow gera e publica o site, preservando os artigos existentes. Não use simultaneamente a publicação por branch.

Para cada novo texto, envie `originais/nome-do-artigo.docx` e `originais/nome-do-artigo.json` no mesmo commit, usando `originais/modelo.json` como modelo. O nome deve usar letras minúsculas sem acentos e hífens. A data é a de publicação. Revise o resultado, especialmente citações, notas e formatação do Word. A conversão usa Pandoc. Os originais ficam públicos no GitHub. Não envie informações privadas.

A foto continua em assets/img/autor.png. O domínio e os endereços antigos são preservados.

## Melhorias de leitura (30/12/2026)

- Favoritos, ler depois e tamanho da fonte são armazenados localmente, sem conta ou sincronização entre dispositivos.
- Selecione um trecho do artigo para compartilhar (até 1.200 caracteres). A referência bíblica reconhecida abre um cartão com a referência por extenso e um link externo para consulta na ARC; não reproduzimos automaticamente versículos de traduções protegidas. Referências abreviadas sem nome de livro, partidas entre elementos HTML ou com sintaxe incomum podem não ser reconhecidas.
- A sequência de exposições é ordenada por passagem principal dentro do livro, quando há pelo menos duas exposições com referência reconhecida.
- O artigo Eis o homem! foi incluído com o Word original intacto e metadados de 30/12/2026.

### Estatísticas de acesso
Crie uma conta em https://www.goatcounter.com/ e configure `assets/analytics.json` com o endpoint atribuído ao seu site (exemplo: `{"endpoint":"https://SEU-CODIGO.goatcounter.com/count"}`). Até lá, nenhuma coleta é realizada. O painel do GoatCounter mostra acessos por página, incluindo os artigos mais visitados. Revise a política de privacidade do site antes de ativar. O script respeita Do Not Track e só é carregado no domínio de produção.

### Google Search Console
Verifique a propriedade do domínio em https://search.google.com/search-console (preferencialmente via DNS) e envie `https://gracaeficaz.com.br/sitemap.xml`. Solicite indexação da nova publicação se desejar. Não há garantia de indexação imediata. O gerador atualiza sitemap e metadados estruturados automaticamente.

### Publicação
Envie o conteúdo do ZIP ao repositório, preservando a pasta `.github`. O workflow existente executará `scripts/publicar.py`, que chama `scripts/melhorar.py`. Não é necessário editar manualmente os HTMLs a cada artigo.
