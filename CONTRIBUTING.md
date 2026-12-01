# Guía de Contribución — EclipSec Retos CTF

Cada reto debe ser **100 % autocontenido** dentro de su subdirectorio `<categoria>/<slug>/`, ya que `eclipsec-cli` descarga únicamente esa carpeta al equipo del estudiante.

## Estructura obligatoria por reto

```text
<categoria>/<slug>/
├── eclipsec.yaml          # Metadatos del reto (id, name, category, difficulty, points, target.port)
├── Dockerfile             # Imagen ligera con usuario no-root (ctf) y HEALTHCHECK
├── compose.yaml           # Puerto expuesto + extra_hosts: ["host.docker.internal:host-gateway"]
├── README.md              # Contexto e instrucciones de arranque (SIN spoilers ni flags)
└── src/
    ├── app.py             # Aplicación del reto + rutas proxy del CLI bridge
    └── ...                # Plantillas HTML / binarios / artefactos propios del reto
```

## Integración obligatoria con EclipSec CLI Bridge

Todos los ejercicios deben incluir en su interfaz web la sección **Validación de Flag — EclipSec CLI** y exponer en su backend Flask las dos rutas estándar de proxy hacia el puente local de la CLI (`ECLIPSEC_CLI_BRIDGE`, por defecto `http://host.docker.internal:41977`):

- `GET /eclipsec/status`: consulta `GET {CLI_BRIDGE}/status` y retorna `{connected, authenticated, username}`.
- `POST /eclipsec/validate`: reenvía `{challenge_id, flag}` mediante `POST {CLI_BRIDGE}/validate` hacia la CLI local, la cual realiza la validación oficial contra el backend de EclipSec CTF Academy y devuelve `{is_correct, approved, points_awarded, new_total_score, message}`.

**Regla de seguridad:** el contenedor del reto nunca debe validar ni aprobar la flag localmente en `/eclipsec/validate`; siempre debe delegar al puente HTTP de `eclipsec-cli`.

## Reglas de calidad

1. **Sin spoilers en `README.md`:** nunca incluir `EclipSec{...}`, payloads de explotación ni soluciones paso a paso.
2. **Aislamiento total:** no importar módulos ni copiar archivos fuera de `<categoria>/<slug>/`.
3. **Usuario no-root y `extra_hosts`:** definir `USER ctf` en `Dockerfile` y `host.docker.internal:host-gateway` en `compose.yaml` para compatibilidad con Linux Docker Engine y Docker Desktop.
4. **Formato de flag:** `EclipSec{...}` alineado exactamente con el seed del backend (`academiahacking_ucncqbo`).
