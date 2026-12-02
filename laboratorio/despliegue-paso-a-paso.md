# Despliegue paso a paso: scripts, orden y criterios de salida

> ✅ **Vigente.** Cómo se construyó el laboratorio, qué script hace qué, en qué orden se corren y cómo se sabe que cada paso salió bien. Sirve para **repetir** el despliegue (por ejemplo, si hay que reconstruir) y para **explicarlo** en la defensa.
> Volver al [resumen](README.md) · [Índice por rol](../INDICE.md)

## 1. Flujo completo en una vista

```
 Operador (L0)          Equipo Citelis (L1 = vm-citelis)
 ─────────────          ──────────────────────────────────────────────────────────────────────────
 A. Servidor físico  →  B. Preparar L1 y comprobar KVM  →  C. Redes + firewall  →  D. Cuatro máquinas
                                                                                        │
          G. Pruebas  ←  F. Cerrar firewall y retirar     ←  E. Wazuh + 3 agentes  ←────┘
                            el acceso de instalación
```

| Fase | Qué se logra | Quién | Scripts (en orden) |
|---|---|---|---|
| **A** | Servidor físico listo: KVM, redes de proyecto, `nftables`, WireGuard, VMs de proyecto, aislamiento probado | Solo el operador (L0) | `l0/10` → `20` → `30` → `35` → `40` → `50` (+ `lab-rollback.sh`) |
| **B** | `vm-citelis` con KVM/libvirt anidado aprobado | Equipo (L1) | `05-cambiar-a-kvm.sh` → `60-prueba-alpine-cd-kvm.sh` → `00-preparar-l1.sh` → `10-descargar-imagenes.sh` |
| **C** | Redes libvirt y `fw-citelis` configurado y verificado | Equipo (L1) | `30 --fase-firewall` → `35 bootstrap` → `40` → `40 --verificar` → `36` |
| **D** | `srv-wazuh`, `srv-citelis`, `pc-admin`, `pc-ventas` creadas | Equipo (L1) | `30 --fase-invitados` → `20-esperar-cloudinit.sh` |
| **E** | Wazuh 4.14.11 con identidad de Citelis y 3 agentes *Active* | Equipo (L1) | `50-wazuh-citelis.sh` |
| **F** | Acceso de instalación retirado y verificado | Equipo (L1) | `35 cerrar` → `30 --retirar-prov` |
| **G** | Pruebas de filtrado e independencia con evidencia | Equipo (L1) | `60-pruebas-citelis.sh` |

**Regla de oro:** no se pasa de fase mientras el **criterio de salida** de la anterior no se cumpla. Todos los scripts terminan con código distinto de cero si su criterio falla.

## 2. Inventario de scripts

Todos son idempotentes (se pueden repetir sin romper nada), imprimen cada paso con hora y escriben su registro en `/var/log/lab-citelis/` (en L1).

| Archivo | Dónde corre | Qué hace |
|---|---|---|
| `proyecto.env` | (variables) | Nombres, IPs, MACs, tamaños, URLs y SHA-256 de imágenes, rutas. **Sin secretos** |
| `lib-acceso.sh` | (biblioteca) | Genera la configuración SSH: alias `prov-*` (solo instalación) y `op-*` (operación, por `pc-admin`) |
| `00-preparar-l1.sh` | L1 | Preparación **sin descargas**: directorios, llave SSH de L1 hacia las máquinas, archivo de secretos 600 con valores aleatorios (nunca impresos), verificación de la imagen Ubuntu 24.04 y creación de las redes (`30 --solo-redes`). No regenera llaves ni secretos existentes |
| `05-cambiar-a-kvm.sh` | L1 | Cambia de VirtualBox a KVM/libvirt (autorizado por el operador el 1-dic): purga VirtualBox, carga `kvm_intel`, instala QEMU/libvirt y valida `/dev/kvm` |
| `60-prueba-alpine-cd-kvm.sh` | L1 | **Compuerta de virtualización**: arranca Alpine por CD tres veces y mide el tiempo hasta `login:` (criterio estricto: todas < 45 s) |
| `10-descargar-imagenes.sh` | L1 | Descarga OPNsense y Ubuntu 26.04 y **verifica SHA-256** (y la firma GPG de Canonical, y `bzip2 -t` en OPNsense); aborta si algo no coincide |
| `30-redes-y-vms.sh` | L1 | Crea redes y máquinas. Modos: `--solo-redes`, `--fase-firewall`, `--fase-invitados`, `--arrancar-escalonado`, `--retirar-prov` |
| `consola_fw.py` | L1 | Controla la **consola serie** de `fw-citelis` (la imagen no trae SSH): inicio de sesión, ejecutar, leer y escribir archivos |
| `35-opnsense-bootstrap.py` | L1 | `bootstrap`: asigna interfaces, aplica la política y deja SSH temporal. `cerrar`: quita todo lo temporal y reinicia |
| `40-opnsense-citelis.py` | L1 | Genera alias y las 10 reglas en el formato MVC y las **verifica campo por campo** (`--verificar`) |
| `36-verificar-fw-vivo.py` | L1 | 25 comprobaciones **en vivo** (`pfctl`, `ifconfig`, `sockstat`, DNS) |
| `20-esperar-cloudinit.sh` | L1 | Espera a que cloud-init termine en las cuatro máquinas y revisa IPs, ruta, DNS, HTTPS y paquetes |
| `50-wazuh-citelis.sh` | L1 | Instala Wazuh, aplica la identidad de Citelis, instala los agentes y espera los tres *Active* |
| `60-pruebas-citelis.sh` | L1 | Precondición de acceso, topología, P01–P11, V1/V4/V5/V6/V8, manifiesto con SHA-256 |
| `l0/*.sh` | **L0 (solo operador)** | Preparación del servidor físico (no los uses) |

> **Dónde están:** los scripts viven en `vm-citelis` y en el espacio de trabajo del operador. **No se publican en este repositorio** (es público). Si necesitas una copia revisada, pídesela a Abraham. Las secciones siguientes describen lo que hace cada uno con suficiente detalle para entenderlo y defenderlo.

## 3. Detalle por fase

### Fase B: compuerta de virtualización

- **Criterio:** `/dev/kvm` existe, el dominio es `type=kvm` y Alpine llega a `login:` en **menos de 45 s**.
- **Resultado:** 16.549 s de mediana ([arquitectura §3](arquitectura.md#3-por-qué-kvm-anidado-y-no-virtualbox)). Si no se cumple, no se avanza.
- `10-descargar-imagenes.sh` fija versiones concretas (compilaciones con fecha) y compara SHA-256 contra los publicados ([recursos §2](recursos.md#2-imágenes-y-verificación)).

### Fase C: firewall

1. `30 --fase-firewall` crea las redes y arranca `fw-citelis` con **cuatro tarjetas**: WAN, servidores, LAN y una temporal de aprovisionamiento. **Hasta que el firewall no esté verificado no se crea ninguna otra máquina.**
2. `35 bootstrap` abre la consola serie y recorre el asistente de OPNsense (ignorar la importación de configuración, asignar `vtnet0` WAN, `vtnet2` LAN, `vtnet1` SERVIDORES, `vtnet3` aprovisionamiento), entra con la contraseña de fábrica y **transfiere `config.xml`** comprimido (`gzip` + base64 + `cat` hasta `Ctrl-D`, verificando SHA-256). Aplica la política, activa SSH solo en la interfaz de aprovisionamiento y cambia la contraseña de `root` por una aleatoria guardada en el archivo de secretos.
3. `40` y `40 --verificar` crean y comprueban las 10 reglas y los 5 alias. **Verifican que no queden las dos reglas «Default allow LAN».**
4. `36` repite la verificación **en vivo**.
- **Criterio de salida de la fase:** `40 --verificar` y `36` devuelven 0 (25/25).

### Fase D: máquinas

- `30 --fase-invitados` exige que `fw-citelis` esté activo; crea cada VM con disco `qcow2`, `virtio`, CPU `host-passthrough` y una **semilla cloud-init** (ISO con usuario, llave pública y hash de contraseña). Las MAC son fijas ([redes §2](redes-y-firewall.md#2-equipos-tarjetas-y-direcciones)).
- `20-esperar-cloudinit.sh` espera a que cloud-init termine y, **para cada máquina, comprueba**: IPv4 en la NIC de laboratorio, ruta por defecto, DNS, HTTPS a Internet, paquetes clave (`netcat-openbsd`, `curl`, `openssh-server`), escritorio instalado (en `pc-*`), `ip_forward` (0 en `pc-admin`) y estado de cloud-init.
- **Criterio de salida:** «4 de 4 VMs con cloud-init terminado» y sin IPv4 faltante. *Los escritorios tardan ~30 min.* Si falta IPv4, ver [problemas conocidos](problemas-conocidos.md).

### Fase E: Wazuh

`50-wazuh-citelis.sh` ([wazuh.md §2](wazuh.md#2-cómo-se-instaló)). **Criterio de salida:** `agent_control -l` lista `000` + los tres agentes *Active* en el grupo `citelis`.

### Fase F: cierre

1. `35 cerrar`: lee `config.xml` del firewall, **quita lo provisional** (interfaz y regla de aprovisionamiento, SSH, llave de `root`), revalida la política completa, guarda una copia previa, escribe, reinicia y comprueba que el SSH de aprovisionamiento ya no responde.
2. `30 --retirar-prov`: espera a que cloud-init termine, desconecta la NIC temporal de cada máquina (en vivo y en la configuración), **expulsa las semillas**, apaga la red `prov-citelis` y **verifica** NIC, semillas e IPs. Si no se puede quitar en caliente, reinicia ordenadamente esa máquina.
- **Criterio de salida:** «Sin acceso de aprovisionamiento» (código 0).

### Fase G: pruebas

`60-pruebas-citelis.sh`: primero comprueba que **no queda ningún acceso temporal** (aborta con código 2 si queda alguno), luego mide. Ver [pruebas-y-evidencias.md](pruebas-y-evidencias.md).

## 4. Tiempos observados (1-dic-2026, con anidamiento sin VMCS shadowing)

| Paso | Tiempo real |
|---|---|
| Compuerta Alpine en KVM | 16.5 s (mediana) |
| Arranque de `fw-citelis` hasta `login:` | ≈ 1.5 min |
| Cloud-init de los escritorios (`pc-admin`, `pc-ventas`) | ≈ 30 min |
| Instalación de Wazuh todo-en-uno | 22 min |
| `35 cerrar` (incluye reinicio del firewall) | ≈ 1.5 min |
| `30 --retirar-prov` | 27 s |
| `60-pruebas-citelis.sh` completo | ≈ 1 min 45 s |

Regla práctica: los tiempos bajo anidamiento son 2–3 veces los de una laptop. Planea el despliegue completo en **varias horas**, no en minutos.

## 5. Qué hereda Aplicaciones

Estado de `srv-citelis` (`192.168.10.20`) que deja Infraestructura, y lo que falta:

**Ya está:**
- Ubuntu Server 26.04, 4 GiB / 2 vCPU / 45 GiB, en `red-servidores`, gateway y DNS `192.168.10.1`.
- OpenSSH (`22`) con acceso por llave desde `pc-admin` (regla LAN-1).
- Agente Wazuh 4.14.11 *Active* (grupo `citelis`, etiqueta `proyecto=citelis`).
- Página HTTPS temporal en `443` (Apache con certificado autofirmado) que valida la regla LAN-3 (prueba P07).
- Estabilidad: bajo KVM/virtio el riesgo de *soft lockup* que apareció con VirtualBox disminuye. Si reaparece, `journalctl -k -b -g 'soft lockup'` lo muestra y se puede ajustar con `virsh setvcpus srv-citelis 1 --config`.

**Falta (Aplicaciones):**

| # | Tarea | Criterio de cierre |
|---|---|---|
| 1 | MariaDB 11.8.6 en `srv-citelis` | Solo `127.0.0.1:3306`, instalación segura, BD `dolibarr`, usuario de aplicación con contraseña **fuera de Git**, sin acceso externo |
| 2 | Apache + PHP 8.5.4 con los módulos de Dolibarr | Compatibilidad comprobada |
| 3 | Dolibarr 24.0.2 | Desplegado, VirtualHost, documentos fuera de la raíz web, asistente completado e instalador bloqueado |
| 4 | HTTPS (`443`) | Reemplazar la página temporal por Dolibarr y **repetir P07 desde `pc-ventas`** |
| 5 | SFTP (`22`) | Con llaves, sin FTP sin cifrar |
| 6 | Fail2ban y `ufw` local | Matriz final con el CISO: `443` desde la LAN, `22` solo desde `pc-admin`, `1514/1515` saliente a `192.168.10.10` |
| 7 | Respaldos y restauración | `mariadb-dump` + documentos, con una restauración verificada |
| 8 | Portal público y Cloudflare WAF | Fuera de este servidor |

**Importante para tu `ufw`:** `srv-citelis` y `srv-wazuh` comparten segmento, así que el firewall de red **no protege** el tráfico entre ellos; `ufw` en el servidor sí. Después de cada cambio, repite P01, P07 y P11 ([pruebas](pruebas-y-evidencias.md)).

## 6. Correcciones de la auditoría

La entrega original de scripts (generada por un asistente de IA) se **auditó antes de ejecutarla**. Los cambios más importantes se documentan aquí porque explican por qué el despliegue final es distinto del plan inicial:

| Defecto del original | Corrección |
|---|---|
| `wazuh-install.sh -a -o` (sobrescribe) | Solo `-a`, y solo si no hay componentes instalados |
| Contraseña de administración del indexer en la línea de comandos de `curl` | Se lee dentro de `srv-wazuh` y se pasa con `curl -K` |
| Reglas del firewall escritas en el formato clásico (que en OPNsense 26.7 está vacío) | Generación en el formato MVC y borrado de las reglas por defecto |
| Asumía SSH en el firewall recién arrancado | Bootstrap por consola serie |
| Pruebas «bloqueado» que contaban un fallo de SSH (código 255) como éxito | Solo cuenta un código de comando; 255/126/127 son **fallo** |
| Las pruebas entraban por la red de aprovisionamiento | Precondición que aborta si queda cualquier acceso temporal |
| `ET.parse` del `ossec.conf` (tiene dos bloques raíz) | Edición por texto con validación por bloque |
| La prueba TOPO contaba «mgmt-citelis» en todo el archivo de evidencia y daba 2 con la topología correcta | Cuenta solo las filas de interfaz de máquina |
