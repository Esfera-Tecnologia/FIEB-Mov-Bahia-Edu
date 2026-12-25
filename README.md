# Portal Movimento Bahia pela Educação — protótipo da Fase 1

Protótipo navegável da Fase 1 conforme o Documento de Requisitos Fase 1 v1.2, publicado no GitHub Pages a partir da raiz deste repositório (ramo `main`).

## Estrutura

| Caminho | O que é |
|---|---|
| `*.html` (raiz) e `assets/` | Site gerado, servido pelo GitHub Pages. **Não editar à mão:** é sobrescrito pelo build |
| `build.py` | Gerador das páginas |
| `src/layout.html` | Cabeçalho, menus, busca, faixa "Quem faz parte", rodapé, janela do Painel/álbuns, aviso de cookies |
| `src/pages/*.html` | Conteúdo (`<main>`) de cada página, com metadados em `<!-- @pagina {...} -->` |
| `data/navegacao.json` | Menu, rodapé, trilha "Você está em" e sequência das páginas (fonte única) |
| `data/config.json` | Painel (Power BI), Bahia (ICA, ranking), PAR, encontros, Prêmio, integrantes, Instagram |
| `data/municipios-ica.json` | Planilha CNCA_2025 convertida (`tools/importar_cnca.py`) |
| `data/politica-privacidade.json` | PL-CORP.001 v02 convertida (`tools/importar_politica.py`); o PDF original não é versionado |
| `data/geo/` | Malha municipal do IBGE (CC0) |
| `assets/css`, `assets/js`, `assets/img` | Estilos, comportamentos e imagens (editados à mão) |
| `assets/data/*.js` | Dados para o navegador, gerados pelo build |
| `docs/` | Modelo de página interna (CMS), rotas e notas |

## Versões do protótipo

Cada versão fica numa pasta própria e abre como um site completo, para comparar as mudanças. A lista está em `versoes.html` (página de apoio à revisão, fora do menu).

| Endereço | Versão | Como é mantida |
|---|---|---|
| raiz (`index.html` …) | Versão vigente (hoje a v2) | Gerada pelo `build.py` |
| `v1/` | Antes dos ajustes de dezembro de 2026 (commit `34ac9c1`) | Cópia congelada; **não editar** |
| `v2/` | Ajustes de dezembro de 2026 (rodadas 1 a 3, PR #3) | Cópia congelada da raiz em 15/12/2026; **não editar** |
| `v3/` | Nova página inicial e páginas internas revistas (ajustes até 25/12/2026, em aprovação) | Gerada pelo `build.py` a partir de `src/v3/`; **não editar à mão** |

A v3 tem fontes próprias: `src/v3/pages/`, `src/v3/layout.html` e `src/v3/assets/` (só o que difere de `assets/`). Os demais dados são os de `data/`, com as diferenças em `data/v3.json`. Mudar `src/pages/` não altera a v3, e mudar `src/v3/` não altera a raiz.

O build não toca em `v1/` e `v2/`. Os links das páginas são relativos, então a navegação funciona inteira dentro de cada pasta.

## Como alterar e publicar

1. Edite `src/`, `data/` ou `assets/css|js|img`.
2. Gere as páginas: `pip install shapely openpyxl` (uma vez) e `python3 build.py`.
3. Confira localmente: `python3 -m http.server 8000` e abra `http://localhost:8000`.
4. Faça commit do código-fonte **e** das páginas geradas e envie para um ramo; o merge em `main` publica no Pages.

Links nas páginas usam a rota de produção (`href="/acoes/premio"`); o build troca pelo arquivo do protótipo e falha se a rota não existir na Fase 1 (RN15).

## Parâmetros de URL úteis

| Parâmetro | Efeito |
|---|---|
| `index.html?municipio=2925931` | Abre a folha de um município (código IBGE) |
| `?revisao` | Mostra as notas de revisão |
| `?semcookies` / `?cookies` | Esconde / mostra o aviso de cookies |
| `?semlocal` | Não pede a localização |
| `fale-conosco.html?falha` | Simula falha no envio do formulário |

Decisões, pendências e limitações: `docs/LEIA-ME.md` e o documento de decisões do projeto.
