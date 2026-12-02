# Reconstrucción de Citelis en Scaleway

Estado del 1 de diciembre de 2026, hora de Morelia. Las cinco VMs del montaje de la laptop se retiraron al cerrar esa etapa, según la [bitácora](../bitacora.md). El equipo está preparando una reconstrucción en un servidor dedicado Scaleway Elastic Metal EM-B112X-SSD.

## Topología

El servidor físico usa KVM/libvirt y aloja dos VMs de proyecto hermanas. Citelis dispone de `vm-citelis` (`10.10.1.2/30`, 48 GiB asignados, 10 vCPU y disco de 300 GiB). INJUVE tiene su propia VM y redes. El portal público de Citelis se aloja fuera del servidor.

| Invitado previsto | Dirección interna | RAM | vCPU | Disco |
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
| KVM anidado, referencia en la otra VM de proyecto | La misma ISO de Alpine arrancó desde CD en **16.1 s**. KVM/libvirt está recomendado para Citelis. El cambio y la repetición de la prueba en `vm-citelis` quedan pendientes. |

## Acceso del equipo

Cada integrante usa su perfil de Citelis entregado por el operador. El túnel instala una ruta a `10.10.1.2/32`. La cuenta confirmada en `vm-citelis` es `labadmin`.

```powershell
Find-NetRoute -RemoteIPAddress 10.10.1.2
ssh -o ProxyJump=none -o ProxyCommand=none labadmin@10.10.1.2 hostname
```

**Aprobado el 1 de diciembre de 2026 a las 19:46 CST.** Con WireGuard activo, Windows seleccionó la interfaz `citelis-01` para `10.10.1.2/32`. El puerto 22 respondió por el túnel y el comando SSH devolvió `vm-citelis` con código 0. El registro de SSH confirmó la autenticación de `labadmin` desde la IP del túnel y WireGuard mostró un intercambio reciente. Se repitió el SSH directo desde la laptop con el mismo resultado. El servidor físico actuó como extremo de WireGuard, sin salto SSH.

El script 30 del paquete de VirtualBox configura `192.168.57.10/24` en la NIC2 de `pc-admin` durante el primer arranque. Su aplicación queda pendiente de prueba funcional y de la elección del hipervisor. La guía usa `vm-citelis` como primer salto hacia los invitados y reserva `127.0.0.1:18443` y `127.0.0.1:19443` en la laptop para OPNsense y Wazuh respectivamente.

## Trabajo pendiente

1. Resolver el hipervisor y aprobar la prueba de arranque anidado en `vm-citelis`.
2. Construir y verificar los cinco invitados, el firewall y Wazuh 4.14.11 con los tres agentes de Citelis. Validar el filtrado y la independencia del SIEM con evidencia.
3. Integrar el servidor empresarial con Aplicaciones y probarlo desde un cliente. Edgar ya documentó MariaDB 11.8.6, Apache y PHP activos, y Dolibarr 24.0.2 extraído en su VM local. Quedan la configuración final de Dolibarr y la prueba funcional en Scaleway. [Estado de Aplicaciones](../apps/servidor.md).
