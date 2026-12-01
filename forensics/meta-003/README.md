# Rastro Oculto en Artefacto

| | |
|---|---|
| **ID** | `forensics-meta-003` |
| **Category** | forensics |
| **Difficulty** | medium |
| **Points** | 200 |
| **Version** | 1.0 |

## Objective

Descarga el paquete ZIP de artefactos desde el portal web. Examina la estructura
completa del contenedor comprimido (incluidos archivos ocultos) y los bloques de
metadatos XMP en los gráficos vectoriales para reconstruir la flag.

## How to run

```bash
cd forensics/meta-003
docker compose up --build
```

El servicio estará disponible en <http://localhost:8090>.

O mediante EclipSec CLI:

```bash
eclipsec challenge start forensics-meta-003
```

## Port

- HTTP: **8090**

## How to stop

```bash
docker compose down
```

O:

```bash
eclipsec challenge stop forensics-meta-003
```
