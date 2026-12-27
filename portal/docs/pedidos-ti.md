# Pedidos para a TI da FIEB

O portal está em https://github.com/admniti/mov-ba-educacao, na branch `main`. São arquivos HTML, CSS e JavaScript, prontos para publicar a partir da raiz do repositório.

1. **Endereço do site:** domínio definitivo, com ou sem `www`, e certificado HTTPS. Com ele, completamos o mapa do site para buscadores e a imagem que aparece ao compartilhar o link.
2. **Homologação:** endereço de teste para a validação antes da publicação, se houver.
3. **Envio do Fale conosco:** o formulário está pronto e aguarda uma destas opções:
   - as credenciais de SMTP (servidor, porta, tipo de segurança e conta de envio); ou
   - uma API de disparo de e-mail (endereço e documentação).

   Informar também a caixa que vai receber as mensagens. Por segurança, combinar um canal próprio para as senhas, fora do Git, de chat e de e-mail.
4. **Proteção contra envios automáticos:** dizer se a FIEB já usa um serviço de CAPTCHA. Ele entra junto com o envio do formulário.
5. **Página 404:** configurar o servidor para mostrar o arquivo `404.html` quando o endereço não existir.
6. **Conteúdo incorporado:** confirmar que o relatório do Power BI continua com "Publicar na Web" ativo e que os álbuns do Flickr são públicos.
