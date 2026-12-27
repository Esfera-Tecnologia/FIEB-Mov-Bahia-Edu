// Serviço do Fale conosco: recebe o formulário do portal e envia por e-mail. Sem banco de dados e sem guardar mensagens.
using System.Net;
using System.Threading.RateLimiting;
using Microsoft.AspNetCore.HttpOverrides;
using Microsoft.Extensions.Options;
using MovimentoBahia.Contato;

var builder = WebApplication.CreateBuilder(args);
builder.WebHost.ConfigureKestrel(k => k.Limits.MaxRequestBodySize = 32 * 1024);

builder.Services.Configure<OpcoesContato>(builder.Configuration.GetSection("Contato"));
builder.Services.AddSingleton<IEnvioMensagem, EnvioEmail>();
builder.Services.AddHttpClient<VerificadorCaptcha>(c => c.Timeout = TimeSpan.FromSeconds(10));

var opcoes = builder.Configuration.GetSection("Contato").Get<OpcoesContato>() ?? new OpcoesContato();
if (!VerificadorCaptcha.Conhece(opcoes.Captcha.Provedor))
    throw new InvalidOperationException($"Contato__Captcha__Provedor desconhecido: {opcoes.Captcha.Provedor}");

builder.Services.Configure<ForwardedHeadersOptions>(f =>
{
    f.ForwardedHeaders = ForwardedHeaders.XForwardedFor | ForwardedHeaders.XForwardedProto;
    foreach (var ip in opcoes.ProxiesConfiaveis) f.KnownProxies.Add(IPAddress.Parse(ip));
});
builder.Services.AddRateLimiter(l =>
{
    l.RejectionStatusCode = StatusCodes.Status429TooManyRequests;
    l.AddPolicy("envio", http => RateLimitPartition.GetFixedWindowLimiter(
        http.Connection.RemoteIpAddress?.ToString() ?? "",
        _ => new FixedWindowRateLimiterOptions { PermitLimit = opcoes.LimitePorEndereco, Window = TimeSpan.FromMinutes(opcoes.JanelaMinutos) }));
});

var app = builder.Build();
app.UseForwardedHeaders();
app.UseRateLimiter();

if (opcoes.Pendencias().ToList() is { Count: > 0 } faltam)
    app.Logger.LogWarning("Fale conosco sem configuração completa. Faltam: {Faltam}", string.Join(", ", faltam));

// No IIS, como aplicativo /api, a rota chega como /contato; rodando sozinho, como /api/contato
foreach (var prefixo in new[] { "", "/api" })
{
    app.MapPost($"{prefixo}/contato", ReceberAsync).RequireRateLimiting("envio");

    // Para a TI conferir a instalação: diz só se está configurado, sem mostrar valores
    app.MapGet($"{prefixo}/contato/situacao", (IOptions<OpcoesContato> o) =>
        o.Value.Pendencias().Any() ? Results.Json(new { situacao = "sem configuração" }, statusCode: 503) : Results.Ok(new { situacao = "configurado" }));
}

app.Run();

static async Task<IResult> ReceberAsync(MensagemContato recebida, IOptions<OpcoesContato> opcoes, VerificadorCaptcha captcha,
    IEnvioMensagem envio, ILogger<Program> log, CancellationToken ct)
{
    if (recebida.PareceRobo) return Results.Ok();   // o robô não fica sabendo que foi barrado

    var m = recebida.Limpa();
    if (m.Validar() is { Count: > 0 } erros) return Results.BadRequest(new { erros });

    if (opcoes.Value.Pendencias().Any())
    {
        log.LogError("Mensagem recusada: serviço sem configuração de e-mail.");
        return Results.StatusCode(StatusCodes.Status503ServiceUnavailable);
    }

    try
    {
        if (!await captcha.ConferirAsync(m.Captcha, ct))
            return Results.BadRequest(new { erros = new[] { "A verificação contra envios automáticos não foi aceita. Refaça a verificação e envie de novo." } });
        await envio.EnviarAsync(m, ct);
        log.LogInformation("Mensagem do Fale conosco enviada.");
        return Results.Ok();
    }
    catch (Exception ex) when (ex is not OperationCanceledException || !ct.IsCancellationRequested)
    {
        // O registro não leva nome, e-mail nem texto de quem escreveu (LGPD)
        log.LogError(ex, "Falha ao enviar a mensagem do Fale conosco.");
        return Results.StatusCode(StatusCodes.Status502BadGateway);
    }
}
