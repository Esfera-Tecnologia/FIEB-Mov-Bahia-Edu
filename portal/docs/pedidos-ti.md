# Pedidos para a TI da FIEB

1. **Repositório e acesso:** endereço do Git da FIEB, usuário com permissão de envio e o nome da branch de publicação.
2. **Servidor:** confirmar IIS (versão), ambientes de homologação e produção e quem publica em cada um.
3. **Domínio:** endereço definitivo, com ou sem `www`, e certificado HTTPS. O endereço entra na configuração do portal antes da publicação.
4. **.NET:** instalar o ASP.NET Core Hosting Bundle do .NET 10 no servidor do Fale conosco. O .NET 8 deixou de ter suporte em novembro de 2026.
5. **E-mail do Fale conosco:** servidor SMTP, porta, tipo de segurança, conta de envio e caixa que recebe. As senhas são cadastradas direto no servidor, sem passar por Git, chat ou e-mail.
6. **CAPTCHA:** escolher Turnstile, reCAPTCHA v2 ou hCaptcha e criar as duas chaves (site e secreta) para os domínios de homologação e produção.
7. **Rede:** liberar a saída do servidor para o SMTP e para o provedor do CAPTCHA; informar o IP do balanceador, se houver.
8. **Conteúdo incorporado:** confirmar que o relatório do Power BI continua com "Publicar na Web" ativo e que os álbuns do Flickr são públicos.
9. **Operação:** cópia de segurança, monitoramento do endereço `/api/contato/situacao` e contato para incidentes.
