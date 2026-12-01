# Volcado de Memoria de Proceso

| | |
|---|---|
| **ID** | `forensics-mem-004` |
| **Category** | forensics |
| **Difficulty** | hard |
| **Points** | 350 |
| **Version** | 1.0 |

## Objective

Descarga el archivo `process.dmp` correspondiente al volcado de memoria de un
proceso en ejecución. Busca en las regiones de entorno y heap la llave de
sesión junto al buffer ofuscado mediante XOR para recuperar la flag.

## How to run

```bash
cd forensics/mem-004
docker compose up --build
```

El servicio estará disponible en <http://localhost:8091>.

O mediante EclipSec CLI:

```bash
eclipsec challenge start forensics-mem-004
```

## Port

- HTTP: **8091**

## How to stop

```bash
docker compose down
```

O:

```bash
eclipsec challenge stop forensics-mem-004
```
