# Acceso y operación

> ✅ **Vigente.** Cómo se entra al laboratorio, qué cambia entre «instalar» y «operar», dónde viven los secretos, cómo se enciende y apaga, y qué **no** se debe tocar.
> Volver al [resumen](README.md) · [Índice por rol](../INDICE.md)
> **Este repositorio es público.** Aquí solo hay *nombres* de secretos y rutas, nunca sus valores. Tampoco aparece la IP pública del servidor: la conoce el operador.

## 1. Cadena de acceso

```
Laptop (Windows)
   │  1) WireGuard: perfil personal «citelis-NN», entregado por el operador por un canal privado
   │     Ruta instalada: solo 10.10.1.2/32
   ▼
vm-citelis (L1)  10.10.1.2        2) SSH como «labadmin», solo con llave (sin contraseña)
   │  3) red mgmt-citelis 192.168.57.0/24 (solo L1 y la NIC2 de pc-admin)
   ▼
pc-admin 192.168.57.10 / 192.168.20.10     4) desde aquí se «salta» por la LAN
   ├─► pc-ventas   192.168.20.11   (mismo segmento LAN)
   └─► srv-citelis 192.168.10.20   (regla LAN-1: SSH 22 solo desde pc-admin)
          └─► srv-wazuh 192.168.10.10   (mismo segmento que srv-citelis)
```

### 1.1 Paso 1–2: del portátil a `vm-citelis`

1. El operador te entrega tu perfil de WireGuard por un canal privado. **No lo pegues en chats ni lo subas al repositorio.**
2. Actívalo en WireGuard para Windows. Debe aparecer una ruta hacia `10.10.1.2/32` por la interfaz de tu perfil.
3. Comprueba la ruta y el acceso **directo** (sin servidor intermedio):

```powershell
Find-NetRoute -RemoteIPAddress 10.10.1.2
ssh -o ProxyJump=none -o ProxyCommand=none labadmin@10.10.1.2 hostname
```

La respuesta esperada es `vm-citelis`. Esta prueba se aprobó el 1-dic-2026 a las 19:46 CST (Windows eligió la interfaz del túnel, el puerto 22 respondió por él y el registro de SSH confirmó la autenticación desde la IP del túnel). Ver [red/host-final-scaleway.md](../red/host-final-scaleway.md).

### 1.2 Pasos 3–4: de `vm-citelis` a cada máquina

La administración de las máquinas **atraviesa las reglas del firewall**, igual que en una empresa real: se entra por la estación de administración (`pc-admin`) y de ahí a los demás.

| Para llegar a… | Entras por… | Usuario | Autenticación |
|---|---|---|---|
| `pc-admin` | `mgmt-citelis` (`192.168.57.10`) directo desde L1 | `vboxuser` | Llave del laboratorio |
| `pc-ventas` | salto por `pc-admin` (misma LAN) | `pc-ventas` | Llave del laboratorio |
| `srv-citelis` | salto por `pc-admin`, permitido por **LAN-1** | `admincitelis` | Llave del laboratorio |
| `srv-wazuh` | salto por `srv-citelis` (mismo segmento) | `admincitelis` | Llave del laboratorio |
| `fw-citelis` (consola) | `virsh console fw-citelis` desde L1 (puerto serie, sin red) | `root` | Contraseña aleatoria guardada en el archivo de secretos |
| `fw-citelis` (panel web) | Navegador en `pc-admin`: `https://192.168.20.1` | `root` | Misma contraseña |
| Dashboard de Wazuh | Navegador en `pc-admin`: `https://192.168.10.10` (regla LAN-2) | `admin` | Contraseña dentro de `srv-wazuh` |

Los scripts de despliegue y pruebas usan alias SSH `op-pc-admin`, `op-pc-ventas`, `op-srv-citelis` y `op-srv-wazuh` que ya traen estos saltos (`lib-acceso.sh`). En la consola de una máquina de escritorio sin red, `virsh console <vm>` abre su puerto serie (sirve de último recurso).

**Dónde estás:** si `hostname` dice `vm-citelis`, estás en L1; cualquier otro nombre es una máquina L2.

## 2. Fases: aprovisionamiento y operación

El laboratorio tiene **dos fases de acceso** y es importante no mezclarlas:

| | **Aprovisionamiento** (instalar) | **Operación** (usar y medir) |
|---|---|---|
| Red | `prov-citelis` `192.168.58.0/24`, aislada y **sin Internet**; una NIC extra por máquina | `mgmt-citelis` solo para `pc-admin` |
| Para qué | Instalar paquetes, el firewall, Wazuh y los agentes | Administrar y probar |
| Cómo se entra | Alias `prov-*` directo a cada máquina | Alias `op-*` por `pc-admin`, **atravesando el firewall** |
| Estado hoy | **Retirada** | **Vigente** |

**Por qué se retira:** mientras existiera `prov-citelis`, cualquier prueba de segmentación podría «pasar» por ese camino paralelo y no por el firewall; la medición no sería válida. Por eso el cierre **verifica** que no queda nada:

| Verificación de retirada | Resultado del 1-dic, 21:50 CST |
|---|---|
| Ninguna máquina tiene NIC en `prov-citelis` | ✅ |
| Las semillas de cloud-init (ISO con llave pública y hash de contraseña) están expulsadas y borradas | ✅ |
| La red `prov-citelis` está inactiva y sin arranque automático | ✅ |
| Ninguna IP de aprovisionamiento (`192.168.58.x`) responde en el puerto 22 | ✅ |
| El firewall quitó su interfaz temporal, la regla de SSH, el SSH y la llave de `root` | ✅ |

El script de pruebas **aborta con código 2** si encuentra cualquiera de esos accesos. Orden correcto: cerrar el firewall → retirar `prov` → pruebas ([despliegue](despliegue-paso-a-paso.md)).

## 3. Secretos: qué hay y dónde viven

| Secreto | Dónde vive | Quién lo ve | Nunca… |
|---|---|---|---|
| Perfil de WireGuard de cada persona | Laptop de cada integrante | Esa persona | …en chats ni en el repositorio |
| Llave SSH de `labadmin` | Laptop de cada integrante | Esa persona | …en el repositorio |
| Llave SSH del laboratorio (L1 → máquinas L2) | Solo en `vm-citelis`, permisos 600 | `labadmin` | …copiada fuera de L1 |
| Archivo de secretos (hash de contraseña de usuarios, contraseña de registro de agentes de Wazuh, contraseña de `root` del firewall) | Solo en `vm-citelis`, permisos 600, de `root` | `root` en L1 | …en el repositorio, en logs ni en la línea de comandos |
| Contraseña del dashboard de Wazuh | Dentro de `srv-wazuh` (archivo de instalación) | `root` en `srv-wazuh` | …en ningún chat |
| Copia de la configuración original del firewall | `vm-citelis`, permisos 600 | `root` en L1 | …fuera de L1 (contiene la llave privada del certificado del panel) |

Reglas de manejo:

- Los scripts **leen** los secretos de archivos 600 o de la entrada estándar. **Nunca** se pasan como argumentos (`ps` los muestra) ni se imprimen.
- Las salidas de instaladores que contienen contraseñas se guardan en archivos 600 dentro de la propia máquina.
- Una contraseña que apareció en un chat o en un commit se **considera comprometida**: se cambia.
- Antes de cada `git push`, busca cadenas como `PRIVATE KEY`, `$6$`, `$2y$` o `password=` en lo que vas a subir.

## 4. Encendido, apagado y respaldos

### 4.1 Estado de arranque automático

Hoy las cinco máquinas tienen **arranque automático deshabilitado** (`Autostart: disable`). Si `vm-citelis` se reinicia, **las máquinas no encienden solas**. Es intencional por ahora: con virtualización anidada, encenderlas todas a la vez satura la CPU y los arranques se vuelven lentos y erráticos (el primer montaje en laptop tuvo el mismo problema).

### 4.2 Encendido escalonado

El script `30-redes-y-vms.sh --arrancar-escalonado` (se ejecuta con `sudo` en `vm-citelis`) arranca las máquinas **en este orden**, con una pausa de **20 s** entre una y otra, y omite las que ya están encendidas:

| Orden | Máquina | Señal de que ya está lista (compruébala antes de dar por bueno el arranque) |
|---:|---|---|
| 1 | `fw-citelis` | Aparece `login:` en `virsh console fw-citelis` (≈1.5 min bajo anidamiento) |
| 2 | `srv-wazuh` | `systemctl is-active wazuh-manager wazuh-indexer wazuh-dashboard` en la propia máquina |
| 3 | `srv-citelis` | Responde por SSH desde `pc-admin` |
| 4 | `pc-ventas` | Tiene `192.168.20.11` y su agente figura *Active* |
| 5 | `pc-admin` | Tiene `192.168.20.10` y `192.168.57.10` |

**Importante:** el script solo espera 20 s por máquina, **no** a que terminen de arrancar. Los escritorios tardan minutos. Después del arranque, verifica: `virsh list --all`, `agent_control -l` (los tres agentes *Active*) y repite una prueba rápida (por ejemplo P01 y P03). Si un escritorio queda sin dirección IPv4, ver [problemas conocidos](problemas-conocidos.md).

### 4.3 Apagado ordenado

En orden inverso al de encendido, **siempre con apagado ordenado (ACPI)**, nunca cortando la VM:

```
virsh shutdown pc-ventas   →   pc-admin   →   srv-citelis   →   srv-wazuh   →   fw-citelis
```

Apagar `srv-wazuh` sin apagado ordenado puede dejar el *indexer* en estado inconsistente (en el primer montaje el manager quedó `failed` tras un corte).

### 4.4 Respaldos

| Qué | Estado |
|---|---|
| Configuración original del firewall (`config.xml` antes de modificarlo) y copia previa al arranque | Existe en `vm-citelis` (permisos 600) |
| Discos `qcow2` de las cinco máquinas | **Sin respaldo todavía.** Pendiente de decidir con el operador (los respaldos no deben quedar en la misma laptop que el trabajo) |
| Evidencia de pruebas | En `vm-citelis` y copia en el espacio de trabajo del operador; el resumen sin secretos está en [pruebas §5](pruebas-y-evidencias.md#5-resultado-del-1-de-diciembre-de-2026) |

## 5. Qué NO tocar y costos

| No hagas | Porque |
|---|---|
| Entrar o modificar el servidor físico (L0) | Es exclusivo del operador; protege el aislamiento y el acceso de todos |
| Crear recursos en la cuenta de Scaleway (IP flotante, almacenamiento, licencias) | Genera cargos adicionales |
| Instalar Wazuh con `-o`, o copiar certificados/`wazuh-install-files.tar` entre proyectos | Rompe la independencia del SIEM |
| Conectar `red-servidores` o `red-lan` a una IP de L1 | Permitiría saltar el firewall y haría inválidas las pruebas |
| Habilitar `ip_forward` en `pc-admin` | Convertiría la red de gestión en un puente hacia la LAN |
| Abrir dashboards, bases de datos o consolas a Internet | Todo acceso es por WireGuard + SSH |
| Instalar Cloudflare, `cloudflared` o cambiar DNS sin que el operador lo indique | Fuera de alcance del laboratorio del servidor; el WAF es del portal en la nube |

**Costos.** El servidor se factura **por hora** desde que se crea hasta que el operador lo elimina con la acción *Delete Elastic Metal server* en la consola de Scaleway. **Apagarlo no detiene la facturación.** Esa eliminación final es una acción manual y exclusiva del operador, después de la entrega y de guardar la evidencia fuera de la laptop de trabajo.

**Riesgo conocido a decidir:** el SSH de `vm-citelis` (`ufw` está inactivo ahí) también escucha en las redes internas `192.168.57.1` y `192.168.58.1`. Recomendación para después de la evaluación: restringirlo a la interfaz hacia L0.
