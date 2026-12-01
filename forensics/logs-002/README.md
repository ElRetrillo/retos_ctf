# Exfiltración en Logs HTTP

| | |
|---|---|
| **ID** | `forensics-logs-002` |
| **Category** | forensics |
| **Difficulty** | easy |
| **Points** | 150 |
| **Version** | 1.0 |

## Objective

Analiza el archivo `access.log` generado por el proxy HTTP corporativo. Entre
cientos de peticiones normales se ocultan solicitudes anómalas usadas para
exfiltrar información codificada. Reconstruye el mensaje para recuperar la flag.

## How to run

```bash
cd forensics/logs-002
docker compose up --build
```

El servicio estará disponible en <http://localhost:8089>.

O mediante EclipSec CLI:

```bash
eclipsec challenge start forensics-logs-002
```

## Port

- HTTP: **8089**

## How to stop

```bash
docker compose down
```

O:

```bash
eclipsec challenge stop forensics-logs-002
```
