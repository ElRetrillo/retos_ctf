# Token de Sesión Forjado

| | |
|---|---|
| **ID** | `web-jwt-003` |
| **Category** | web |
| **Difficulty** | medium |
| **Points** | 250 |
| **Version** | 1.0 |

## Objective

La consola de **SecureCorp** autentica a los usuarios mediante un token JWT
almacenado en cookies. Encuentra la debilidad en la configuración de firma del
servidor, obtén acceso con rol `admin` y recupera la flag.

## How to run

```bash
cd web/jwt-003
docker compose up --build
```

El servicio estará disponible en <http://localhost:8082>.

O mediante EclipSec CLI:

```bash
eclipsec challenge start web-jwt-003
```

## Port

- HTTP: **8082**

## How to stop

```bash
docker compose down
```

O:

```bash
eclipsec challenge stop web-jwt-003
```
