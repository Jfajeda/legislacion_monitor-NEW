# Memory.md — legislacion_monitor
> Ultima actualizacion: 2026-11-30

## Estado actual

- **Fase**: Mejoras de seguridad, funcionalidad, calidad y tests aplicadas
- **Ultimo cambio significativo**: tanda de mejoras 2026-11-30 (ver abajo)
- **Tamano**: ~970 KB (Python/HTML/Docs)

## Infraestructura

| Elemento | Estado | Detalle |
|----------|--------|---------|
| Git | Si | Inicializado 2026-04-26 |
| GitHub | Si | github.com/Jfajeda/legislacion_monitor-NEW (push 2026-11-30, commit fb19dcc) |
| SonarCloud | **No** | Pendiente de conectar |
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
- [ ] Conectar a SonarCloud

## Notas y descubrimientos

- Monitor de legislacion: seguimiento de cambios normativos relevantes para consultoria.
- Contiene codigo Python y HTML.

---

> **Revisado 2026-11-13** — sin cambios de código en esta sesión (trabajo centrado en `Plataforma_Seguimiento_Proyectos`).
