# Servidores del laboratorio (Infraestructura)

> 🕓 **Histórico (laptop con VirtualBox).** Los tamaños, IPs de los servidores y la lista de pruebas siguen siendo la referencia de diseño; los snapshots de VirtualBox y los comandos `VBoxManage` ya no aplican. Estado y pruebas **vigentes** (Scaleway): [laboratorio/pruebas-y-evidencias.md](../laboratorio/pruebas-y-evidencias.md), [laboratorio/wazuh.md](../laboratorio/wazuh.md) y [laboratorio/arquitectura.md §2](../laboratorio/arquitectura.md).

> Responsable: Abraham (Infraestructura). Todo corre en VirtualBox 7.2.22 sobre la laptop de Abraham.
> **No se guardan contraseñas en este repositorio.** El usuario administrador de ambos servidores es `admincitelis`; la contraseña la conoce solo Abraham. La contraseña del dashboard de Wazuh se genera al instalar y se guarda fuera del repo.

## Resumen

| VM | Rol | SO | IP | Red interna | RAM / CPU / Disco | Usuario |
|---|---|---|---|---|---|---|
| `fw-citelis` | Firewall / router (OPNsense 26.7) | OPNsense 26.7 | WAN 10.0.2.15 (NAT) · SERVIDORES 192.168.10.1 · LAN 192.168.20.1 | NAT + `red-servidores` + `red-lan` | 2 GB RAM (2048 MB) · 1 CPU · 16 GB | root |
| `srv-wazuh` | SIEM Wazuh (manager + indexer + dashboard) | Ubuntu Server 26.04.1 | 192.168.10.10/24 | `red-servidores` | 8 GB RAM (8192 MB) · 4 CPU · disco con LVM al máximo (57.9 GB) | `admincitelis` |
| `srv-citelis` | Servidor de aplicaciones (ERP de Edgar) + agente Wazuh | Ubuntu Server 26.04.1 | 192.168.10.20/24 | `red-servidores` | 4 GB RAM (4096 MB) · 2 CPU · disco con LVM al máximo (37.9 GB) | `admincitelis` |
| `pc-admin` | Equipo del administrador (agente Wazuh, acceso al dashboard) | Ubuntu Desktop 24.04 | 192.168.20.10/24 | `red-lan` | 3 GB RAM (3072 MB) · 1 CPU (config estable) · 25 GB | `vboxuser` |
| `pc-ventas` | Equipo de ventas | Ubuntu Desktop 24.04.5 | 192.168.20.11/24 (estática con `nmcli`) | `red-lan` | 2 CPU / 3 GB / 25 GB | `pc-ventas` (equipo `pc-ventas-vm`) |

Gateway y DNS de los servidores: `192.168.10.1`. Gateway y DNS de los clientes: `192.168.20.1`.

## srv-wazuh (192.168.10.10)

- Instalación: Ubuntu Server 26.04.1, OpenSSH instalado, sin snaps, sin Ubuntu Pro, IP estática manual, volumen lógico `ubuntu-lv` ampliado al máximo.
- Wazuh **4.14.11** todo-en-uno:
  ```bash
  curl -sO https://packages.wazuh.com/4.14/wazuh-install.sh
  bash ./wazuh-install.sh -a
  ```
  Tardó cerca de 55 min en estas VMs. Log: `/var/log/wazuh-install.log`.
- Dashboard: `https://192.168.10.10:443` (usuario `admin`; solo accesible desde `pc-admin` por la regla LAN-2).
- Puertos que usa: 1514/tcp (agentes), 1515/tcp (registro de agentes), 443/tcp (dashboard), 55000/tcp (API; bloqueado para clientes).
- Verificación de agentes en el manager: `/var/ossec/bin/agent_control -l`.

## srv-citelis (192.168.10.20)

- Instalación: Ubuntu Server 26.04.1, OpenSSH, IP estática manual, volumen lógico al máximo.
- Agente Wazuh 4.14.11 (misma versión que el manager):
  ```bash
  wget -O w.deb https://packages.wazuh.com/4.x/apt/pool/main/w/wazuh-agent/wazuh-agent_4.14.11-1_amd64.deb
  sudo WAZUH_MANAGER=192.168.10.10 dpkg -i ./w.deb
  sudo systemctl enable --now wazuh-agent
  ```
- Aquí instala Edgar el ERP/aplicación; puertos pendientes de acordar en `apps/servicios-y-puertos.md`.

## Estado de las pruebas de filtrado (Fase 7 de la guía)

| # | Prueba | Esperado | Estado |
|---|---|---|---|
| 1 | pc-admin → `ssh 192.168.10.20` | conecta | pendiente (necesita pc-admin) |
| 2 | pc-ventas → ssh a srv-citelis (`nc -zv -w 5 192.168.10.20 22`) | bloqueado | **OK**: `timed out` (evidencia: `evidencias/pruebas-2-4-5-6-pc-ventas-nc.jpg`) |
| 3 | pc-admin → `https://192.168.10.10` | abre | pendiente |
| 4 | pc-ventas → dashboard (`nc -zv -w 5 192.168.10.10 443`) | bloqueado | **OK**: `timed out` (misma evidencia) |
| 5 | pc-ventas → `nc -zv 192.168.10.10 1514` | conecta | **OK**: `succeeded!` (misma evidencia) |
| 6 | pc-ventas → `nc -zv 192.168.10.10 55000` | bloqueado | **OK**: `timed out` (misma evidencia) |
| 7 | pc-ventas → `https://192.168.10.20` | abre | pendiente (depende de Edgar) |
| 8 | srv-citelis → `ping 192.168.20.10` | bloqueado | pendiente (necesita pc-admin encendida) |
| 9 | srv-citelis → `sudo apt update` | funciona | **OK** (30-nov-2026, repos de Ubuntu respondieron; 50 paquetes actualizables) |
| 10 | pc-ventas → Internet HTTPS (`wget --spider https://www.google.com`; `curl` no viene instalado) | funciona | **OK**: DNS resuelve y responde `200 OK` (evidencia: `evidencias/prueba-10-pc-ventas-internet.jpg`) |
| 11 | Dashboard muestra 3 agentes Active | 3 activos | parcial (2026-12-01, `agent_control -l`): `srv-citelis` (001) y `pc-ventas` (002) **Active**; `pc-admin` (003) **Pending** hasta reiniciar su agente; falta confirmarlo y verlo en el dashboard |

Diagrama de red: lo elabora Moy (CEO); IPs y reglas están en `reglas-firewall.md` y en este archivo.

Nota: `srv-wazuh` y `srv-citelis` están en el mismo segmento L2, así que el tráfico entre ellos (1514/1515) no pasa por el firewall; la regla LAN-4 se valida desde pc-admin / pc-ventas.

## Snapshots de VirtualBox (puntos de regreso)

| VM | Snapshot | Contenido |
|---|---|---|
| `fw-citelis` | `reglas-base` | Reglas LAN-1..7 y SRV-1..3 aplicadas, pf activo |
| `srv-wazuh` | `wazuh-instalado-con-agente` | Wazuh 4.14.11 instalado y funcionando |
| `srv-citelis` | `citelis-instalado-con-agente` | Ubuntu + agente Wazuh conectado |

## Memoria y operación del laboratorio (lecciones del 2026-12-01)

La laptop de Abraham tiene 32 GB y corre las 5 VMs a la vez (valores leídos de VirtualBox, `VBoxManage showvminfo`):

| VM | RAM | CPU |
|---|---|---|
| `fw-citelis` | 2048 MB | 1 |
| `srv-wazuh` | 8192 MB | 4 |
| `srv-citelis` | 4096 MB | 2 |
| `pc-admin` | 3072 MB | 1 |
| `pc-ventas` | 3072 MB | 2 |
| **Total** | **20 480 MB (~20 GB)** | 10 |

Con las 5 encendidas, Windows tenía solo ~3.3 GB libres. (Antes este archivo decía 4 GB para `srv-wazuh`; el valor real configurado es 8192 MB.)

Lecciones:

1. **RAM sobreasignada.** ~20 GB de VMs en una laptop de 32 GB: si las 5 arrancan a la vez, el equipo se satura (`pc-admin` con pantalla negra, servicios `FAILED` por tiempo de espera en el arranque).
2. **Arranque escalonado y con cargador.** Encender una por una y esperar el login de cada una: `fw-citelis`, `srv-wazuh`, `srv-citelis`, `pc-ventas` y al final `pc-admin`. La laptop siempre conectada al cargador (llegó a bajar de 97 % a 37 % en ~25 min).
3. **El manager de Wazuh puede quedar caído tras un arranque saturado.** Síntoma: `wazuh-manager` en `failed` y `agent_control -l` con "Error querying Wazuh DB" y agentes en `Unknown`. Solución en `srv-wazuh`:
   ```bash
   sudo systemctl is-active wazuh-manager
   sudo systemctl restart wazuh-manager
   sudo systemctl is-active wazuh-manager
   sudo /var/ossec/bin/agent_control -l
   ```
   Tras el reinicio los agentes salen primero `Disconnected` y pasan a `Active` cuando reconectan.
