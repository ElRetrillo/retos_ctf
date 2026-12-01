# Oráculo de Bloques (AES-ECB)

| | |
|---|---|
| **ID** | `crypto-ecb-003` |
| **Category** | crypto |
| **Difficulty** | medium |
| **Points** | 250 |
| **Version** | 1.0 |

## Objective

El oráculo cifra cadenas `user=<input>&role=guest` utilizando **AES-128-ECB**
con relleno PKCS#7, bloqueando los caracteres `&` y `=`. Reorganiza los bloques
cifrados para obtener un token con `role=admin` y desbloquear la flag.

## How to run

```bash
cd crypto/ecb-003
docker compose up --build
```

El servicio estará disponible en <http://localhost:8086>.

O mediante EclipSec CLI:

```bash
eclipsec challenge start crypto-ecb-003
```

## Port

- HTTP: **8086**

## How to stop

```bash
docker compose down
```

O:

```bash
eclipsec challenge stop crypto-ecb-003
```
