# Portal Movimento Bahia pela Educação

Site em HTML, CSS e JavaScript puros, que não precisa de compilação, e um serviço pequeno em .NET que envia por e-mail as mensagens do Fale conosco.

Publique como site todos os arquivos desta pasta, **menos `servico-contato/`**, que é publicado à parte (veja [Fale conosco](#fale-conosco)).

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
| `servico-contato/` | Serviço de envio do Fale conosco (ASP.NET Core, .NET 10) |

O cabeçalho, o menu, o rodapé e o aviso de cookies são iguais em todas as páginas e estão marcados com comentários no HTML (por exemplo, `<!-- Cabeçalho -->`). Ao mudar um deles, repita a mudança nas outras páginas. Ao mudar o texto de uma página, atualize também o `busca.json`.

Para ver no computador, abra a pasta com um servidor local, como a extensão Live Server do VS Code.

## Fale conosco

A página envia a mensagem ao serviço da pasta `servico-contato/`, que valida os campos e entrega o e-mail ao servidor SMTP. O serviço precisa rodar em um servidor que alcance o SMTP.

### 1. Configurar

Em `servico-contato/appsettings.json`, seção `Contato`:

| Campo | Valor |
|---|---|
| `Remetente` | **Preencher:** endereço autorizado a enviar pelo SMTP |
| `Destinatario` | Quem recebe as mensagens. Já vem com o e-mail do Movimento; aceita mais de um, separados por vírgula |
| `Smtp` | Já preenchido: `Mailingsesi`, porta 25, sem usuário, senha nem TLS |
| `LimitePorEndereco`, `JanelaMinutos` | Limite de envios por endereço IP: 5 a cada 10 minutos |
| `ProxiesConfiaveis` | IPs do proxy ou balanceador, se houver um na frente. Sem isso, todos os visitantes contam como um só no limite |
| `OrigensPermitidas` | Endereço do portal, só se o serviço ficar em outro domínio |
| `Captcha` | Deixar vazio: a página ainda não tem CAPTCHA |

Os mesmos campos podem vir de variáveis de ambiente, como `Contato__Remetente`.

### 2. Publicar

Para gerar os arquivos é preciso o SDK do .NET 10; para rodar, o ASP.NET Core Runtime 10.

```
dotnet publish servico-contato -c Release -o publicado
```

O serviço deve responder em `/api/contato`, no mesmo domínio do site. Se o endereço for outro, ajuste `contato.endpoint` em `assets/js/config.js`.

### 3. Testar

1. No servidor, dentro da pasta publicada, rode `dotnet MovimentoBahia.Contato.dll --testar-envio`. O comando envia uma mensagem de teste e mostra o resultado ou o erro do SMTP.
2. Abra `/api/contato/situacao` no navegador: deve responder `configurado`.
3. Envie uma mensagem pela página Fale conosco e confira a chegada.

O serviço não guarda as mensagens nem registra dados pessoais no log. Se o envio falhar, a página avisa, mantém o que a pessoa escreveu e indica o e-mail do Movimento.
