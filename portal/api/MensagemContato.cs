using System.Net.Mail;

namespace MovimentoBahia.Contato;

/// <summary>Dados enviados pelo formulário do Fale conosco (recursos/scripts/fale-conosco.js).</summary>
public sealed record MensagemContato(
    string? Nome, string? Email, string? Municipio, string? Mensagem, bool Aceite, string? Site, string? Captcha)
{
    /// <summary>Campo oculto da página: só robôs preenchem.</summary>
    public bool PareceRobo => !string.IsNullOrEmpty(Site);

    public MensagemContato Limpa() => this with
    {
        Nome = UmaLinha(Nome), Email = UmaLinha(Email), Municipio = UmaLinha(Municipio), Mensagem = (Mensagem ?? "").Trim(),
    };

    /// <summary>Mesmas regras da página. Chamar depois de <see cref="Limpa"/>.</summary>
    public List<string> Validar()
    {
        var erros = new List<string>();
        if (Nome!.Length is < 2 or > 120) erros.Add("Informe o seu nome.");
        if (Email!.Length > 160 || !MailAddress.TryCreate(Email, out var e) || e.Address != Email || !e.Host.Contains('.'))
            erros.Add("Informe um e-mail válido, como nome@exemplo.com.br.");
        if (Municipio!.Length > 80) erros.Add("O nome do município está muito longo.");
        if (Mensagem!.Length < 10) erros.Add("Escreva uma mensagem com pelo menos 10 caracteres.");
        if (Mensagem.Length > 2000) erros.Add("A mensagem passa de 2.000 caracteres.");
        if (!Aceite) erros.Add("Para enviar, é preciso aceitar a Política de Privacidade.");
        return erros;
    }

    // Quebras de linha viram espaço: impede a injeção de cabeçalhos no e-mail
    private static string UmaLinha(string? t) =>
        string.Join(' ', (t ?? "").Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries));
}
