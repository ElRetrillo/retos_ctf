# Expedientes Corporativos (IDOR)

| | |
|---|---|
| **ID** | `web-idor-002` |
| **Category** | web |
| **Difficulty** | easy |
| **Points** | 150 |
| **Version** | 1.0 |

## Objective

El portal interno de **SecureCorp** permite a los analistas consultar sus
expedientes asignados a través de un visor web respaldado por API. Tu objetivo es
identificar fallos de control de acceso y obtener el documento reservado de la
dirección que contiene la flag.

## How to run

```bash
cd web/idor-002
docker compose up --build
```

El servicio estará disponible en <http://localhost:8081>.

O mediante EclipSec CLI:

```bash
eclipsec challenge start web-idor-002
```

## Port

- HTTP: **8081**

## How to stop

```bash
docker compose down
```

O:

```bash
eclipsec challenge stop web-idor-002
```
