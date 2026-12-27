# Passagem para o .NET (Fase 2)

O código-fonte já está dividido como um projeto ASP.NET Core Razor. As páginas chamam os trechos comuns com a mesma escrita do Razor, `<partial name="_Capa" />`, então o HTML é aproveitado; o que muda é de onde vêm os dados.

## Onde cada parte entra

| Hoje | No projeto .NET |
|---|---|
| `conteudo/compartilhados/_Nome.html` | `Pages/Shared/_Nome.cshtml` |
| `conteudo/paginas/premio.html` | `Pages/Acoes/Premio.cshtml`, com `@page "/acoes/premio"` |
| `{{MAIN}}` em `_Layout` | `@RenderBody()` |
| `<!-- @secao Capa -->` … `<!-- @fim -->` | `@section Capa { … }`, exibida no `_Layout` com `RenderSectionAsync` |
| bloco `@pagina` (título, descrição, capa) | propriedades do `PageModel` ou `ViewData` |
| `{{ica_ba}}`, `{{ranking}}` e outros valores | `@Model.IcaBahia`, `@Model.Ranking` |
| `{{NAV_DESKTOP}}`, `{{NAV_MOBILE}}`, `{{FOOTER_MAP}}`, `{{BREADCRUMB}}` (`gerador/navegacao.py`) | View Components `Menu`, `MapaRodape`, `Trilha` |
| `{{ENCONTROS_TABELA}}`, `{{PREMIO_…}}`, `{{LOGOS}}`, mapas (`gerador/componentes.py`) | View Components com os dados do SQL Server |
| `conteudo/dados/*.json` | tabelas do CMS e carga inicial do banco |
| `recursos/` | `wwwroot/` |
| `gerador/recursos.py` (`?v=` nos arquivos) | `asp-append-version="true"` e um empacotador |
| `gerador/servidor.py` (cabeçalhos) | middleware de cabeçalhos |
| `api/` | a mesma rota dentro do projeto; `IEnvioMensagem` ganha uma versão que também grava no banco |

Os atributos `data-bloco` marcam, em cada página, o tipo de bloco que o CMS vai editar (capa, texto com margem, itens, grade de listas, tabela, mapa com lista).

## Atenção

- Em Razor, `@` no texto vira `@@` (por exemplo, no e-mail do Movimento e no perfil do Instagram).
- As rotas não mudam: os endereços da Fase 1 continuam valendo e o conteúdo indexado não se perde. Hoje eles terminam em `/`; mantenha com `RouteOptions.AppendTrailingSlash = true`.
- `_Contato` escolhe entre `_ContatoFormulario` e `_ContatoEmail` conforme a configuração.
- A página com `"sem_faixa_logos": true` não recebe `_Membros`.
