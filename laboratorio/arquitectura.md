# Arquitectura del laboratorio

> ✅ **Vigente.** Qué capas hay, cuántos recursos consumen, por qué se eligió KVM anidado y qué decisiones de diseño se tomaron (con su motivo, para poder defenderlas).
> Volver al [resumen](README.md) · [Índice por rol](../INDICE.md)

## 1. Capas: L0, L1 y L2

El laboratorio tiene tres niveles de virtualización. Entenderlos evita la confusión más común: **«¿dónde estoy parado?»**

| Nivel | Qué es | Quién entra | Qué hay ahí |
|---|---|---|---|
| **L0** | El servidor físico (Scaleway Elastic Metal EM-B112X-SSD, Ubuntu 24.04.5) | Solo el operador de infraestructura | KVM + libvirt, firewall `nftables`, WireGuard (`wg0`), SSH por llave. Aloja las VMs de proyecto y las aísla entre sí. |
| **L1** | `vm-citelis` (`10.10.1.2/30`), la VM de proyecto de Citelis | El equipo de Citelis (cuenta `labadmin`, por WireGuard + SSH con llave) | Ubuntu 24.04.5 con **KVM/libvirt anidado** (QEMU 8.2.2, libvirt 10.0.0). Aquí viven las redes virtuales y las cinco máquinas. |
| **L2** | Las cinco máquinas del laboratorio | Se administran desde L1 | `fw-citelis`, `srv-wazuh`, `srv-citelis`, `pc-admin`, `pc-ventas`. |

**Regla práctica:** si el comando empieza con `virsh`, estás en **L1**. Si es `agent_control`, `pfctl` o `apt` dentro de una máquina, estás en **L2**. L0 no se menciona en ningún procedimiento de los roles.

El portal público de Citelis (web con WAF) **no corre en este servidor**: va en la nube, detrás de Cloudflare.

## 2. Recursos

### 2.1 L1 (`vm-citelis`)

| Recurso | Asignado |
|---|---|
| RAM | 48 GiB (el sistema ve 47 GiB) |
| vCPU | 10 (5 núcleos × 2 hilos), fijados al **nodo NUMA 0** del servidor |
| Disco | 300 GiB (13 % usado el 1-dic) |
| Red | `eth0` `10.10.1.2/30` hacia L0 |

### 2.2 L2 (las cinco máquinas)

| Máquina | Sistema | RAM | vCPU | Disco |
|---|---|---:|---:|---:|
| `fw-citelis` | OPNsense 26.7 (FreeBSD 15.1) | 3 GiB | 2 | 15 GiB |
| `srv-wazuh` | Ubuntu Server 26.04 + Wazuh 4.14.11 | 8 GiB | 4 | 90 GiB |
| `srv-citelis` | Ubuntu Server 26.04 | 4 GiB | 2 | 45 GiB |
| `pc-admin` | Ubuntu 24.04 + `ubuntu-desktop-minimal` | 3 GiB | 2 | 25 GiB |
| `pc-ventas` | Ubuntu 24.04 + `ubuntu-desktop-minimal` | 3 GiB | 2 | 25 GiB |
| **Total** | | **21 GiB** | **12** | **200 GiB** |

Hay 12 vCPU de invitados sobre 10 de L1 (sobreasignación 1.2:1, aceptable porque casi nunca están todas al 100 %). Los discos son `qcow2` de aprovisionamiento ligero dentro de L1.

### 2.3 Reserva de L0

L0 se reserva 16 GiB de RAM, 4 hilos (los núcleos 0 y 1) y 40 GiB de disco. Los hilos hermanos de cada núcleo (`n` y `n+12`) se mantienen juntos. `vm-citelis` usa los hilos pares del nodo 0; la otra VM de proyecto, los impares del nodo 1. Así los dos proyectos no compiten por caché ni por memoria.

## 3. ¿Por qué KVM anidado y no VirtualBox?

**Contexto técnico.** Los procesadores del servidor (Xeon E5-2620 **v2**, generación Ivy Bridge) permiten virtualización anidada, pero **no tienen VMCS shadowing** (`enable_shadow_vmcs=N`). Eso significa que cada salida de una VM L2 al hipervisor de L1 cuesta más de lo normal. Con un hipervisor de escritorio como VirtualBox el costo se nota mucho; con KVM, que habla directamente con `/dev/kvm` y usa dispositivos `virtio`, se reduce.

**Criterio de aceptación acordado:** una ISO mínima de Alpine (`alpine-virt-3.24.4-x86_64.iso`, SHA-256 `157d353f8e54252cad2d9812a0d56bb7fa2231fc154a110e1d180d7480ef8b4f`) debe llegar al `login:` de la consola en **menos de 45 s**.

| Hipervisor en `vm-citelis` | Tiempo hasta `login:` | Veredicto |
|---|---:|---|
| VirtualBox 7.2.22 (medido 1-dic, **durante** la resincronización del RAID) | **88.960 s** | ❌ No cumple |
| KVM/libvirt, corrida 1 | 16.549 s | ✅ |
| KVM/libvirt, corrida 2 | 16.667 s | ✅ |
| KVM/libvirt, corrida 3 | 15.762 s | ✅ |
| **KVM/libvirt, mediana** | **16.549 s** | ✅ 5.4 veces más rápido |

Las tres corridas con KVM confirmaron `uname -m = x86_64`, `/dev/kvm` presente, dominio `type=kvm` y CPU `host-passthrough` (con `migratable='off'`). **Salvedad honesta:** la medición de VirtualBox coincidió con la resincronización del RAID del servidor, que ralentiza el disco; la de KVM se hizo después. Aun descontando ese efecto, la diferencia es demasiado grande para atribuirla solo al disco. El cambio de hipervisor lo autorizó el operador.

Consecuencias de diseño: todos los dispositivos de los invitados son `virtio` (tarjetas de red, disco), y **no se usa escritorio gráfico en L1**.

## 4. Aislamiento entre proyectos

El servidor aloja **dos VMs de proyecto hermanas** (no una dentro de otra): `vm-citelis` (`10.10.1.2/30`) y la de otro proyecto (`10.10.2.2/30`). Cada una cuelga de su propio puente en L0.

| Control en L0 | Efecto |
|---|---|
| `nftables` con política de reenvío `DROP` entre `10.10.1.0/30` y `10.10.2.0/30` | Las dos VMs de proyecto no se ven entre sí |
| Bloqueo hacia cualquier red privada (RFC 1918) ajena y hacia el servicio de metadatos | Una VM de proyecto no alcanza redes que no son suyas |
| WireGuard con un *peer* por persona; el perfil de Citelis solo enruta a `10.10.1.2/32` | Un integrante de Citelis no llega a la otra VM aunque lo intente |
| SSH solo por llave y WireGuard en `UDP/51820`; nada más expuesto en Internet | Superficie pública mínima |

La prueba de aislamiento bloqueó el tráfico entre las dos VMs **en ambos sentidos** (1-dic, ~19:06). Las verificaciones completas V3, V7 y V9 (ver [pruebas §4](pruebas-y-evidencias.md#4-independencia-entre-proyectos-v1v9)) las corre el operador desde L0.

## 5. Decisiones de diseño y su motivo

| # | Decisión | Motivo | Consecuencia a recordar |
|---|---|---|---|
| D1 | **Solo dos segmentos** (`red-servidores`, `red-lan`) | Lo pide el profesor. La propuesta de un tercer segmento de clientes (`red/segmentacion.md`) se descartó | Las 10 reglas del firewall son el contrato; `segmentacion.md` es referencia histórica |
| D2 | **KVM/libvirt anidado** en `vm-citelis` | Cumple los < 45 s (16.5 s vs 88.96 s) | Todo se opera con `virsh`; no hay `VBoxManage` |
| D3 | **OPNsense 26.7 *nano*** con configuración por consola serie | La imagen no trae SSH ni interfaces asignadas | Existe un paso de *bootstrap* automatizado y uno de *cierre* ([despliegue](despliegue-paso-a-paso.md)) |
| D4 | Las reglas se crean en el **formato MVC** de OPNsense 26.7 | En esta versión el bloque clásico `<filter>` viene vacío y las reglas viven en `OPNsense/Firewall/Filter/rules`; además trae **dos reglas «Default allow LAN»** que anularían todo el filtrado | Se borran esas dos y se verifica cada regla en vivo con `pfctl -sr` |
| D5 | Imágenes **cloud** + **cloud-init** (NoCloud) | `virt-customize`/libguestfs falla con el kernel de Ubuntu 26.04 | Cada VM arranca con una «semilla» (ISO pequeña) que se **retira** al terminar |
| D6 | **Aprovisionamiento temporal** (`prov-citelis`, `192.168.58.0/24`) y retirada verificada | Se necesita SSH para instalar, pero no debe quedar un acceso paralelo que salte el firewall al medir | Antes de medir, el script de pruebas **aborta** si queda cualquier acceso temporal |
| D7 | Operación **solo por `mgmt-citelis` → `pc-admin`** | Refleja la política real: se administra desde la estación de administración, atravesando las reglas del firewall | Desde `pc-admin` se salta a `srv-citelis` (regla LAN-1) y de ahí a `srv-wazuh` |
| D8 | **Wazuh todo-en-uno propio** (`wazuh-install.sh -a`) | Requisito explícito: ningún agente de un proyecto visible al SIEM de otro | Nunca se usa `-o` ni se copian certificados entre proyectos |
| D9 | **Sin exposición pública** de dashboards, bases de datos ni consolas | Reducir superficie; es un laboratorio con un equipo atacante | Acceso por WireGuard + túneles `ssh -L` |
| D10 | **Contraseñas fuera del repositorio** y fuera de las líneas de comando | El repositorio es público; los argumentos de un proceso son visibles | Se leen de archivos 600 y se pasan por entrada estándar |
