# Secreto en el Historial Git

| | |
|---|---|
| **ID** | `misc-git-002` |
| **Category** | misc |
| **Difficulty** | easy |
| **Points** | 150 |
| **Version** | 1.0 |

## Objective

Descarga el paquete del repositorio (`repo.tar.gz`), extráelo localmente e
inspecciona el historial de commits para encontrar el secreto eliminado antes de
publicar la versión final.

## How to run

```bash
cd misc/git-002
docker compose up --build
```

El servicio estará disponible en <http://localhost:8097>.

O mediante EclipSec CLI:

```bash
eclipsec challenge start misc-git-002
```

## Port

- HTTP: **8097**

## How to stop

```bash
docker compose down
```

O:

```bash
eclipsec challenge stop misc-git-002
```
