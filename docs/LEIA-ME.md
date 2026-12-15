# Portal Movimento Bahia pela Educação: protótipo da Fase 1 (Requisitos v1.2)

Esfera Informática · 20/11/2026 · Protótipo navegável da Fase 1 conforme o **Documento de Requisitos Fase 1 v1.2**: home revisada e as 16 páginas internas (inclui a Política de Cookies), no conceito do caderno aprovado (modelo v3 publicado no GitHub Pages).

- A v1.2 prevalece sobre o mapa do site original e a descrição do projeto (menu, escopo da Fase 1, backend .NET).
- Versões anteriores ficam guardadas: `../portal-a/` (primeira adaptação, outro modelo) e `../portal-b/` (home v1.0 com a Política de Privacidade, antes desta rodada).

## Como revisar

- **Código-fonte:** 17 páginas `.html` na raiz + `assets/`. Sirva com `python3 -m http.server` na pasta e abra `index.html`.
- **Parâmetros da URL:**

  | Parâmetro | Efeito |
  |---|---|
  | `index.html?municipio=2925931` | Abre a folha de Quixabeira (código IBGE) |
  | `index.html#municipio` | Leva ao campo "Qual é o seu município?" com o foco nele |
  | `historico.html#ano-2025` | Abre o Histórico na página de 2025 |
  | `fale-conosco.html?falha` | Simula a falha de envio do formulário |
  | `?semcookies` / `?cookies` | Esconde / mostra de novo o aviso de cookies |
  | `?semlocal` | Não pede a localização |
  | `?apresentacao` / `?revisao` | Esconde / abre as notas de revisão |

- **Notas de revisão:** botão amarelo em todas as páginas, separado do conteúdo do visitante.
- **Gerar de novo:**
  1. `python3 tools/importar_cnca.py data/fontes/CNCA_2025.xlsx` (só quando a planilha mudar);
  2. `python3 tools/importar_politica.py data/fontes/PL-CORP-001-…pdf` (só quando a política mudar);
  3. `python3 build.py`.

## Como o código está organizado (para a integração)

- `src/layout.html`: cabeçalho, menus, busca, faixa "Quem faz parte", rodapé, janela do Painel, cookies. Vira o layout (master page) no backend.
- `src/pages/*.html`: o `<main>` de cada página, com metadados em `<!-- @pagina {...} -->` (arquivo, título, descrição). Cada um vira uma view.
- **Links nas páginas:** escritos com a rota de produção (`href="/acoes/premio"`). O `build.py` troca pelo arquivo do protótipo e **interrompe o build se a rota não existir na Fase 1** (RN15).
- `data/navegacao.json`: fonte única do menu, do rodapé, das trilhas de navegação ("Você está em"), da sequência "página anterior / próxima página" e de `docs/rotas.md`.
- `assets/data/`: dados carregados só onde são usados. `ica.js` (planilha CNCA_2025) só na home; `busca.js` (índice) e `centros.js` (sedes municipais) em todas.
- **Índice da busca (RF05):** gerado a cada build a partir do texto de cada página. Inclui os nomes de municípios do PAR, dos encontros e do Prêmio.
- `assets/js/main.js`: um bloco por componente, cada um só age se o elemento existir na página.
- `assets/css/paginas.css`: estilos das páginas internas (capa de página, margem, sequência, componentes de cada página).

## O que mudou da v1.0 para a v1.2 na home

| Requisito | Mudança | Situação |
|---|---|---|
| RF04 | Barra de acessibilidade (tamanho de fonte e contraste) retirada; local e data só na anotação "Caderno da Bahia" da capa | Feito |
| RF04.5 | "Fale conosco" visível em todas as larguras: botão com texto a partir de 640 px, ícone de envelope com nome acessível abaixo disso | Feito |
| RF04.2–3 | Menu indica a seção e a página atual (`aria-current`) | Feito |
| RF02.2 / RF07 | Botão da Lição 2 passou a "Abra a folha do seu município" (leva ao campo da capa); o título do bloco virou "O seu município no caderno" | Feito |
| RF07 | Todas as chamadas levam às páginas reais da Fase 1 (não há mais avisos de "página a desenvolver") | Feito |
| RF42.4 | Grafismo "A Bahia aprende com a Bahia" só na Lição 5; saiu do rodapé | Feito |
| RF42.1 | Faixa "Quem faz parte" acima do rodapé em todas as páginas (exceto Quem somos, ver decisões) | Feito |
| RF42 / CA42.3 | Integrantes sem logo aparecem com o nome completo | Feito |
| RF05 | Busca só no painel do cabeçalho; não há página `/busca` | Feito |
| RF01, RF51, RF43 | Sem mudança de texto ou comportamento | Mantido |

## Páginas internas

| Página | Arquivo | Destaques do protótipo | Chamadas (CTAs) |
|---|---|---|---|
| Quem somos (RF13) | `quem-somos.html` | Texto "O que é" em blocos; as quatro ações levam às páginas; grade das 14 instituições com logo acima do nome, FIEB primeiro como Articuladora, sem link externo | Visão e propósito, Histórico, Como atuamos?, O desafio da Bahia |
| Visão e propósito (RF14) | `visao-e-proposito.html` | Visão acima, propósito abaixo, em tipo grande | Quem somos, Como atuamos? |
| Histórico (RF52) | `historico.html` | Um ano por página do caderno; abre em 2026; botões ano anterior/próximo e lista de anos (setas ← →); virar de página desligado com redução de movimento; sem JavaScript, os anos aparecem em sequência. Abaixo: Visitas técnicas e Participações em eventos (5) | Páginas de cada ação; folhas de Macururé e Quixabeira |
| Como atuamos? (RF15) | `como-atuamos.html` | As quatro frentes, cada uma com a sua página | PAR, Nossas formações, Encontros, Prêmio, Painel, folha do município |
| O desafio da Bahia (RF16) | `o-desafio-da-bahia.html` | Régua 56% × 80% com fonte, ano, atualização e lugar da metodologia; 24ª posição | "Abra a folha do seu município", "Acessar o Painel…" |
| Nossas formações (RF18) | `nossas-formacoes.html` | As quatro formações com ano, resumo e imagem | Conheça o PAR, Saiba mais sobre os encontros, Saiba mais |
| PAR (RF19) | `par.html` | Mapa com exatamente os 31 municípios (conferido no build), ligado à lista: passar o mouse, tocar ou Tab mostra o nome; quatro trilhas | Nossas formações, folha do município |
| Encontros territoriais (RF20) | `encontros-territoriais.html` | Tabela ordenável por data, município e participantes (`aria-sort` + aviso para leitor de tela); no celular, cartões; "Ver álbum de fotos" abre o Flickr em nova aba, com aviso | — |
| Lideranças Transformacionais (RF21) | `liderancas-transformacionais.html` | Ficha (datas, local, certificados), texto integral, fotos | — |
| Alfabetização Inclusiva (RF21) | `alfabetizacao-inclusiva.html` | Ficha, texto integral, três aulas, card do YouTube sem link até o envio (PD09) | — |
| Painel da Educação dos Municípios (RF47) | `painel-da-educacao.html` | Texto do Observatório; botão abre o Power BI em janela modal; fontes MEC, Inep e IBGE | "Acessar o Painel…", folha do município, O desafio da Bahia |
| Prêmio Município Alfabetizador (RF25) | `premio.html` | Edições 2026 e 2025, cada uma com data, local, número, categorias com o critério da edição e lista de municípios; 2025 com link de fotos, 2026 sem | Folha do município, Histórico |
| Fale conosco (RF40) | `fale-conosco.html` | Contatos; formulário com validação junto a cada campo e resumo dos erros; contador de caracteres; aceite da Política; Município preenchido com a cidade da localização; honeypot, limite de envios e espaço do CAPTCHA; **envio simulado** com confirmação e falha (`?falha`) que preserva o texto | Política de Privacidade |
| Política de Privacidade (RF44) | `privacidade.html` | Texto integral da PL-CORP.001 v02 (sem cabeçalho de assinatura e sem manifesto de assinaturas) | — |
| Termos de Uso (RF44) | `termos-de-uso.html` | Aviso de texto em preparação (ver conflito C1) | Política de Privacidade, Fale conosco |

Todas as páginas internas têm: capa de página no papel pautado com "Você está em", anotação à mão com a seção, e a sequência "página anterior / próxima página" na ordem do menu.

## Decisões tomadas nesta rodada (a validar)

1. **Faixa "Quem faz parte" omitida em Quem somos.** A página já mostra a grade completa; repetir as 14 logos logo abaixo, com link para a própria página, seria redundante. Nas demais páginas a faixa aparece (RF42.1).
2. **Visitas técnicas e Participações em eventos** ficam abaixo das páginas de 2025 e 2026, com atalhos nas páginas dos anos. O texto de visitas cobre os dois anos.
3. **Encontro de Salvador:** a tabela usa "auditório da Federação das Indústrias do Estado da Bahia (FIEB)", corrigindo a ordem das palavras do texto.
4. **Grafias de municípios do Prêmio 2026** corrigidas nas listas (Ibicuí, Conceição do Almeida, Lajedão, Botuporã, Érico Cardoso).
5. **Títulos de seção e microtextos de navegação** criados pela Esfera (por exemplo, "Quanto falta para a meta", "Os sete encontros", "Envie uma mensagem", "O seu município no caderno"). Os textos de conteúdo são os dos Textos Etapa 1 (RN12).

## Ajustes pedidos pelo cliente em 19/11/2026 (v1.2.1)

1. **Legenda do mapa da capa:** "Sem resultado na planilha" passou a "Sem resultados". Na folha, "Sem metas anuais na planilha" passou a "Sem metas anuais".
2. **Barra de acessibilidade:** já tinha saído na v1.2 (RF04); confirmado que não existe em nenhuma página.
3. **Cabeçalho:** a ordem passou a ser Fale conosco, Buscar e Menu.
4. **Folha do município:** saiu "Ver os dados em tabela". O gráfico mantém a descrição textual com todos os valores para leitores de tela.
5. **Folha do município:** saíram "Ver o painel completo", "Copiar o link desta folha" e "Escolher outro município". **Diverge do RF51 e do RF07**, que pedem "Ver o painel completo" na folha; o Painel continua acessível pela Lição 2, pela Lição 3 e pela página do Painel. Registrar a mudança no documento de requisitos.
6. **Lição 1:** o título passou a "Movimento Bahia pela Educação". O texto de abertura agora é o primeiro parágrafo de "O que é", sem alteração.

## Ajustes pedidos pelo cliente em 20/11/2026 (v1.3)

1. **Rodapé redistribuído:**
   - No computador, a marca e o e-mail ficam à esquerda e as três colunas do menu ocupam toda a largura (Nossas ações mais larga).
   - Os subitens de Nossas formações aparecem com travessão, sem recuo.
   - No tablet, a marca fica em uma linha e as três colunas abaixo.
   - No celular, tudo é centralizado e as colunas são separadas por linhas.
2. **Visão e propósito:** saiu a tipografia grande; a página usa o texto padrão (H2 + parágrafo), como as demais.
3. **Páginas internas padronizadas para o CMS (exceto o Histórico):**
   - Todas seguem o mesmo modelo: capa + texto com margem + blocos de uma lista fechada (itens, mapa com lista, tabela, grade de listas, grade de logos, indicador).
   - Fichas, números, botões de acesso, contatos e vídeo passaram para a margem.
   - Cada parte traz `data-bloco="tipo"` no HTML.
   - Detalhes em `docs/modelo-pagina-interna.md`.
4. **PAR:**
   - O mapa ficou menor: no máximo 380 px de largura e 62% da altura da tela, para caber inteiro.
   - A lista dos 31 municípios fica ao lado, em três colunas.

## Decisões do cliente em 20/11/2026 (v1.4)

| Ponto | Decisão | O que mudou no protótipo |
|---|---|---|
| Cookies | Criar um texto | Nova página **Política de Cookies** (`cookies.html`, rota `/cookies`), redigida pela Esfera para validação do Sistema FIEB e do DPO. Ligada no rodapé e no aviso de cookies; botão "Preferências de cookies" na margem |
| Prêmio 2026 | Manter 62 reconhecidos | Mantido; nota de conflito retirada |
| Prêmio 2026 no passado | Manter assim | Sem mudança |
| Encontros | Usar 1.156 | 1.156 na home, Como atuamos?, Nossas formações e Encontros territoriais |
| Trechos dos Textos Etapa 1 | Manter como no arquivo; a comunicação confere depois | Sem mudança |
| Grafias do Prêmio 2026 | Validadas | Sem mudança |
| Folha sem "Ver o painel completo" | Ok | Registrar no documento de requisitos |
| Faixa de logos em Quem somos | Manter como está (omitida) | Sem mudança |
| Fotos pendentes | Deixar o espaço para definição | Espaços reservados mantidos; notas atualizadas |
| Fotos e logos | Autorizados | Notas atualizadas |
| Instagram | Usar | Pronto no código: ao preencher `instagram_url` em `data/config.json`, o link aparece no rodapé, na Lição 5 e no Fale conosco. **Falta o endereço do perfil** |
| Publicação | GitHub Pages depois | Sem mudança |

## Pendências que afetam o protótipo

| ID | Pendência |
|---|---|
| — | Endereço do perfil do Instagram |
| PD01 | Texto dos Termos de Uso (a página mostra aviso de texto em preparação; a decisão sobre o link continua aberta) |
| PD02 | Validação da Política de Cookies pelo Sistema FIEB e pelo DPO |
| PD09 | Link do YouTube das aulas da Alfabetização Inclusiva |
| PD13 | Metodologia resumida do ICA (O desafio da Bahia e Lição 2) |
| — | Textos encaminhados pelo cliente em 20/11 (ainda não recebidos nesta conversa): Termos de Uso, metodologia do ICA, evento do Sebrae em Feira de Santana |
| — | Fotos para os espaços reservados (lançamento, anúncio à imprensa, cerimônia de 2025, PAR, visitas técnicas, segunda foto de Lideranças, cinco eventos, destaque de seis encontros, cerimônia de 2026) |
| — | Arquivos das logos: Secretaria da Educação, Cátedra Sérgio Henrique Ferreira, Fundação Telefônica Vivo e Instituto Natura |
| RF40 | Arte das crianças do Fale conosco; serviço de envio de e-mail e de CAPTCHA (com a infraestrutura da FIEB) |
| — | Confirmar se a foto da capacitação na FIEB (2025) retrata o curso Lideranças Transformacionais |

## Limitações do protótipo

- **Envio do formulário:** simulado no navegador; nada é enviado. O limite de envios e o CAPTCHA serão feitos no servidor.
- **Painel na prévia publicada no Claude:** a página roda num quadro protegido que bloqueia a incorporação de outros sites, então o Power BI não carrega dentro da janela. Quando a página está dentro de outro site, a janela mostra um botão que abre o painel no site do Power BI, em nova aba. Fora de um quadro (portal publicado ou servidor local), a janela carrega o painel normalmente. A janela de erro também oferece "Abrir no Power BI".
- **Card do YouTube:** sem link e sem carregar nada do YouTube até o envio do endereço.
- **Localização:** pedida só na home (onde aparece a anotação "Caderno da Bahia"); o Fale conosco usa a cidade já identificada na visita.

## Verificações (Chrome headless)

- **Rolagem horizontal:** nenhuma nas 17 páginas em 360, 768, 1280 e 1440 px.
- **Console:** sem erros nas 17 páginas.
- **Links (RN15):** todos os links internos das 17 páginas, incluindo menus e rodapé, apontam para arquivos e âncoras existentes; o build bloqueia rota fora da Fase 1.
- **Busca:** "alfabetizacao" encontra 10 páginas; "Itatim" encontra o Prêmio; sem resultado mostra "Nada encontrado para …".
- **Tabela dos encontros:** ordena por clique e teclado e anuncia a ordem.
- **Histórico:** troca de ano por botões, lista e setas; foco vai para a página do ano; sem animação com redução de movimento.
- **Formulário:** erros junto aos campos e resumo com foco; sem o aceite não envia; confirmação; falha preserva o texto; Município preenchido com a cidade da visita.
- **Painel:** abre pela página do Painel, mostra o pedido de permissão quando não há consentimento, fecha com Esc e devolve o foco.
- **Menus:** desktop por teclado (Enter, setas, Esc) e mobile (acordeão leva à página).
- **Não verificado:** leitores de tela reais; Safari/iOS e Firefox; dispositivos físicos; desempenho; pedido de localização real (testes com `?semlocal`).
