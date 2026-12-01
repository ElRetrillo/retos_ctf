# Primos Cercanos (RSA Fermat)

| | |
|---|---|
| **ID** | `crypto-rsa-002` |
| **Category** | crypto |
| **Difficulty** | medium |
| **Points** | 200 |
| **Version** | 1.0 |

## Objective

Se publican los parámetros RSA (`N`, `e`, `c`) de un certificado interno cuyos
factores primos `p` y `q` son cercanos. Aplica factorización de Fermat sobre
`N`, calcula `d` y descifra `c` para recuperar la flag.

## How to run

```bash
cd crypto/rsa-002
docker compose up --build
```

El servicio estará disponible en <http://localhost:8085>.

O mediante EclipSec CLI:

```bash
eclipsec challenge start crypto-rsa-002
```

## Port

- HTTP: **8085**

## How to stop

```bash
docker compose down
```

O:

```bash
eclipsec challenge stop crypto-rsa-002
```
