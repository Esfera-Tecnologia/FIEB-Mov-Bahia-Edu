namespace MovimentoBahia.Contato;

/// <summary>
/// Configuração do serviço: seção "Contato" do appsettings.json. Uma variável de ambiente de mesmo nome
/// (ex.: Contato__Remetente) vale mais que o arquivo. Se um dia houver senha, use só a variável de ambiente.
/// </summary>
public sealed class OpcoesContato
{
    public string Destinatario { get; set; } = "";
    public string Remetente { get; set; } = "";
    public string NomeRemetente { get; set; } = "";
    public OpcoesSmtp Smtp { get; set; } = new();
    public OpcoesCaptcha Captcha { get; set; } = new();

    /// <summary>Quantas mensagens o mesmo endereço IP pode enviar a cada <see cref="JanelaMinutos"/> minutos.</summary>
    public int LimitePorEndereco { get; set; } = 5;
    public int JanelaMinutos { get; set; } = 10;

    /// <summary>IPs dos balanceadores ou proxies na frente deste serviço, para reconhecer o IP de quem envia.</summary>
    public string[] ProxiesConfiaveis { get; set; } = [];

    /// <summary>Endereços do portal, só se o serviço ficar em outro domínio. Ex.: https://www.exemplo.org.br</summary>
    public string[] OrigensPermitidas { get; set; } = [];

    public IEnumerable<string> Pendencias()
    {
        if (Destinatario == "") yield return "Contato__Destinatario";
        if (Remetente == "") yield return "Contato__Remetente";
        if (Smtp.Servidor == "") yield return "Contato__Smtp__Servidor";
        if (Captcha.Provedor != "" && Captcha.ChaveSecreta == "") yield return "Contato__Captcha__ChaveSecreta";
    }
}

public sealed class OpcoesSmtp
{
    public string Servidor { get; set; } = "";
    public int Porta { get; set; } = 587;

    /// <summary>StartTls (porta 587), SslOnConnect (porta 465) ou None (só para servidor interno sem TLS).</summary>
    public MailKit.Security.SecureSocketOptions Seguranca { get; set; } = MailKit.Security.SecureSocketOptions.StartTls;
    public string Usuario { get; set; } = "";
    public string Senha { get; set; } = "";
}

public sealed class OpcoesCaptcha
{
    /// <summary>turnstile, recaptcha, hcaptcha ou vazio (sem CAPTCHA). Só ligar depois de incluir o CAPTCHA na página.</summary>
    public string Provedor { get; set; } = "";
    public string ChaveSecreta { get; set; } = "";
}
