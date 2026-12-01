# Fuga con Format String

| | |
|---|---|
| **ID** | `pwn-format-002` |
| **Category** | pwn |
| **Difficulty** | medium |
| **Points** | 250 |
| **Version** | 1.0 |

## Objective

Analiza el binario `vuln` y su código fuente `vuln.c`. La aplicación carga la
flag en la pila antes de evaluar la entrada del usuario con `printf(buf)`.
Emplea especificadores de formato para filtrar los bytes desde la pila y
decodificar la flag.

## How to run

```bash
cd pwn/format-002
docker compose up --build
```

El servicio estará disponible en <http://localhost:8093>.

O mediante EclipSec CLI:

```bash
eclipsec challenge start pwn-format-002
```

## Port

- HTTP: **8093**

## How to stop

```bash
docker compose down
```

O:

```bash
eclipsec challenge stop pwn-format-002
```
