# Modelo de página interna (padrão para o CMS)

Todas as páginas internas da Fase 1, exceto o Histórico, seguem o mesmo modelo. A ideia é que, no CMS, o editor monte uma página escolhendo blocos de uma lista fechada, sem criar layout novo.

```
Página interna
├── Capa (obrigatória)
├── Texto com margem (opcional, no máximo 1)
├── Blocos (0 a n, em qualquer ordem)
└── Sequência "página anterior / próxima página" (automática, pela ordem do menu)
```

O cabeçalho, a faixa "Quem faz parte" e o rodapé vêm do layout e não são editados na página. No HTML, cada parte traz `data-bloco="tipo"`, que indica o componente do CMS correspondente.

## 1. Capa — `data-bloco="capa"`

| Campo | Obrigatório | Observação |
|---|---|---|
| Título (H1) | Sim | — |
| Anotação à mão | Sim | Texto curto ao lado da seção, como "quem somos" ou "nossas formações · PAR" |
| Texto de abertura | Não | Um parágrafo |
| Seção e trilha "Você está em" | Automáticas | Vêm do menu |

## 2. Texto com margem — `data-bloco="texto-margem"`

O texto ocupa a coluna principal. A margem fica ao lado no computador e abaixo do texto no celular.

**Coluna principal (texto rico):**
- parágrafos, H2 e H3;
- listas;
- lista de links com seta (`pg-acoes`);
- figuras: 1 ou 2 fotos, com legenda e crédito, ou espaço de foto pendente;
- itens compactos (componente 3.1, variante compacta);
- formulário (só no Fale conosco).

**Margem (widgets, cada um com uma anotação à mão como título):**

| Widget | Uso |
|---|---|
| Links | "continue lendo", "no caderno" |
| Números | Número grande + legenda; só dados confirmados, com fonte no texto |
| Ficha | Pares "rótulo / valor", como quando, onde, certificados |
| Botão de acesso | Ex.: "Acessar o Painel da Educação dos Municípios" |
| Fontes | Sigla + nome |
| Contatos | E-mail, nome, telefone |
| Card de vídeo | YouTube |
| Imagem | Ex.: arte das crianças |

## 3. Blocos

Cada bloco ocupa a largura total e tem o mesmo cabeçalho:
- rótulo à mão (opcional, por exemplo "2ª edição");
- título H2;
- texto de abertura (opcional);
- ficha (opcional).

O fundo alterna entre papel claro e papel creme, conforme a opção "fundo alternativo".

| Tipo (`data-bloco`) | Componente | Onde é usado |
|---|---|---|
| `itens` | Lista editorial: rótulo (número ou ano à mão + texto curto) · título · texto · links · mídia opcional (foto, mapa, lista de datas). Variante compacta, sem mídia | Como atuamos?, Nossas formações, trilhas do PAR, aulas da Alfabetização Inclusiva |
| `mapa-lista` | Mapa da Bahia com municípios destacados + lista ligada ao mapa | PAR |
| `tabela` | Tabela ordenável, que vira cartões no celular | Encontros territoriais |
| `grade-listas` | Colunas com título, critério, lista e observação | Prêmio (uma por edição) |
| `grade-logos` | Logo + papel + nome das instituições | Quem somos |
| `indicador` | Régua do indicador × meta, com fonte, ano, atualização e metodologia, em faixa roxa | O desafio da Bahia |

## Composição de cada página

| Página | Capa | Texto com margem | Blocos |
|---|---|---|---|
| Quem somos | ✓ | O que é + continue lendo | grade-logos |
| Visão e propósito | ✓ | Visão e propósito + continue lendo | — |
| Como atuamos? | ✓ | — | itens |
| O desafio da Bahia | ✓ | Texto + números, botão do Painel, links | indicador |
| Nossas formações | ✓ | — | itens |
| PAR | ✓ | Texto + números, links | mapa-lista, itens (compacto) |
| Encontros territoriais | ✓ | Texto + números, links | tabela |
| Lideranças Transformacionais | ✓ | Texto, figuras + ficha, links | — |
| Alfabetização Inclusiva | ✓ | Texto, figura, itens compactos + ficha, vídeo, links | — |
| Painel da Educação dos Municípios | ✓ | Texto + botão de acesso, fontes, links | — |
| Prêmio Município Alfabetizador | ✓ | Texto + links das edições | grade-listas (2) |
| Fale conosco | ✓ | Formulário + contatos, imagem | — |
| Termos de Uso | ✓ (com aviso) | — | — |
| Política de Cookies | ✓ | Texto com tabela + sumário, botão Preferências de cookies, links | — |

## Exceções

- **Histórico:** tem um componente próprio, um ano por página do caderno, com troca de ano. Fica fora do modelo, como combinado.
- **Política de Privacidade:** documento longo com sumário fixo. É importado do PDF e não é montado por blocos.
