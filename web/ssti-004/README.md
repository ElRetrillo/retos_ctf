# Motor de Plantillas (SSTI)

| | |
|---|---|
| **ID** | `web-ssti-004` |
| **Category** | web |
| **Difficulty** | hard |
| **Points** | 400 |
| **Version** | 1.0 |

## Objective

La herramienta corporativa de **SecureCorp** previsualiza plantillas de reportes
en tiempo real. Identifica el fallo en el renderizado de plantillas y lee el
archivo `/app/flag.txt` dentro del contenedor.

## How to run

```bash
cd web/ssti-004
docker compose up --build
```

El servicio estará disponible en <http://localhost:8083>.

O mediante EclipSec CLI:

```bash
eclipsec challenge start web-ssti-004
```

## Port

- HTTP: **8083**

## How to stop

```bash
docker compose down
```

O:

```bash
eclipsec challenge stop web-ssti-004
```
