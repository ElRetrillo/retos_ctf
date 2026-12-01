# Capas de Codificación

| | |
|---|---|
| **ID** | `misc-encoding-001` |
| **Category** | misc |
| **Difficulty** | easy |
| **Points** | 100 |
| **Version** | 1.0 |

## Objective

Analiza la cadena codificada en capas (Hex, Base64, ROT13 y Base32) y revierte
cada transformación en el orden correcto para recuperar la flag.

## How to run

```bash
cd misc/encoding-001
docker compose up --build
```

El servicio estará disponible en <http://localhost:8096>.

O mediante EclipSec CLI:

```bash
eclipsec challenge start misc-encoding-001
```

## Port

- HTTP: **8096**

## How to stop

```bash
docker compose down
```

O:

```bash
eclipsec challenge stop misc-encoding-001
```
