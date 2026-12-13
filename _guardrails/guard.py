"""guard.py — hook PreToolUse para Claude Code, con tres guardrails genéricos.

Basado en el guard.py de Nate Herk ("How to Stop Your Claude Agent From Going Rogue"),
adaptado para Windows (rutas con \\, PowerShell y CMD).

  2. Bloqueo de secretos  — ninguna herramienta puede leer, editar ni imprimir .env ni archivos de credenciales.
  3. Lista de red permitida — los comandos solo pueden llegar a registros de paquetes y a GitHub.
  4. Bloqueador de peligro — sin rm -rf, hard resets, force push, hooks saltados ni tablas borradas.

Código de salida 2 = bloquea la llamada y le dice a Claude por qué.
Para permitir un dominio de confianza, agrégalo a ALLOW_HOSTS.

Límite conocido: la lista de red lee las URL escritas en los comandos. Un script que arme
la URL dentro del código puede pasarla. Para código no confiable, usa además un sandbox
o un firewall de red.
"""
import json
import re
import sys
from urllib.parse import urlparse

# Dominios permitidos para comandos de red (curl, wget, Invoke-WebRequest...).
# Agrega aquí los que tus proyectos necesiten, por ejemplo: "tutienda.myshopify.com".
ALLOW_HOSTS = {
    "pypi.org", "files.pythonhosted.org", "registry.npmjs.org",
    "github.com", "api.github.com", "raw.githubusercontent.com",
    "docs.python.org",
}

# El guard.py original también limitaba WebFetch a ALLOW_HOSTS. Aquí está desactivado
# por defecto para no bloquear la investigación en la web; los comandos de red de la
# terminal siguen limitados. Cámbialo a True si quieres la versión estricta.
CHECK_WEBFETCH = False

SECRET_FILE = re.compile(
    r"(^|[\\/\s'\"=])(\.env(\.[\w-]+)?|credentials(\.json)?|secrets?\.(json|ya?ml|toml)|id_rsa)\b",
    re.I,
)

DANGER = [
    (r"\brm\s+(-[a-zA-Z]*[rR][a-zA-Z]*\s+|-[a-zA-Z]*\s+-[rR]\b|--recursive\b)", "borrado recursivo"),
    (r"\bRemove-Item\b.*-Recurse\b", "borrado recursivo (PowerShell)"),
    (r"\b(rd|rmdir)\s+/s\b", "borrado recursivo (CMD)"),
    (r"\bdel\s+(/[a-zA-Z]\s+)*/s\b", "borrado recursivo (CMD)"),
    (r"\bgit\s+reset\s+--hard\b", "git reset --hard"),
    (r"\bgit\s+clean\s+-[a-zA-Z]*f", "git clean -f"),
    (r"\bgit\s+push\b.*(\s--force\b|\s-f\b|\s--force-with-lease\b)", "force push"),
    (r"--no-verify\b", "saltarse los hooks de git"),
    (r"\bgit\s+(checkout|restore)\s+(--\s+)?\.(\s|$)", "descartar todos los cambios locales"),
    (r"\bgit\s+stash\s+(drop|clear)\b", "borrar trabajo guardado en stash"),
    (r"\bgit\s+branch\s+-D\b", "forzar el borrado de una rama"),
    (r"\b(DROP\s+TABLE|TRUNCATE\s+TABLE|DELETE\s+FROM)\b", "SQL destructivo"),
    (r"\bshutil\.rmtree\b|\bos\.remove\b|\bunlink\(", "borrar archivos desde un script"),
]

URL = re.compile(r"https?://[^\s'\"<>)]+", re.I)

SHELL_TOOLS = ("Bash", "PowerShell")


def block(rule, why):
    print(
        f"Bloqueado por guardrail ({rule}): {why}. "
        "Detente y explícale la situación al dueño del repo en vez de buscar cómo evitarlo.",
        file=sys.stderr,
    )
    sys.exit(2)


def main():
    data = json.load(sys.stdin)
    tool = data.get("tool_name", "")
    inp = data.get("tool_input", {}) or {}
    text = json.dumps(inp)
    path = str(inp.get("file_path") or inp.get("path") or inp.get("notebook_path") or "")
    cmd = str(inp.get("command") or "")

    # 2. Bloqueo de secretos
    if path:
        name = path.replace("\\", "/").split("/")[-1]
        if SECRET_FILE.search(" " + name):
            block("bloqueo de secretos", f"{path} contiene credenciales")
    if tool in SHELL_TOOLS and SECRET_FILE.search(" " + cmd.replace("\\", "/")):
        block("bloqueo de secretos", "el comando toca un archivo de credenciales")
    if tool in ("Grep", "Glob") and ".env" in text:
        block("bloqueo de secretos", "búsqueda dentro de archivos de credenciales")

    # 3. Lista de red permitida
    if tool in SHELL_TOOLS:
        urls = URL.findall(cmd)
    elif tool == "WebFetch" and CHECK_WEBFETCH:
        urls = [inp.get("url", "")]
    else:
        urls = []
    for u in urls:
        host = (urlparse(u).hostname or "").lower()
        if host and host not in ALLOW_HOSTS and not any(host.endswith("." + h) for h in ALLOW_HOSTS):
            block("lista de red permitida", f"{host} no está en la lista de dominios permitidos")
    if tool in SHELL_TOOLS and re.search(r"\b(curl|wget|nc|ncat|Invoke-WebRequest|Invoke-RestMethod|iwr|irm)\b", cmd, re.I) and not urls:
        block("lista de red permitida", "herramienta de red sin una URL permitida")

    # 4. Bloqueador de peligro
    if tool in SHELL_TOOLS:
        for pat, why in DANGER:
            if re.search(pat, cmd, re.I):
                block("bloqueador de peligro", why)

    sys.exit(0)


if __name__ == "__main__":
    main()
