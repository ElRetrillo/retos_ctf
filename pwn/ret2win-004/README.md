# Redirección de Flujo (ret2win)

| | |
|---|---|
| **ID** | `pwn-ret2win-004` |
| **Category** | pwn |
| **Difficulty** | hard |
| **Points** | 450 |
| **Version** | 1.0 |

## Objective

Descarga el binario compilado y el código fuente en C. Determina el offset hasta
la dirección de retorno y la dirección fija de `vault_unlock()` para redirigir el
flujo de ejecución desde el runner web en formato hexadecimal.

## How to run

```bash
cd pwn/ret2win-004
docker compose up --build
```

El servicio estará disponible en <http://localhost:8095>.

O mediante EclipSec CLI:

```bash
eclipsec challenge start pwn-ret2win-004
```

## Port

- HTTP: **8095**

## How to stop

```bash
docker compose down
```

O:

```bash
eclipsec challenge stop pwn-ret2win-004
```
