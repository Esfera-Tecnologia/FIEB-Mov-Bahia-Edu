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

## Como alterar e publicar

1. Edite `src/`, `data/` ou `assets/css|js|img`.
2. Gere as páginas: `pip install shapely openpyxl` (uma vez) e `python3 build.py`.
3. Confira localmente: `python3 -m http.server 8000` e abra `http://localhost:8000`.
4. Faça commit do código-fonte **e** das páginas geradas e envie para um ramo; o merge em `main` publica no Pages.

Links nas páginas usam a rota de produção (`href="/acoes/premio"`); o build troca pelo arquivo do protótipo e falha se a rota não existir na Fase 1 (RN15).

## Parâmetros de URL úteis

| Parâmetro | Efeito |
|---|---|
| `index.html?home=v2` | Home v2, com o destaque do Painel na capa (`?home=v1` volta) |
| `index.html?municipio=2925931` | Abre a folha de um município (código IBGE) |
| `?revisao` | Mostra as notas de revisão |
| `?semcookies` / `?cookies` | Esconde / mostra o aviso de cookies |
| `?semlocal` | Não pede a localização |
| `fale-conosco.html?falha` | Simula falha no envio do formulário |

Decisões, pendências e limitações: `docs/LEIA-ME.md` e o documento de decisões do projeto.
