# Desbordamiento de Entero

| | |
|---|---|
| **ID** | `pwn-int-003` |
| **Category** | pwn |
| **Difficulty** | medium |
| **Points** | 300 |
| **Version** | 1.0 |

## Objective

Analiza el binario `vuln` y su código fuente `vuln.c`. El sistema valida que
la cantidad sea positiva pero multiplica usando `int32_t`. Provoca un
desbordamiento de entero con signo para comprar la licencia con tu saldo de
`1000` créditos y revelar la flag.

## How to run

```bash
cd pwn/int-003
docker compose up --build
```

El servicio estará disponible en <http://localhost:8094>.

O mediante EclipSec CLI:

```bash
eclipsec challenge start pwn-int-003
```

## Port

- HTTP: **8094**

## How to stop

```bash
docker compose down
```

O:

```bash
eclipsec challenge stop pwn-int-003
```
