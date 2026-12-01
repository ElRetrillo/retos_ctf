# Sobreescritura en Pila

| | |
|---|---|
| **ID** | `pwn-overflow-001` |
| **Category** | pwn |
| **Difficulty** | easy |
| **Points** | 150 |
| **Version** | 1.0 |

## Objective

Analiza el código fuente en C y el binario compilado disponibles para descarga.
Desborda el buffer de 32 bytes para modificar la variable `authorized` en la
pila y obtener la flag a través del ejecutor web interactivo.

## How to run

```bash
cd pwn/overflow-001
docker compose up --build
```

El servicio estará disponible en <http://localhost:8092>.

O mediante EclipSec CLI:

```bash
eclipsec challenge start pwn-overflow-001
```

## Port

- HTTP: **8092**

## How to stop

```bash
docker compose down
```

O:

```bash
eclipsec challenge stop pwn-overflow-001
```
