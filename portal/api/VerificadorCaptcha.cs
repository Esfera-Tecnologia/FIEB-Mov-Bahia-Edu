using System.Text.Json.Serialization;
using Microsoft.Extensions.Options;

namespace MovimentoBahia.Contato;

/// <summary>Confere no provedor a resposta do CAPTCHA. Os três serviços usam o mesmo formato de consulta.</summary>
public sealed class VerificadorCaptcha(HttpClient http, IOptions<OpcoesContato> opcoes)
{
    private static readonly Dictionary<string, string> Enderecos = new()
    {
        ["turnstile"] = "https://challenges.cloudflare.com/turnstile/v0/siteverify",
        ["recaptcha"] = "https://www.google.com/recaptcha/api/siteverify",
        ["hcaptcha"] = "https://api.hcaptcha.com/siteverify",
    };

    public static bool Conhece(string provedor) => provedor == "" || Enderecos.ContainsKey(provedor);

    public async Task<bool> ConferirAsync(string? resposta, CancellationToken ct)
    {
        var c = opcoes.Value.Captcha;
        if (c.Provedor == "") return true;
        if (string.IsNullOrEmpty(resposta)) return false;

        using var corpo = new FormUrlEncodedContent(new Dictionary<string, string> { ["secret"] = c.ChaveSecreta, ["response"] = resposta });
        using var r = await http.PostAsync(Enderecos[c.Provedor], corpo, ct);
        r.EnsureSuccessStatusCode();
        return (await r.Content.ReadFromJsonAsync<Resultado>(ct))?.Sucesso == true;
    }

    private sealed record Resultado([property: JsonPropertyName("success")] bool Sucesso);
}
