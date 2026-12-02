# Pruebas y evidencias

> ✅ **Vigente.** Qué se probó, cómo se decide que una prueba pasa, el resultado del **1 de diciembre de 2026** y dónde queda la evidencia. Incluye también lo que estas pruebas **no** cubren.
> Volver al [resumen](README.md) · [Índice por rol](../INDICE.md)

## 1. Cómo se decide que una prueba pasa

Todas las pruebas de red se ejecutan **desde dentro de la máquina de origen** (por ejemplo, `nc` en `pc-ventas`), entrando por la ruta de operación (`mgmt-citelis` → `pc-admin`; ver [acceso §1](acceso-y-operacion.md#1-cadena-de-acceso)). Así el tráfico de prueba **atraviesa las reglas del firewall**.

Hay dos tipos y se evalúan por el **código de salida del comando**:

| Tipo | Pasa (OK) si… | Falla si… |
|---|---|---|
| **Conecta** (debe estar permitido) | el comando devuelve `0` | cualquier otro código |
| **Bloquea** (debe estar bloqueado) | el comando **se ejecutó** y devolvió un código de comando distinto de cero (por ejemplo `1`: tiempo agotado o rechazo) | devuelve `0` (**no fue bloqueado**) |

**Regla anti falsos positivos:** en una prueba «debe bloquearse», un fallo de **transporte** (`ssh` = 255) o «comando no encontrado» (126/127) **no** cuenta como bloqueado: la prueba se marca **FAIL** porque no demuestra nada. Una prueba que «pasa» solo porque la conexión SSH falló sería una trampa.

## 2. Precondiciones (si fallan, **no se mide**)

Antes de medir segmentación, el script comprueba que no queda ningún camino paralelo. Si algo falla, **aborta con código 2** y no registra resultados de filtrado.

| ID | Qué comprueba | Resultado 1-dic |
|---|---|---|
| `PRE-NIC-<máquina>` | Ninguna de las 5 máquinas tiene interfaz en `prov-citelis` | ✅ ×5 |
| `PRE-SEMILLA-<máquina>` | Ninguna conserva la semilla cloud-init (llave y hash) | ✅ ×5 |
| `PRE-RED-PROV` | La red `prov-citelis` está inactiva o no existe | ✅ |
| `PRE-IP-<máquina>` | Ninguna IP `192.168.58.x` responde por el puerto 22 desde L1 | ✅ ×5 |
| `TOPO` | `mgmt-citelis` aparece **exactamente una vez** entre las interfaces de las máquinas y es la de `pc-admin` | ✅ (ver nota abajo) |

## 3. Pruebas de filtrado (P01–P11)

| ID | Origen → destino | Esperado | Regla que se prueba | Comando de la prueba | Evidencia |
|---|---|---|---|---|---|
| **P01** | `pc-admin` → `srv-citelis:22` | Conecta | LAN-1 | `nc -zv -w 5 192.168.10.20 22` | `p01-pc-admin-ssh-citelis.txt` |
| **P02** | `pc-ventas` → `srv-citelis:22` | **Bloqueado** | LAN-5 | `nc -zv -w 5 192.168.10.20 22` | `p02-pc-ventas-ssh-citelis.txt` |
| **P03** | `pc-admin` → dashboard `srv-wazuh:443` | Conecta | LAN-2 | `curl -skI --max-time 8 https://192.168.10.10` | `p03-pc-admin-wazuh-443.txt` |
| **P04** | `pc-ventas` → `srv-wazuh:443` | **Bloqueado** | LAN-5 | `nc -zv -w 5 192.168.10.10 443` | `p04-pc-ventas-wazuh-443.txt` |
| **P05** | `pc-ventas` → `srv-wazuh:1514` | Conecta | LAN-4 | `nc -zv -w 5 192.168.10.10 1514` | `p05-pc-ventas-wazuh-1514.txt` |
| **P06** | `pc-ventas` → `srv-wazuh:55000` (API) | **Bloqueado** | LAN-5 | `nc -zv -w 5 192.168.10.10 55000` | `p06-pc-ventas-wazuh-55000.txt` |
| **P07** | `pc-ventas` → `https://srv-citelis` | Conecta | LAN-3 | `curl -sk --max-time 8 https://192.168.10.20` | `p07-pc-ventas-https-citelis.txt` |
| **P08** | `srv-citelis` → `ping pc-admin` | **Bloqueado** | SRV-1 | `ping -c 3 -W 2 192.168.20.10` | `p08-srv-citelis-ping-lan.txt` |
| **P09** | `srv-citelis` → actualizaciones (`apt-get update`) | Conecta | SRV-2 y SRV-3 | `sudo -n apt-get update` | `p09-srv-citelis-apt.txt` |
| **P10** | `pc-ventas` → HTTPS a Internet | Conecta | LAN-6 y LAN-7 | `wget --spider -S --timeout=10 https://www.google.com` | `p10-pc-ventas-internet.txt` |
| **P11 / V1** | Lista de agentes en `srv-wazuh` | `000` + 3 agentes *Active*, 4 entradas exactas | (Wazuh) | `agent_control -l` | `p11-v1-agent-control.txt` |

## 4. Verificaciones de aislamiento

La tabla completa, con su estado, está en [wazuh.md §6](wazuh.md#6-verificaciones-de-aislamiento). Resumen del 1 y 2 de diciembre.

| ID | Estado | Quién la ejecuta |
|---|---|---|
| V1, V4 (huellas), V5 (alerta propia), V6, V8 | ✅ Aprobadas | `60-pruebas-citelis.sh` |
| V3, V4 (identidades) y V5 (alcance del marcador) | ✅ Aprobadas el 2-dic, 00:05 | Verificación de red y Wazuh |
| V7 (servidor físico), V9 | ✅ Aprobadas el 2-dic, 00:10 | Claude, desde el servidor físico (L0): solo `22/tcp` y `51820/udp` hacia fuera; reenvío no autorizado bloqueado en ambas direcciones |

El filtrado del perímetro de Citelis se observó en ambas direcciones. Ver [arquitectura §4](arquitectura.md#4-aislamiento-de-red).

## 5. Resultado del 1 de diciembre de 2026

Segunda corrida, **21:52–21:53 CST**. Resultado global: **ÉXITO** (precondiciones, TOPO, P01–P11 y V1/V4/V5/V6/V8 en `OK`).

| Prueba | Resultado | Detalle observado |
|---|---|---|
| Precondiciones (16) | ✅ | Sin NIC, semillas ni IPs de aprovisionamiento; red `prov-citelis` inactiva |
| TOPO | ✅ | `mgmt-citelis` conectada únicamente a `pc-admin` |
| P01 | ✅ | `pc-admin` conectó a `192.168.10.20:22` |
| P02 | ✅ | `pc-ventas` bloqueado hacia `192.168.10.20:22` (rc=1) |
| P03 | ✅ | `pc-admin` abrió el dashboard (`HTTP/1.1 302` hacia `/app/login`) |
| P04 | ✅ | `pc-ventas` bloqueado hacia `192.168.10.10:443` (rc=1) |
| P05 | ✅ | `pc-ventas` conectó a `192.168.10.10:1514` |
| P06 | ✅ | `pc-ventas` bloqueado hacia `192.168.10.10:55000` (rc=1) |
| P07 | ✅ | `pc-ventas` conectó por HTTPS a `srv-citelis` |
| P08 | ✅ | `ping` de `srv-citelis` a `pc-admin` bloqueado (rc=1) |
| P09 | ✅ | `apt-get update` terminó con código 0 (repositorios de Ubuntu 26.04 alcanzados) |
| P10 | ✅ | `pc-ventas` conectó por HTTPS a Internet |
| P11 / V1 | ✅ | `000` + `srv-citelis` (001), `pc-ventas` (002), `pc-admin` (003), **todos Active**; 4 entradas |
| V4 | ✅ | Huellas SHA-256 de `client.keys` y de la CA registradas |
| V5 | ✅ | Evento benigno `INDEPENDENCIA-CIT-<id>` emitido en `pc-ventas`; apareció en `srv-wazuh` como alerta de la regla **100101**, grupos `local, citelis, independencia`, etiqueta `proyecto=citelis` |
| V6 | ✅ | Indexer `wazuh-citelis-idx`, estado **green**, 1 nodo; solo agentes de Citelis indexados |
| V8 | ✅ | `authd` rechazó la contraseña inválida desde `192.168.20.11` (`Invalid password` en `ossec.log`) |

**Historial de corridas (para ser transparentes):**

1. **Primera corrida (21:50):** las 16 precondiciones pasaron, pero `TOPO` falló y el script abortó con código 2. **No era un fallo de la red, sino del propio script:** contaba «mgmt-citelis» en todo el archivo de evidencia, donde aparece también la fila de la red (`net-list`), y daba 2. La topología real era correcta (`virsh domiflist`: solo `pc-admin` tiene `mgmt-citelis`).
2. **Corrección (B6):** contar solo las filas de interfaz de máquina. La evidencia de la corrida abortada se conservó aparte.
3. **Segunda corrida (21:52):** todo en `OK`.

Antes de estas pruebas hubo un incidente de red en los escritorios; ver [problemas conocidos](problemas-conocidos.md).

### 5.1 Repetición del 2 de diciembre (después del ERP y de `ufw`)

El 2-dic (~02:00 CST) se desplegó el ERP en `srv-citelis` ([apps/erp-desplegado.md](../apps/erp-desplegado.md)) y se activó `ufw` con entrada denegada por defecto en los 4 equipos:

| Equipo | Entradas permitidas |
|---|---|
| `srv-citelis` | 22 solo desde `pc-admin`; 443 y 80 desde la LAN |
| `srv-wazuh` | 1514/1515 desde `srv-citelis` y la LAN; 443 solo desde `pc-admin`; 22 desde `srv-citelis` y `pc-admin` (ruta de operación) |
| `pc-ventas` | 22 solo desde `pc-admin` (ruta de operación) |
| `pc-admin` | 22 solo por la interfaz de gestión (`mgmt-citelis`) |

Cada cambio de `ufw` se aplicó con una reversión automática a 5 minutos, que se canceló después de comprobar el acceso. Después se repitió `60-pruebas-citelis.sh` completo (02:07–02:09 CST): **16 precondiciones, TOPO, P01–P10, P11/V1, V4, V5, V6 y V8 en `OK`; código de salida 0.** P07 ya llega al ERP real, no a la página temporal.

## 6. Dónde queda la evidencia

| Qué | Dónde |
|---|---|
| Evidencia original por prueba (un archivo por ID) | En `vm-citelis`, directorio de evidencia de `labadmin`, con `SHA256SUMS` |
| Registro de la ejecución | `60-pruebas-citelis.log` y `resumen-pruebas.txt` |
| Copia de trabajo del operador | Espacio de trabajo del operador, carpeta de evidencia del despliegue (**fuera del repositorio**) |
| Resumen sin secretos | Este documento |

Antes de copiar evidencia a cualquier lado se busca contenido sensible (llaves privadas, hashes de contraseña, contraseñas). La única coincidencia automática fue la línea `Invalid password provided by …` de V8, que es precisamente la prueba y no contiene ninguna contraseña.

Cada archivo de evidencia se registra con su SHA-256 en el manifiesto, y se puede verificar con `sha256sum -c SHA256SUMS` dentro del directorio.

## 7. Qué estas pruebas NO cubren

Para no prometer de más en la defensa:

- **IPv6** y tráfico **UDP** distinto de DNS: no se probaron.
- **Movimiento lateral dentro de un mismo segmento** (por ejemplo `pc-ventas` ↔ `pc-admin`, o `srv-citelis` ↔ `srv-wazuh`): el firewall de red no lo ve. Lo cubre el `ufw` de cada equipo (activo desde el 2-dic), pero no hay una prueba automática de ese tráfico en `60-pruebas-citelis.sh`.
- **Escaneo desde Internet**: no se hizo; solo se razonó por la ausencia de reglas de entrada.
- **Persistencia tras reinicio completo** de `vm-citelis`: las máquinas no encienden solas ([acceso §4](acceso-y-operacion.md#4-encendido-apagado-y-respaldos)).
- **Rendimiento y carga**: no se midieron.
- **ERP y SFTP**: tienen sus propias pruebas en [apps/erp-desplegado.md](../apps/erp-desplegado.md) §2, fuera de este script. El **portal con WAF** aún no existe.
- **Ensayo de ataque del equipo contrario**: pendiente.

## 8. Cómo repetir las pruebas

Dentro de `vm-citelis`, con `sudo`, ejecutar `60-pruebas-citelis.sh`. Códigos de salida: **0** = todo pasó; **2** = quedó algún acceso de aprovisionamiento o la topología es incorrecta (no se midió nada); otro valor distinto de cero = alguna prueba falló. Repite también tras cualquier cambio en el firewall, en `ufw` de un servidor o en la red de gestión.
