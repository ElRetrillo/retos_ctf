# Retos CTF — EclipSec Academy

Repositorio oficial de retos locales Dockerizados para **EclipSec CTF Academy**. Cada reto se descarga de forma individual mediante `eclipsec-cli`, se ejecuta localmente en un contenedor Docker aislado y expone una interfaz web con un módulo integrado de validación de flags conectado al puente local de **EclipSec CLI**.

---

## Flujo de trabajo con EclipSec CLI

1. Instala la CLI (`eclipsec-cli`) e inicia sesión (o vincula tu cuenta desde tu perfil en EclipSec CTF Academy descargando `eclipsec-link.json`).
2. Vincula y descarga/ejecuta el reto deseado:
   ```bash
   eclipsec auth link --file ~/Downloads/eclipsec-link.json
   # o manualmente:
   eclipsec pull <categoria>/<slug>
   eclipsec start <categoria>/<slug>
   ```
3. Abre la URL local indicada por la CLI (`http://127.0.0.1:<puerto>`), resuelve el reto y envía la flag en la sección **Validación de Flag — EclipSec CLI** ubicada dentro del propio ejercicio (o usa `eclipsec submit <challenge_id> "EclipSec{...}"`).
4. El contenedor envía la flag al puente local de la CLI (`http://host.docker.internal:41977`), que la valida directamente contra el backend oficial de EclipSec CTF Academy sin almacenar ni verificar flags localmente en el navegador.

---

## Catálogo completo de retos (20 ejercicios)

### Web (`web/`)
| ID | Nombre | Ruta | Dificultad | Puntos | Puerto |
| :--- | :--- | :--- | :--- | :---: | :---: |
| `web-sqli-001` | Login Bypass | `web/sqli-001` | `easy` | 100 | `8080` |
| `web-idor-002` | Expedientes Corporativos (IDOR) | `web/idor-002` | `easy` | 150 | `8081` |
| `web-jwt-003` | Token de Sesión Forjado | `web/jwt-003` | `medium` | 250 | `8082` |
| `web-ssti-004` | Motor de Plantillas (SSTI) | `web/ssti-004` | `hard` | 400 | `8083` |

### Criptografía (`crypto/`)
| ID | Nombre | Ruta | Dificultad | Puntos | Puerto |
| :--- | :--- | :--- | :--- | :---: | :---: |
| `crypto-xor-001` | Llave Repetida (XOR) | `crypto/xor-001` | `easy` | 100 | `8084` |
| `crypto-rsa-002` | Primos Cercanos (RSA Fermat) | `crypto/rsa-002` | `medium` | 200 | `8085` |
| `crypto-ecb-003` | Oráculo de Bloques (AES-ECB) | `crypto/ecb-003` | `medium` | 250 | `8086` |
| `crypto-prng-004` | Semilla Predecible (PRNG) | `crypto/prng-004` | `hard` | 350 | `8087` |

### Forense (`forensics/`)
| ID | Nombre | Ruta | Dificultad | Puntos | Puerto |
| :--- | :--- | :--- | :--- | :---: | :---: |
| `forensics-headers-001` | Evidencia Corrupta (Magic Bytes) | `forensics/headers-001` | `easy` | 100 | `8088` |
| `forensics-logs-002` | Exfiltración en Logs HTTP | `forensics/logs-002` | `easy` | 150 | `8089` |
| `forensics-meta-003` | Rastro Oculto en Artefacto | `forensics/meta-003` | `medium` | 200 | `8090` |
| `forensics-mem-004` | Volcado de Memoria de Proceso | `forensics/mem-004` | `hard` | 350 | `8091` |

### Explotación / Pwn (`pwn/`)
| ID | Nombre | Ruta | Dificultad | Puntos | Puerto |
| :--- | :--- | :--- | :--- | :---: | :---: |
| `pwn-overflow-001` | Sobreescritura en Pila | `pwn/overflow-001` | `easy` | 150 | `8092` |
| `pwn-format-002` | Fuga con Format String | `pwn/format-002` | `medium` | 250 | `8093` |
| `pwn-int-003` | Desbordamiento de Entero | `pwn/int-003` | `medium` | 300 | `8094` |
| `pwn-ret2win-004` | Redirección de Flujo (ret2win) | `pwn/ret2win-004` | `hard` | 450 | `8095` |

### Misceláneo (`misc/`)
| ID | Nombre | Ruta | Dificultad | Puntos | Puerto |
| :--- | :--- | :--- | :--- | :---: | :---: |
| `misc-encoding-001` | Capas de Codificación | `misc/encoding-001` | `easy` | 100 | `8096` |
| `misc-git-002` | Secreto en el Historial Git | `misc/git-002` | `easy` | 150 | `8097` |
| `misc-jail-003` | Motor de Reglas Restringido | `misc/jail-003` | `medium` | 250 | `8098` |
| `misc-automation-004` | Automatización contra Reloj | `misc/automation-004` | `hard` | 350 | `8099` |
