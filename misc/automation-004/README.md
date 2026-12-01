# Automatización contra Reloj (`misc-automation-004`)

- **Categoría:** Misc
- **Dificultad:** Hard
- **Puntos:** 350
- **Puerto local:** `8099`

## Contexto

Un microservicio de verificación automatizada desafía al cliente a resolver una secuencia de 20 operaciones matemáticas y de hashing encadenadas en un máximo de 5 segundos totales desde el inicio de la sesión.

Cada respuesta válida devuelve el siguiente desafío junto con un nuevo token firmado. Completar manualmente las 20 rondas dentro de la ventana de tiempo es inviable; necesitarás automatizar la interacción contra la API HTTP.

## Inicio rápido

```bash
docker compose up --build
```

Luego accede a `http://127.0.0.1:8099` para revisar la especificación de los endpoints (`/api/round` y `/api/answer`) y validar tu flag mediante la CLI local de EclipSec.
