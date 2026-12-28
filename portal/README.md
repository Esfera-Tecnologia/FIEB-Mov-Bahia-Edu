# Portal Movimento Bahia pela Educação — Fase 1

Código de produção do portal. Site estático (HTML, CSS e JavaScript), sem banco de dados, mais um serviço pequeno em .NET que envia as mensagens do Fale conosco por e-mail.

O protótipo (pastas `v1/`, `v2/`, `v3/` e `src/`, fora desta pasta) não é usado aqui e não vai para produção.

## Pastas

| Pasta | O que é |
|---|---|
| `site/` | **O que vai para o servidor.** Gerada pelo build. Não editar à mão. |
| `api/` | Serviço do Fale conosco (ASP.NET Core, .NET 10). |
| `conteudo/compartilhados/` | Trechos comuns, um arquivo cada: `_Layout`, `_Head`, `_Cabecalho`, `_MenuCelular`, `_Membros`, `_JanelaPainel`, `_Rodape`, `_AvisoCookies`, `_Capa` etc. |
| `conteudo/paginas/` | O conteúdo próprio de cada página. |
| `conteudo/dados/` | Menu, municípios, Prêmio, encontros, membros e Política de Privacidade. |
| `conteudo/portal.json` | Configuração: endereço do site, formulário e CAPTCHA. `portal.homologacao.json` traz só o que muda em homologação. |
| `recursos/` | Estilos, scripts, imagens, fontes e marca. |
| `gerador/`, `build.py` | Montam `site/`. |
| `testes/` | Servidor local e conferência automática. |
| `docs/` | [Passagem para o .NET](docs/dotnet.md) e [pedidos para a TI](docs/pedidos-ti.md). |

Cada trecho comum existe uma única vez no código-fonte. Nas páginas de `site/` o cabeçalho e o rodapé aparecem completos porque o build já entrega cada página montada, como o Razor faz ao responder.

## Gerar o site

Requer Python 3.12 ou mais novo.

```
pip install -r requirements.txt
python3 build.py                                        # produção, em site/
python3 build.py --ambiente homologacao --saida saida   # homologação: fora dos buscadores e com o formulário ligado
```

O build para com uma mensagem quando um link aponta para página inexistente, um arquivo citado não existe ou um município está com o nome errado.

## Mudanças comuns

| Para mudar | Edite |
|---|---|
| Texto de uma página | `conteudo/paginas/<página>.html` |
| Título e imagem da capa | bloco `@pagina` no início da página (`capa`) |
| Item do menu | `conteudo/dados/navegacao.json` (vale para cabeçalho, celular, rodapé, trilha e sitemap) |
| Endereço do Painel, Prêmio, PAR, encontros, membros | `conteudo/dados/conteudo.json` |
| Cabeçalho, rodapé, aviso de cookies | `conteudo/compartilhados/` |

Nos links, escreva a rota (`href="/acoes/premio"`). Depois de qualquer mudança, rode o build e envie `site/` junto.

Fotos novas: WebP com até 1.600 px de largura. Se houver também `<nome>-800.webp`, o celular baixa a versão menor.

## Publicar no IIS

1. Preencha `site_url` em `conteudo/portal.json` com o endereço definitivo (ex.: `https://www.exemplo.org.br`) e rode o build. Isso cria o sitemap, o endereço canônico, a imagem de compartilhamento e o HSTS.
2. Copie o conteúdo de `site/` para a pasta do site. O `web.config` já traz página 404, cabeçalhos de segurança, tipos de arquivo e cache.
3. Ligue a compressão estática do IIS e o redirecionamento de HTTP para HTTPS.
4. Se o site ficar em um subcaminho, use `python3 build.py --base /caminho/`.

Em outro servidor (Nginx, Apache), repita os cabeçalhos e a página 404 que estão no `web.config`.

## Ligar o Fale conosco

O formulário está pronto e **desligado em produção** (`"ativo": false`): a página mostra e-mail e telefone. Para ligar:

1. No servidor, instale o ASP.NET Core Hosting Bundle do .NET 10.
2. Publique o serviço: `dotnet publish api -c Release -o publicado`. No IIS, crie dentro do site um aplicativo com o nome `api` apontando para essa pasta.
3. Defina as variáveis de ambiente do aplicativo. **Senhas nunca entram no Git nem em `appsettings.json`.**

   | Variável | Exemplo |
   |---|---|
   | `Contato__Destinatario` | quem recebe; já vem com o e-mail do Movimento (aceita mais de um, separados por vírgula) |
   | `Contato__Remetente` | conta autorizada a enviar |
   | `Contato__Smtp__Servidor` / `Contato__Smtp__Porta` | já em `appsettings.json`: `Mailingsesi` / `25` |
   | `Contato__Smtp__Seguranca` | já em `appsettings.json`: `None` (`StartTls` ou `SslOnConnect` se o servidor passar a ter TLS) |
   | `Contato__Smtp__Usuario` / `Contato__Smtp__Senha` | se o servidor exigir |
   | `Contato__Captcha__Provedor` / `Contato__Captcha__ChaveSecreta` | `turnstile`, `recaptcha` ou `hcaptcha` |
   | `Contato__ProxiesConfiaveis__0` | IP do balanceador, se houver |

4. Na pasta publicada, rode `dotnet MovimentoBahia.Contato.dll --testar-envio`: envia uma mensagem de teste e mostra o erro do SMTP, se houver. Depois abra `/api/contato/situacao`: deve responder `configurado`.
5. Em `conteudo/portal.json`, ponha `"ativo": true` e, se houver CAPTCHA, o mesmo provedor e a **chave de site** (pública). Rode o build e publique `site/`. O build libera o provedor na política de segurança.
6. Envie uma mensagem de teste e confira a chegada.

O serviço valida os campos de novo, limita os envios por endereço IP (5 a cada 10 minutos), tem campo oculto contra robôs, não guarda mensagens e não registra dados pessoais no log.

## A confirmar com o Sistema FIEB

- **Termos de Uso fora do portal.** Retirados em 27/12/2026: o texto não foi fornecido e o portal mantém a Política de Privacidade completa. O documento de requisitos (RF42 e RF44) prevê a página, então a retirada precisa do aceite do Sistema FIEB. Para recolocar: crie `conteudo/paginas/termos-de-uso.html` com a rota `/termos-de-uso`, acrescente o item em `rodape` no `navegacao.json` e rode o build. Rodapé, busca e sitemap se atualizam sozinhos.
- **Política de Cookies sem localização.** Retirado o trecho em 27/12/2026, porque o portal não pede mais a localização.

## Conferir

```
node testes/servidor.mjs site 8080
cd testes && npm install && URL=http://localhost:8080 npm test
```

Abre todas as páginas em quatro larguras e verifica erros, links, imagens, acessibilidade (WCAG 2.1 AA) e os fluxos: busca, folha do município, Painel, álbuns, cookies, menu do celular e formulário.
