# Portal Movimento Bahia pela Educação

Site em HTML, CSS e JavaScript puros. Não precisa de instalação nem de compilação: basta publicar os arquivos desta pasta.

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `index.html` | Página inicial |
| `sobre/`, `acoes/`, `participe/`, `privacidade/`, `cookies/` | Demais páginas, cada uma em seu `index.html` |
| `404.html` | Página não encontrada |
| `assets/css/portal.css` | Estilos |
| `assets/js/portal.js` | Comportamentos: menu, busca, mapa, carrosséis, cookies e formulário |
| `assets/js/config.js` | Endereço do Painel (Power BI) e do envio do Fale conosco |
| `assets/dados/` | Textos da busca (`busca.json`) e dados dos municípios (`municipios.js`) |
| `assets/imagens/`, `assets/fontes/`, `assets/marca/` | Imagens, fontes e logotipos |

O cabeçalho, o menu, o rodapé e o aviso de cookies são iguais em todas as páginas e estão marcados com comentários no HTML (por exemplo, `<!-- Cabeçalho -->`). Ao mudar um deles, repita a mudança nas outras páginas. Ao mudar o texto de uma página, atualize também o `busca.json`.

Para ver no computador, abra a pasta com um servidor local, como a extensão Live Server do VS Code.

## Fale conosco

O formulário está pronto na página, com a validação dos campos, e **aguarda o serviço de envio**: as credenciais de SMTP ou uma API de disparo de e-mail.

Quando o serviço existir, informe o endereço em `contato.endpoint`, no `assets/js/config.js`. O formulário envia um `POST` em JSON com `nome`, `email`, `municipio`, `mensagem` e `aceite`, e espera uma resposta de sucesso (200). O campo `site` fica escondido na página: se vier preenchido, o envio é de um robô e deve ser descartado.

As credenciais ficam no serviço de envio, nunca nestes arquivos. Enquanto o endereço estiver vazio, a página avisa que o envio ainda não está disponível e indica o e-mail do Movimento.
