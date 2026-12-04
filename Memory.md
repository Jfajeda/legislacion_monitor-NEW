# Memory.md — legislacion_monitor
> Ultima actualizacion: 2026-12-04

## Estado actual

- **Fase**: Operativo + Fase 1 "requisitos legales por marco" (motor/vista) hecha
- **Ultimo cambio significativo**: vista /legislacion?marco=XXX para apps ISO/ENS (2026-12-04)
- **Tamano**: ~970 KB (Python/HTML/Docs)

## Integracion con apps ISO/ENS — requisitos legales (2026-12-04)

Objetivo: cada proyecto/cliente de las apps ISO/ENS (Plataforma_Seguimiento_Proyectos)
debe poder consultar y auditar la legislacion que le aplica. Enfoque elegido: un boton
"Requisitos Legales" en cada app (patron igual al de "Analisis de Riesgos") que ENLAZA a
la vista de Legislacion Monitor filtrada por el marco de esa app.

**Fase 1 (hecha, en este repo):**
- `src/config.py`: MARCOS (8), MARCOS_TRANSVERSALES (ISO9001, ISO42001 en TODAS),
  CATEGORIA_MARCOS (mapeo por categoria), y helpers marcos_de_norma / marcos_de_categoria
  / categorias_de_marco. Mapeo AUTOMATICO por categoria + override opcional por norma.
- `web/app.py`: /legislacion?marco=XXX filtra; _attach_marcos() deriva marcos de la categoria.
- `legislacion.html`: barra de filtro por marco, columna "Marcos", titulo "Requisitos
  Legales — <marco>".
- 9 tests nuevos (tests/test_marcos.py). Total suite: 40 tests OK.
- URL de enlace para las apps: http://localhost:8080/legislacion?marco=<ISO27001|ENS|...>

**Fase 2 (en curso):**
- Legislacion Monitor ahora sirve en 0.0.0.0:8080 (accesible por LAN) para que otros
  consultores vean la legislacion al revisar un proyecto. /exportar sigue protegido.
- App ISO27001-SGSI: tarjeta "Requisitos Legales" en phase2-consulting.js que abre
  http://192.168.3.168:8080/legislacion?marco=ISO27001 (IP pc-3, constante editable).
- Pendiente: propagar la tarjeta a las otras 8 apps segun PROPAGATION_RULES.md.
- La legislacion cambia a diario: alta de leyes nuevas sigue siendo manual en config.yaml
  (solo requiere 'category'); los cambios de contenido ya se detectan (hash + badge Cambio).
- OJO IP: la del hub es 192.168.3.168 (pc-3) pero puede cambiar; si cambia, editar la
  constante en phase2-consulting.js. (En esta sesion la Mac tenia 172.20.10.2 - hotspot.)

## Infraestructura

| Elemento | Estado | Detalle |
|----------|--------|---------|
| Git | Si | Inicializado 2026-04-26 |
| GitHub | Si | github.com/Jfajeda/legislacion_monitor-NEW (push 2026-11-30, commit fb19dcc) |
| SonarCloud | Si | Conectado 2026-12-01. Proyecto Jfajeda_legislacion-monitor (org jfajeda). Analisis manual con `npx @sonar/scan` |
| .gitignore | Si | Creado 2026-04-26 |
| AGENTS.md | Si | Ya existe |
| Memory.md | Si | Este archivo |

## Historial de decisiones

| Fecha | Decision | Razon |
|-------|----------|-------|
| 2026-04-26 | Proyecto movido a ~/Proyectos/ | Centralizacion fuera de iCloud |
| 2026-04-26 | Git inicializado con .gitignore | Versionado de todos los proyectos |

## Revisiones de calidad/seguridad

| Fecha | Tipo | Resultado |
|-------|------|-----------|
| 2026-04-27 | Revision manual (OpenCode) | 4 criticos + 5 altos + 4 medios (seguridad), 6 altos + 8 medios + 4 bajos (calidad) |

### Correcciones aplicadas (2026-04-27)
1. Flask SECRET_KEY generada con os.urandom() (ALTO)
2. Servidor cambiado de 0.0.0.0 a 127.0.0.1 (ALTO)
3. pip auto-install eliminado en export_excel.py — ahora lanza ImportError claro (ALTO)

### Correcciones aplicadas (2026-10 / commit 30d4869)
- XSS en emails (src/notifier.py) — html.escape() aplicado
- XSS en ejecutar.html — escapeHtml() en innerHTML
- CSRF en POST /ejecutar — cabecera X-Requested-With obligatoria
- Auth Basic en /exportar

### Mejoras aplicadas (2026-11-30)
1. **Seguridad**: credenciales de /exportar solo por env vars (sin defaults publicos),
   comparacion con secrets.compare_digest, y 503 si no estan configuradas.
2. **Seguridad**: validacion de URLs (src/scrapers/http_utils.is_safe_url) contra SSRF
   en norm_monitor y alerts_monitor (solo http/https, rechaza IPs privadas/loopback).
3. **Funcionalidad**: persistencia de cambios de contenido — nuevas columnas
   content_changed/last_checked (migracion idempotente), mark_content_changed(),
   contador en dashboard y badge "Cambio" en legislacion.html.
4. **Funcionalidad**: notifier envia tambien seccion de cambios en normas existentes.
5. **Robustez**: hash de contenido sobre texto normalizado (menos falsos positivos).
6. **Rendimiento**: cache en memoria (TTL alertas_cache_ttl) para /alertas y /exportar.
7. **Calidad**: DEFAULT_CATEGORIES centralizado (config.py); eliminadas 3 duplicaciones.
   Logging del error real en alerts_monitor. Lista blanca en order_by de la BD.
8. **Tests**: de 8 a 31 (norm_monitor, alerts_monitor, notifier, app Flask, migracion BD).
9. **Docs**: README reescrito (arquitectura real, 6 categorias); Memory actualizado.

## Pendiente

- [x] ~~Revision de calidad y seguridad~~ (completada 2026-04-27)
- [x] ~~XSS emails/ejecutar, CSRF /ejecutar, auth /exportar~~ (commit 30d4869)
- [x] ~~Credenciales /exportar sin defaults + compare_digest~~ (2026-11-30)
- [x] ~~Validacion SSRF de URLs~~ (2026-11-30)
- [x] ~~Persistir y notificar cambios de normas~~ (2026-11-30)
- [x] ~~Cache para /alertas y /exportar~~ (2026-11-30)
- [x] ~~Ampliar cobertura de tests~~ (2026-11-30, 31 tests)
- [x] ~~Actualizar README~~ (2026-11-30)
- [x] ~~Crear repo en GitHub y subir~~ (2026-11-30, origin/main = fb19dcc)
- [x] ~~Conectar a SonarCloud~~ (2026-12-01, primer analisis: 2 bugs, 4 vuln, 25 smells)
- [x] ~~Lanzador .command en Escritorio~~ (2026-12-01)
- [x] ~~Habilitar /exportar con credenciales~~ (2026-12-01)
- [ ] **CAMBIAR EXPORT_PASS** — la contrasena actual es temporal (se escribio en chat)

## Lanzador de escritorio y credenciales /exportar (2026-12-01)

- **Lanzador**: `~/Desktop/CODANOR - Legislacion.command` (doble clic). Patron robusto como
  los demas lanzadores CODANOR: verifica proyecto/python3/deps, libera puerto 8080, abre
  navegador en http://localhost:8080 y arranca `python3 web/app.py`. Hace
  `source "$HOME/.bash_profile"` para cargar las credenciales de exportar.
- **Icono**: estilo CODANOR (squircle degradado #178DC2->#12A79D, borde blanco, letra "L"
  + balanza de justicia). Ficheros en `~/Proyectos/launcher-icons/legislacion-1024.png` y
  `legislacion.icns` (carpeta no versionada). Aplicado via AppleScript/NSWorkspace.
- **Credenciales /exportar**: definidas en `~/.bash_profile` como `EXPORT_USER` y
  `EXPORT_PASS` (NO en el repo ni en el .command). Usuario actual: jfajeda@codanor.com.
  `EXPORT_PASS` usa comillas SIMPLES (la contrasena lleva '!', que en comillas dobles
  activaria expansion de historial en bash).
- **Como cambiar la contrasena**: editar `EXPORT_PASS` en `~/.bash_profile`, guardar y
  relanzar la app con el .command. Cambio inmediato (Basic Auth, sin sesiones).
- **Nota de seguridad**: la contrasena actual es TEMPORAL — aparecio en el chat; cambiarla.
- Verificado: /exportar sin credenciales -> 401; con credenciales -> 200 + .xlsx valido.

## Primer analisis SonarCloud (2026-12-01)

Dashboard: https://sonarcloud.io/dashboard?id=Jfajeda_legislacion-monitor
Rating: Fiabilidad C, Seguridad D, Mantenibilidad A. 2239 LoC, 0% duplicado, coverage 0%.

Pendientes de revisar/corregir:
- Vuln CSRF web/app.py:33 (CRITICAL) — probable falso positivo: se mitiga con cabecera
  X-Requested-With en /ejecutar; revisar en SonarCloud y marcar safe o documentar.
- Vuln path traversal config.py:21 (--config) y connection string export_csv/export_excel
  (db_path por argumento) — rutas locales controladas, evaluar.
- 2 bugs CSS dashboard.html (falta familia de fuente generica de respaldo).
- Smells: usar logging.exception() en except (6x), declarar methods en @app.route (6x),
  reducir complejidad cognitiva (export_excel), varios menores JS/CSS.

## Notas y descubrimientos

- Monitor de legislacion: seguimiento de cambios normativos relevantes para consultoria.
- Contiene codigo Python y HTML.

---

> **Revisado 2026-11-13** — sin cambios de código en esta sesión (trabajo centrado en `Plataforma_Seguimiento_Proyectos`).
