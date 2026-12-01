# Evidencia Corrupta (Magic Bytes)

| | |
|---|---|
| **ID** | `forensics-headers-001` |
| **Category** | forensics |
| **Difficulty** | easy |
| **Points** | 100 |
| **Version** | 1.0 |

## Objective

Descarga el archivo de evidencia desde el portal web. Sus primeros 8 bytes han
sido corrompidos para impedir que el sistema operativo lo reconozca. Repara la
cabecera del archivo y examina la imagen o sus chunks internos para obtener la
flag.

## How to run

```bash
cd forensics/headers-001
docker compose up --build
```

El servicio estará disponible en <http://localhost:8088>.

O mediante EclipSec CLI:

```bash
eclipsec challenge start forensics-headers-001
```

## Port

- HTTP: **8088**

## How to stop

```bash
docker compose down
```

O:

```bash
eclipsec challenge stop forensics-headers-001
```
