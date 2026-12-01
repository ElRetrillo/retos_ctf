# Semilla Predecible (PRNG)

| | |
|---|---|
| **ID** | `crypto-prng-004` |
| **Category** | crypto |
| **Difficulty** | hard |
| **Points** | 350 |
| **Version** | 1.0 |

## Objective

La bóveda cifró un respaldo utilizando `random.Random(timestamp)` de Python.
Consulta los metadatos expuestos por el servicio para conocer la ventana de
tiempo del respaldo y reconstruye la secuencia de bytes para recuperar la flag.

## How to run

```bash
cd crypto/prng-004
docker compose up --build
```

El servicio estará disponible en <http://localhost:8087>.

O mediante EclipSec CLI:

```bash
eclipsec challenge start crypto-prng-004
```

## Port

- HTTP: **8087**

## How to stop

```bash
docker compose down
```

O:

```bash
eclipsec challenge stop crypto-prng-004
```
