# Incorporación de VulnMiner a otro repositorio

## Estado de disponibilidad

La instalación local `pip install .`, wheel y Docker están verificadas. **No hay paquete público de PyPI ni release `v1` publicado.** La acción y el workflow reutilizable son prototipos locales sin ejecución en GitHub. No se deben usar como check requerido hasta validar y fijar una revisión inmutable del repositorio de VulnMiner.

## Instalación local

Desde la carpeta de VulnMiner:

```sh
python -m pip install .
vulnminer version
vulnminer doctor
vulnminer init /ruta/al/repositorio --profile generic
vulnminer validate-config /ruta/al/repositorio
vulnminer scan /ruta/al/repositorio --output ./reportes --format all
```

`scan` retorna 0 si completa con política aprobada, 1 con hallazgos bloqueantes y 2 ante error o cobertura obligatoria insuficiente. El reporte `analisis.json` se guarda incluso con código 2. Un archivo no soportado u omitido **no equivale a archivo seguro**.

## Docker

```sh
docker build -t vulnminer:local .
docker run --rm --mount type=bind,source=/ruta/al/repositorio,target=/repo,readonly vulnminer:local scan /repo --output /tmp/report
```

Para conservar reportes, agregar otro volumen de salida en `/report` y pasar `--output /report`.

## GitHub Actions

Tras publicar VulnMiner en un repositorio propio y verificar una revisión inmutable, un consumidor puede invocar `action.yml` o `.github/workflows/security.yml`. El workflow requiere `tool_repository` y `tool_ref`; `tool_ref` debe ser un SHA completo bajo control autorizado. El job `security-gate` debe registrarse como check obligatorio en el ruleset de las ramas protegidas. Esto todavía no está configurado para SecureShop.

Ejemplo **para adaptar después de publicar y fijar el SHA**:

```yaml
name: VulnMiner Security
on:
  pull_request:
    branches: [main]
    types: [opened, synchronize, reopened]
jobs:
  security:
    uses: OWNER/VulnMiner/.github/workflows/security.yml@SHA_COMPLETO_VERIFICADO
    with:
      tool_repository: OWNER/VulnMiner
      tool_ref: SHA_COMPLETO_VERIFICADO
```

El perfil ESPE requiere además checks efectivos para compilación, unitarias, integración, funcionales, API, autenticación/autorización y verificación final, y protección de `dev`, `test` y `main`. Este workflow todavía no ejecuta esa matriz de controles. Las ramas solo quedan protegidas mediante rulesets o branch protection en GitHub, no por un `if` en YAML.

## Telegram

Crear bot con BotFather, obtener el chat ID desde una conversación autorizada y guardar `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID` como GitHub Secrets. El workflow incluye un job de notificación separado que descarga únicamente el JSON y **no hace checkout del código del PR**. El módulo local admite `vulnminer notify reportes/analisis.json`. El job no se ha ejecutado en GitHub y no se ha enviado mensaje real. El bot usa HTTPS y timeout; el módulo local añade reintentos limitados. Nunca registrar el token ni adjuntar código fuente.

## Cobertura real

El modelo se entrenó con Java, JavaScript, TypeScript, Python y formatos de configuración incluidos en el dataset. PHP, C#, Go, Kotlin y Ruby no están soportados por el detector actual. La integración en GitHub Actions no implica capacidad para detectar todas las vulnerabilidades de esos lenguajes. Consultar `docs/auditoria_modelo.json` antes de interpretar la confianza del modelo como evidencia de generalización.

Fuentes de taxonomía: [OWASP Top 10:2025](https://top10.owasp.org/2025/0x00_2025-Introduction/) y [OWASP API Security Top 10:2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/).
