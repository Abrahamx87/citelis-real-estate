# Reconstrucción de Citelis en Scaleway

Estado del 1 de diciembre de 2026, hora de Morelia (actualizado por la noche). Las cinco VMs del montaje de la laptop se retiraron al cerrar esa etapa, según la [bitácora](../bitacora.md). **La reconstrucción en el servidor dedicado Scaleway Elastic Metal EM-B112X-SSD ya está desplegada y probada**: los cinco invitados corren, el firewall aplica sus 10 reglas, Wazuh tiene los tres agentes *Active* y las 11 pruebas de filtrado pasaron. **Cómo funciona todo, con detalle: [laboratorio/README.md](../laboratorio/README.md).**

## Topología

El servidor físico usa KVM/libvirt. La VM de Citelis tiene 48 GiB de RAM, 10 vCPU, un disco de 300 GiB y la dirección interna 10.10.1.2/30. El portal público de Citelis tiene alojamiento externo.

| Invitado (desplegado) | Dirección interna | RAM | vCPU | Disco |
|---|---|---:|---:|---:|
| `fw-citelis` | WAN por NAT, servidores `192.168.10.1`, LAN `192.168.20.1` | 3 GiB | 2 | 15 GiB |
| `srv-wazuh` | `192.168.10.10` | 8 GiB | 4 | 90 GiB |
| `srv-citelis` | `192.168.10.20` | 4 GiB | 2 | 45 GiB |
| `pc-admin` | `192.168.20.10` | 3 GiB | 2 | 25 GiB |
| `pc-ventas` | `192.168.20.11` | 3 GiB | 2 | 25 GiB |

`red-servidores` usa `192.168.10.0/24` y `red-lan` usa `192.168.20.0/24`. OPNsense controla el tráfico entre ambos segmentos según las [reglas vigentes](reglas-firewall.md). La propuesta anterior de un tercer segmento en [segmentacion.md](segmentacion.md) queda como referencia histórica.

## Qué se verificó

| Comprobación | Resultado |
|---|---|
| Host físico | KVM anidado disponible. Puentes de proyecto, NAT, filtrado de red y WireGuard preparados. |
| VMs de proyecto | Ambas arrancaron. Cloud-init y SSH desde la red de administración se confirmaron alrededor de las 19:06. |
| Aislamiento | La prueba bloqueó el tráfico entre las VMs de proyecto en ambos sentidos. |
| VirtualBox 7.2.22 anidado en Citelis | Alpine x86-64 llegó a `login:` en **88.96 s**, con VT-x y paginación anidada activos. Superó el límite de **menos de 45 s**. |
| KVM/libvirt anidado en Citelis | **Aprobado.** Alpine arrancó desde CD en **16.549**, **16.667** y **15.762 s**. Mediana de **16.549 s**, frente a los **88.960 s** registrados previamente con VirtualBox. |

Claude ejecutó la serie final con QEMU 8.2.2 y libvirt 10.0.0. Las tres corridas registraron `uname -m = x86_64`, dominio `type=kvm` y CPU `host-passthrough`. Se comprobó `/dev/kvm` en `vm-citelis`. La imagen fue `alpine-virt-3.24.4-x86_64.iso` con SHA-256 `157d353f8e54252cad2d9812a0d56bb7fa2231fc154a110e1d180d7480ef8b4f`. La medición de VirtualBox se tomó durante la resincronización del RAID. La serie final con KVM se hizo después de que terminó.

## Acceso del equipo

Cada integrante usa su perfil de Citelis entregado por el operador. El túnel instala una ruta a `10.10.1.2/32`. La cuenta confirmada en `vm-citelis` es `labadmin`.

```powershell
Find-NetRoute -RemoteIPAddress 10.10.1.2
ssh -o ProxyJump=none -o ProxyCommand=none labadmin@10.10.1.2 hostname
```

**Aprobado el 1 de diciembre de 2026 a las 19:46 CST.** Con WireGuard activo, Windows seleccionó la interfaz `citelis-01` para `10.10.1.2/32`. El puerto 22 respondió por el túnel y el comando SSH devolvió `vm-citelis` con código 0. El registro de SSH confirmó la autenticación de `labadmin` desde la IP del túnel y WireGuard mostró un intercambio reciente. Se repitió el SSH directo desde la laptop con el mismo resultado. El servidor físico actuó como extremo de WireGuard, sin salto SSH.

**Red de gestión verificada:** `mgmt-citelis` (`192.168.57.0/24`) está conectada **solo** a la NIC2 de `pc-admin` (`192.168.57.10/24`, con `ip_forward=0`); la prueba de topología (`TOPO`) lo confirma. El acceso a los invitados usa `vm-citelis` como primer salto y luego `pc-admin`; en la laptop se reservan `127.0.0.1:18443` y `127.0.0.1:19443` para OPNsense y Wazuh respectivamente (túneles `ssh -L` encadenados por `pc-admin`). Ver [acceso y operación](../laboratorio/acceso-y-operacion.md).

## Trabajo pendiente

1. ✅ **Hecho (1-dic, 21:53):** despliegue con libvirt, cinco invitados, firewall con 10 reglas y Wazuh 4.14.11 con los tres agentes de Citelis. Filtrado: P01–P11 aprobadas. Independencia: V1, V4 (huellas), V5, V6 y V8 aprobadas. Detalle y evidencia: [pruebas y evidencias](../laboratorio/pruebas-y-evidencias.md). **Seguimiento del 2-dic:** a las 00:05 se verificaron el filtrado de puertos de Wazuh (V3), la separación de identidades (V4) y el alcance del marcador (V5). A las 00:10 se verificaron la exposición pública (V7) y el filtrado del reenvío (V9).
2. Integrar el servidor empresarial con Aplicaciones y probarlo desde un cliente. Edgar ya documentó MariaDB 11.8.6, Apache y PHP activos, y Dolibarr 24.0.2 extraído en su VM local. Quedan la configuración final de Dolibarr y la prueba funcional en Scaleway. [Estado de Aplicaciones](../apps/servidor.md).
