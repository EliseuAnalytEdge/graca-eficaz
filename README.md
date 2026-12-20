# Graça Eficaz
Site estático. Para instalar esta atualização, envie o conteúdo do ZIP à raiz do repositório, incluindo a pasta oculta `.github` (se necessário crie o arquivo `.github/workflows/publicar.yml` manualmente). Não apague CNAME. Exclua apenas autor.png da raiz, não assets/img/autor.png.

## Automação
Em Settings → Pages → Build and deployment → Source, selecione GitHub Actions. Em Settings → Actions → General, permita workflows e escrita do token se necessário. Em Actions → Publicar textos → Run workflow, execute e confira o deploy. O workflow gera e publica o site, preservando os artigos existentes. Não use simultaneamente a publicação por branch.

Para cada novo texto, envie `originais/nome-do-artigo.docx` e `originais/nome-do-artigo.json` no mesmo commit, usando `originais/modelo.json` como modelo. O nome deve usar letras minúsculas sem acentos e hífens. A data é a de publicação. Revise o resultado, especialmente citações, notas e formatação do Word. A conversão usa Pandoc. Os originais ficam públicos no GitHub. Não envie informações privadas.

A foto continua em assets/img/autor.png. O domínio e os endereços antigos são preservados.
