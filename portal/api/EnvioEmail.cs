using MailKit;
using MailKit.Net.Smtp;
using Microsoft.Extensions.Options;
using MimeKit;

namespace MovimentoBahia.Contato;

public interface IEnvioMensagem
{
    Task EnviarAsync(MensagemContato m, CancellationToken ct);
}

/// <summary>Envia a mensagem pelo servidor SMTP configurado. Para gravar em banco ou usar outro canal, basta outra implementação de IEnvioMensagem.</summary>
public sealed class EnvioEmail(IOptions<OpcoesContato> opcoes) : IEnvioMensagem
{
    public async Task EnviarAsync(MensagemContato m, CancellationToken ct)
    {
        var o = opcoes.Value;
        var email = new MimeMessage { Subject = $"Fale conosco do portal: {m.Nome}" };
        email.From.Add(new MailboxAddress(o.NomeRemetente, o.Remetente));
        email.To.AddRange(InternetAddressList.Parse(o.Destinatario));
        email.ReplyTo.Add(new MailboxAddress(m.Nome, m.Email!));   // "Responder" vai direto para quem escreveu
        email.Body = new TextPart("plain")
        {
            Text = $"""
                Nome: {m.Nome}
                E-mail: {m.Email}
                Município: {(m.Municipio is { Length: > 0 } x ? x : "não informado")}

                {m.Mensagem}

                --
                Enviado pelo formulário Fale conosco do portal. A pessoa aceitou a Política de Privacidade.
                """,
        };

        using var smtp = new SmtpClient { Timeout = 20_000 };
        await smtp.ConnectAsync(o.Smtp.Servidor, o.Smtp.Porta, o.Smtp.Seguranca, ct);
        if (o.Smtp.Usuario != "") await smtp.AuthenticateAsync(o.Smtp.Usuario, o.Smtp.Senha, ct);
        await smtp.SendAsync(new SendRequest(email), ct);
        await smtp.DisconnectAsync(true, ct);
    }
}
