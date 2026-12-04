# Legislación Monitor

Sistema de seguimiento de publicaciones normativas (Unión Europea, España y Cataluña)
en materia de **Medio Ambiente, Residuos, Cambio Climático, Ciberseguridad, Privacidad
y Seguridad de la Información**.

Stack: Python 3.11 + Flask + SQLite. Todo el texto en español.

## Características

- **Monitoreo de normas**: verifica 43 URLs de normas oficiales en paralelo
  (`ThreadPoolExecutor`) y detecta cambios de contenido mediante hash SHA-256
  sobre el texto normalizado.
- **Alertas sectoriales**: comprueba la disponibilidad de 10 fuentes (AEPD, APDCAT,
  ENISA, CCN-CERT, INCIBE, ACC...) con caché en memoria.
- **Panel web** (Flask, puerto 8080): dashboard, listado de legislación, alertas,
  ejecución manual del monitor y exportación a Excel.
- **Notificaciones por email** (opcional, SMTP) de nuevas publicaciones y de cambios
  detectados en normas existentes.
- **Base de datos local** SQLite (WAL) con historial de publicaciones.

Las seis categorías son: `medio_ambiente`, `residuos`, `cambio_climatico`,
`ciberseguridad`, `privacidad`, `seguridad_informacion`.

### Requisitos legales por marco (ISO/ENS)

Cada norma se asocia automáticamente a los **marcos de gestión** que la exigen,
a partir de su categoría (más ISO9001 e ISO42001, que aplican a todas por ser
transversales). La vista `/legislacion?marco=ISO27001` muestra la legislación
aplicable a un marco concreto, lista para auditoría. Esta es la URL que las apps
ISO/ENS (en `Plataforma_Seguimiento_Proyectos/`) enlazan desde su botón
"Requisitos Legales". El mapeo vive en `src/config.py` (`CATEGORIA_MARCOS`) y se
puede sobrescribir por norma con un campo `marcos:` en `config.yaml`.

> **config.yaml es la única fuente de verdad** del catálogo de normas y alertas.
> No se hardcodean listas de normas en Python.

## Requisitos

```bash
pip3 install -r requirements.txt
```

## Configuración

Editar `config.yaml`. Las normas se definen bajo `normas:` y las alertas bajo `alertas:`.

```yaml
database:
  type: sqlite
  path: data/publications.db

notifications:
  enabled: false              # SMTP deshabilitado por defecto
  email:
    smtp_server: smtp.gmail.com
    smtp_port: 587
    use_tls: true
    sender: tu_email@gmail.com
    recipients:
      - email@ejemplo.com

alertas_cache_ttl: 600        # segundos de caché para /alertas y /exportar
```

La contraseña SMTP se lee de la variable de entorno `SMTP_PASSWORD` (tiene prioridad
sobre el valor del YAML).

## Uso (CLI)

```bash
python3 main.py --run                                 # Verificar todas las normas
python3 main.py --run --categories medio_ambiente ciberseguridad
python3 main.py --list --days 30                      # Listar publicaciones recientes
python3 -m src.export_excel                            # Generar XLSX en output/
python3 -m unittest discover -s tests -v              # Ejecutar los tests (unittest)
```

## Panel web

```bash
python3 web/app.py      # http://localhost:8080
```

| Método | Ruta | Notas |
|--------|------|-------|
| GET | `/` | Dashboard con estadísticas |
| GET | `/legislacion` | Tabla de todas las publicaciones |
| GET | `/legislacion/<categoria>` | Filtrado por categoría |
| GET | `/legislacion?marco=ISO27001` | Requisitos legales por marco ISO/ENS (ISO9001, ISO14001, ISO27001, ISO27701, ISO42001, ENS, TISAX, RGPD) |
| GET | `/alertas` | Estado de las fuentes (con caché; `?refresh=1` fuerza) |
| GET/POST | `/ejecutar` | Lanza el scraping en segundo plano (POST requiere cabecera AJAX) |
| GET | `/estado-scraping` | JSON de estado para el polling del frontend |
| GET | `/exportar` | Descarga XLSX (requiere HTTP Basic, ver seguridad) |

### Seguridad del endpoint `/exportar`

Protegido con autenticación HTTP Basic. Define las credenciales por variables de entorno:

```bash
export EXPORT_USER=tu_usuario
export EXPORT_PASS=tu_contraseña
```

Sin esas variables, `/exportar` devuelve **503** (no hay credenciales por defecto).

## Programar ejecución automática (cron, macOS/Linux)

```bash
crontab -e
# Cada día a las 8:00
0 8 * * * /usr/bin/python3 /ruta/a/main.py --run
```

## Estructura del proyecto

```
main.py                      # CLI (--run, --list)
config.yaml                  # Catálogo de normas/alertas + configuración
src/
  config.py                  # Loader YAML + DEFAULT_CATEGORIES
  database.py                # SQLite (WAL) + migración de esquema
  notifier.py                # Email SMTP (HTML escapado)
  export_csv.py / export_excel.py
  scrapers/
    http_utils.py            # Validación de URLs (mitigación SSRF)
    norm_monitor.py          # Verificación de normas + detección de cambios
    alerts_monitor.py        # Disponibilidad de fuentes
web/
  app.py                     # Flask (puerto 8080)
  templates/                 # dashboard, legislacion, alertas, ejecutar
tests/                       # unittest (sin pytest)
data/                        # publications.db, content_hashes.json
output/                      # Exportaciones XLSX
```

## Notas

- La detección de cambios usa hash del texto normalizado (espacios colapsados) para
  reducir falsos positivos. Aun así, algunas páginas oficiales pueden variar entre
  cargas; revisar manualmente los cambios marcados.
- El sistema depende de web scraping: las fuentes pueden cambiar su estructura.
- Ejecutar con frecuencia moderada para no sobrecargar los servidores oficiales.
