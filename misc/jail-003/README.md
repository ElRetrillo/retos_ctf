# Motor de Reglas Restringido

| | |
|---|---|
| **ID** | `misc-jail-003` |
| **Category** | misc |
| **Difficulty** | medium |
| **Points** | 250 |
| **Version** | 1.0 |

## Objective

Analiza el filtro de palabras bloqueadas del evaluador de expresiones de
diagnóstico y encuentra una forma válida en Python de acceder al secreto en
memoria sin usar directamente las cadenas restringidas.

## How to run

```bash
cd misc/jail-003
docker compose up --build
```

El servicio estará disponible en <http://localhost:8098>.

O mediante EclipSec CLI:

```bash
eclipsec challenge start misc-jail-003
```

## Port

- HTTP: **8098**

## How to stop

```bash
docker compose down
```

O:

```bash
eclipsec challenge stop misc-jail-003
```
