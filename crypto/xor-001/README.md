# Llave Repetida (XOR)

| | |
|---|---|
| **ID** | `crypto-xor-001` |
| **Category** | crypto |
| **Difficulty** | easy |
| **Points** | 100 |
| **Version** | 1.0 |

## Objective

Analiza el texto cifrado en hexadecimal generado mediante cifrado XOR con llave
repetitiva de **4 bytes**. El mensaje original comienza con el prefijo conocido
`ECLIPSEC:`. Recupera la llave de 4 bytes y obtén la flag.

## How to run

```bash
cd crypto/xor-001
docker compose up --build
```

El servicio estará disponible en <http://localhost:8084>.

O mediante EclipSec CLI:

```bash
eclipsec challenge start crypto-xor-001
```

## Port

- HTTP: **8084**

## How to stop

```bash
docker compose down
```

O:

```bash
eclipsec challenge stop crypto-xor-001
```
