# Graça Eficaz
Site estático. Para instalar esta atualização, envie o conteúdo do ZIP à raiz do repositório, incluindo a pasta oculta `.github` (se necessário crie o arquivo `.github/workflows/publicar.yml` manualmente). Não apague CNAME. Preserve assets/img/autor.png.

## Automação
Em Settings → Pages → Build and deployment → Source, selecione GitHub Actions. Em Settings → Actions → General, permita workflows e escrita do token se necessário. Em Actions → Publicar textos → Run workflow, execute e confira o deploy. O workflow gera e publica o site, preservando os artigos existentes. Não use simultaneamente a publicação por branch.

Para cada novo texto, envie `originais/nome-do-artigo.docx` e `originais/nome-do-artigo.json` no mesmo commit, usando `originais/modelo.json` como modelo. O nome deve usar letras minúsculas sem acentos e hífens. A data é a de publicação. Revise o resultado, especialmente citações, notas e formatação do Word. A conversão usa Pandoc. Os originais ficam públicos no GitHub. Não envie informações privadas.

A foto continua em assets/img/autor.png. O domínio e os endereços antigos são preservados.

## Melhorias de leitura (30/12/2026)

- **Instalar aplicativo** fica ao lado de **Explorar publicações** na página inicial e no fim de cada artigo. O clique abre a confirmação de instalação quando disponível ou mostra os passos para o dispositivo. O convite fica oculto dentro do aplicativo, após a instalação na página atual e nas abas que conseguem detectar a instalação. Não há convite automático. A inscrição nos avisos por e-mail é independente.
- Ao abrir o Graça Eficaz pelo ícone do aplicativo web instalado, cada artigo oferece **Favoritar** e **Ler depois**. O menu **Salvos** abre as listas preenchidas e desaparece ao remover o último item. Essas opções ficam fora das abas comuns, inclusive para quem já instalou o site. O ajuste da fonte continua disponível em todos os modos.
- Para usar o aplicativo, abra o site em um navegador compatível, escolha a opção de instalar ou adicionar à tela inicial como aplicativo e inicie pelo ícone. Um atalho que apenas abre uma aba continua no modo de navegador. O aplicativo usa a versão publicada e precisa de internet.
- Os itens permanecem no armazenamento local (`ge-saved-v1`), sem envio ao servidor, conta ou sincronização. As listas anteriores são preservadas quando o aplicativo usa o mesmo armazenamento. Algumas plataformas criam um espaço separado para a instalação. O modo de exibição controla a interface e não funciona como senha. Quem usa o mesmo aplicativo e perfil pode abrir a lista.
- Selecione um trecho do artigo para compartilhar (até 1.200 caracteres). A referência bíblica reconhecida abre um cartão com a referência por extenso e um link externo para consulta na ARC; não reproduzimos automaticamente versículos de traduções protegidas. Referências abreviadas sem nome de livro, partidas entre elementos HTML ou com sintaxe incomum podem não ser reconhecidas.
- A sequência de exposições é ordenada por passagem principal dentro do livro, quando há pelo menos duas exposições com referência reconhecida.
- O artigo Eis o homem! foi incluído com o Word original intacto e metadados de 30/12/2026.

### Estatísticas de acesso
Crie uma conta em https://www.goatcounter.com/ e configure `assets/analytics.json` com o endpoint atribuído ao seu site (exemplo: `{"endpoint":"https://SEU-CODIGO.goatcounter.com/count"}`). Até lá, nenhuma coleta é realizada. O painel do GoatCounter mostra acessos por página, incluindo os artigos mais visitados. Revise a política de privacidade do site antes de ativar. O script respeita Do Not Track e só é carregado no domínio de produção.

### Google Search Console
Verifique a propriedade do domínio em https://search.google.com/search-console (preferencialmente via DNS) e envie `https://gracaeficaz.com.br/sitemap.xml`. Solicite indexação da nova publicação se desejar. Não há garantia de indexação imediata. O gerador atualiza sitemap e metadados estruturados automaticamente.

### Publicação
Envie o conteúdo do ZIP ao repositório, preservando a pasta `.github`. O workflow existente executará `scripts/publicar.py`, que chama `scripts/melhorar.py`. Não é necessário editar manualmente os HTMLs a cada artigo.

## Avisos por e-mail

O link **Inscrever-se** aparece na página inicial e no fim das publicações. Abre a [inscrição no follow.it](https://follow.it/graca-eficaz?leanpub). O leitor informa o e-mail e confirma a inscrição. O padrão é um resumo diário quando houver novidades. Nas opções de entrega é possível escolher e-mails individuais.

A cada publicação, o site atualiza `https://gracaeficaz.com.br/feed.xml` com título, resumo, data e link de cada texto. O follow.it consulta esse arquivo periodicamente, gerencia as inscrições e permite o cancelamento. O serviço controla o formato dos e-mails e pode incluir anúncios no plano gratuito. O site não guarda endereços de leitores. A inscrição é independente da instalação do aplicativo.

Para ocultar o convite, deixe `signup_url` vazio em `assets/newsletter.json`. Isso não cancela inscrições existentes. Para administrar o canal, confirme a propriedade do site no follow.it.

## Leitura e impressão
Os links de e-mail e Instagram ficam na área de contato da página inicial. O rodapé mostra a autoria e permite consultar as condições em **Uso dos textos**. O PDF mantém a identificação, as notas bibliográficas e o endereço original. Para imprimir sem cabeçalhos extras do navegador, desative os cabeçalhos e rodapés na janela de impressão.

A página inicial mostra até seis publicações por página. A pesquisa e os filtros consideram o acervo inteiro e voltam à primeira página quando mudam. Sem JavaScript, os números abrem as páginas estáticas do acervo. As recomendações priorizam a sequência do livro e mostram até duas outras leituras sem repetir links. O gerador atualiza esses elementos ao publicar novos textos.
