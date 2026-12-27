"""Arquivos para o servidor e para os buscadores: web.config (IIS), cabeçalhos de segurança, robots.txt e sitemap.xml."""
import base64
import hashlib
import html

from .recursos import SCRIPT_ANIMACAO

# Serviços de CAPTCHA aceitos: script, objeto criado por ele no navegador e endereços liberados na política de conteúdo
CAPTCHAS = {
    "turnstile": ("https://challenges.cloudflare.com/turnstile/v0/api.js", "turnstile", ["https://challenges.cloudflare.com"]),
    "recaptcha": ("https://www.google.com/recaptcha/api.js", "grecaptcha", ["https://www.google.com/recaptcha/", "https://www.gstatic.com/recaptcha/"]),
    "hcaptcha": ("https://js.hcaptcha.com/1/api.js", "hcaptcha", ["https://hcaptcha.com", "https://*.hcaptcha.com"]),
}


def captcha(cfg):
    """Dados do CAPTCHA para o navegador, ou None enquanto não houver provedor e chave."""
    c = cfg["contato"]["captcha"]
    if not (cfg["contato"]["ativo"] and c["provedor"] and c["chave_site"]):
        return None
    if c["provedor"] not in CAPTCHAS:
        raise SystemExit(f'portal.json: provedor de CAPTCHA desconhecido: {c["provedor"]}. Use um destes: {", ".join(CAPTCHAS)}.')
    script, objeto, _ = CAPTCHAS[c["provedor"]]
    return {"script": script, "objeto": objeto, "chaveSite": c["chave_site"]}


def cabecalhos(cfg):
    extra = CAPTCHAS[cfg["contato"]["captcha"]["provedor"]][2] if captcha(cfg) else []
    resumo = base64.b64encode(hashlib.sha256(SCRIPT_ANIMACAO.encode()).digest()).decode()
    csp = {
        "default-src": ["'self'"],
        "script-src": ["'self'", f"'sha256-{resumo}'", *extra],
        "style-src": ["'self'", "'unsafe-inline'"],
        "img-src": ["'self'", "data:"],
        "connect-src": ["'self'", *extra],
        "frame-src": ["https://app.powerbi.com", "https://embedr.flickr.com", "https://*.flickr.com", *extra],
        "object-src": ["'none'"],
        "base-uri": ["'self'"],
        "form-action": ["'self'"],
        "frame-ancestors": ["'self'"],
    }
    h = {
        "Content-Security-Policy": "; ".join(f"{k} {' '.join(v)}" for k, v in csp.items()),
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "SAMEORIGIN",
        "Referrer-Policy": "strict-origin-when-cross-origin",
        "Permissions-Policy": "geolocation=(), camera=(), microphone=(), payment=()",
    }
    if cfg["site_url"].startswith("https://"):
        h["Strict-Transport-Security"] = "max-age=31536000"
    if not cfg["indexar"]:
        h["X-Robots-Tag"] = "noindex, nofollow"
    return h


def web_config(cfg):
    linhas = "\n".join(f'          <remove name="{k}" />\n          <add name="{k}" value="{html.escape(v)}" />' for k, v in cabecalhos(cfg).items())
    return f"""<?xml version="1.0" encoding="utf-8"?>
<!-- Gerado por build.py (gerador/servidor.py). inheritInChildApplications="false": não afeta o serviço de contato em /api. -->
<configuration>
  <location path="." inheritInChildApplications="false">
    <system.webServer>
      <defaultDocument>
        <files>
          <clear />
          <add value="index.html" />
        </files>
      </defaultDocument>
      <directoryBrowse enabled="false" />
      <httpErrors errorMode="Custom" existingResponse="Auto">
        <remove statusCode="404" />
        <error statusCode="404" path="404.html" responseMode="File" />
      </httpErrors>
      <staticContent>
        <remove fileExtension=".webp" />
        <mimeMap fileExtension=".webp" mimeType="image/webp" />
        <remove fileExtension=".woff2" />
        <mimeMap fileExtension=".woff2" mimeType="font/woff2" />
        <remove fileExtension=".json" />
        <mimeMap fileExtension=".json" mimeType="application/json" />
        <clientCache cacheControlMode="UseMaxAge" cacheControlMaxAge="00:05:00" />
      </staticContent>
      <urlCompression doStaticCompression="true" />
      <httpProtocol>
        <customHeaders>
          <remove name="X-Powered-By" />
{linhas}
        </customHeaders>
      </httpProtocol>
    </system.webServer>
  </location>
  <!-- Os arquivos de assets levam ?v= no endereço, que muda quando o conteúdo muda: podem ficar 1 ano no navegador -->
  <location path="assets" inheritInChildApplications="false">
    <system.webServer>
      <staticContent>
        <clientCache cacheControlMode="UseMaxAge" cacheControlMaxAge="365.00:00:00" />
      </staticContent>
    </system.webServer>
  </location>
</configuration>
"""


def robots(cfg):
    if not cfg["indexar"]:
        return "User-agent: *\nDisallow: /\n"
    mapa = f"\nSitemap: {cfg['site_url']}{cfg['base']}sitemap.xml\n" if cfg["site_url"] else ""
    return "User-agent: *\nAllow: /\n" + mapa


def sitemap(enderecos):
    itens = "\n".join(f"  <url><loc>{html.escape(u)}</loc></url>" for u in enderecos)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{itens}\n</urlset>\n'
